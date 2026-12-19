import os
from prefect import flow, task, get_run_logger

HDFS = "hdfs://10.28.0.11:9300"
RAW = f"{HDFS}/data/nyc_taxi/raw"
SPARK_HOME = "/home/team28c/narassadin/apps/spark"
HIVE_LIB = "/home/team28c/narassadin/apps/hive/lib"
HADOOP_CONF = "/home/team28c/narassadin/apps/hadoop/etc/hadoop"


@task(retries=2, retry_delay_seconds=30)
def start_spark():
    os.environ["HADOOP_CONF_DIR"] = HADOOP_CONF
    os.environ["YARN_CONF_DIR"] = HADOOP_CONF
    os.environ.pop("SPARK_REMOTE", None)
    from pyspark.sql import SparkSession
    spark = (SparkSession.builder
        .appName("nytaxi-prefect")
        .master("yarn")
        .config("spark.submit.deployMode", "client")
        .config("spark.hadoop.fs.defaultFS", HDFS)
        .config("spark.sql.catalogImplementation", "hive")
        .config("spark.sql.hive.metastore.version", "4.1.0")
        .config("spark.sql.hive.metastore.jars", "path")
        .config("spark.sql.hive.metastore.jars.path", f"file://{HIVE_LIB}/*.jar")
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
        .enableHiveSupport()
        .getOrCreate())
    return spark


@task
def check_hdfs(spark):
    log = get_run_logger()
    jvm = spark._jvm
    fs = jvm.org.apache.hadoop.fs.FileSystem.get(
        jvm.java.net.URI(HDFS), spark._jsc.hadoopConfiguration())
    files = [f.getPath().getName() for f in fs.listStatus(jvm.org.apache.hadoop.fs.Path("/data/nyc_taxi/raw"))]
    log.info("HDFS files: %s", files)
    if not files:
        raise RuntimeError("No input files in /data/nyc_taxi/raw")
    return files


@task
def read_raw(spark):
    return spark.read.parquet(f"{RAW}/yellow_tripdata_2024-*.parquet")


@task
def transform(raw):
    from pyspark.sql import functions as F
    trips = (raw.select(
            F.col("VendorID").cast("int").alias("vendor_id"),
            F.col("tpep_pickup_datetime").cast("timestamp").alias("pickup_ts"),
            F.col("tpep_dropoff_datetime").cast("timestamp").alias("dropoff_ts"),
            F.col("passenger_count").cast("int").alias("passenger_count"),
            F.col("trip_distance").cast("double").alias("trip_distance"),
            F.col("PULocationID").cast("int").alias("pu_location_id"),
            F.col("DOLocationID").cast("int").alias("do_location_id"),
            F.col("payment_type").cast("int").alias("payment_type"),
            F.col("fare_amount").cast("double").alias("fare_amount"),
            F.col("tip_amount").cast("double").alias("tip_amount"),
            F.col("total_amount").cast("double").alias("total_amount"))
        .filter(F.col("pickup_ts") >= "2024-01-01")
        .filter(F.col("pickup_ts") < "2024-04-01")
        .filter(F.col("dropoff_ts") >= F.col("pickup_ts"))
        .filter((F.col("trip_distance") > 0) & (F.col("fare_amount") > 0))
        .withColumn("year", F.year("pickup_ts"))
        .withColumn("month", F.month("pickup_ts")))

    daily = (trips.withColumn("pickup_date", F.to_date("pickup_ts"))
        .groupBy("pickup_date", "year", "month")
        .agg(F.count("*").alias("trips"),
             F.round(F.avg("trip_distance"), 2).alias("avg_distance"),
             F.round(F.sum("total_amount"), 2).alias("revenue"),
             F.round(F.avg("tip_amount"), 2).alias("avg_tip")))
    return trips, daily


@task
def save_tables(spark, trips, daily):
    log = get_run_logger()
    spark.sql("CREATE DATABASE IF NOT EXISTS taxi")
    (trips.write.mode("overwrite").format("parquet")
        .partitionBy("year", "month").saveAsTable("taxi.trips_cleaned"))
    (daily.write.mode("overwrite").format("parquet")
        .partitionBy("year", "month").saveAsTable("taxi.daily_stats"))
    for t in ("taxi.trips_cleaned", "taxi.daily_stats"):
        log.info("%s rows: %s", t, spark.table(t).count())


@flow(name="nytaxi-yarn-etl", log_prints=True)
def nytaxi_etl():
    spark = start_spark()
    try:
        check_hdfs(spark)
        raw = read_raw(spark)
        trips, daily = transform(raw)
        save_tables(spark, trips, daily)
    finally:
        spark.stop()


if __name__ == "__main__":
    nytaxi_etl()