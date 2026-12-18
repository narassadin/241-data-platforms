from pyspark.sql import SparkSession, functions as F
from functools import reduce

# Открываем или создаем сессию 'PySparkShell', если такая уже открыта pyspark
spark = (SparkSession.builder
         .appName("PySparkShell")
         .enableHiveSupport()
         .getOrCreate())

# Файлы с поездками такси Нью-Йорка
files = [f"/data/nyc_taxi/raw/yellow_tripdata_2024-{m}.parquet" for m in ("01","02","03","04")]

def load(path):
    return (spark.read.parquet(path)
        .select(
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
            F.col("total_amount").cast("double").alias("total_amount")))

# Грузим и объединяем датасеты в один DataFrame
trips = reduce(lambda a, b: a.unionByName(b),
             map(load, files))

# Вычленяем год и месяц для партиционирования и отфильтровываем мусор
cleaned = (trips
    .withColumn("trip_minutes",
        (F.unix_timestamp("dropoff_ts") - F.unix_timestamp("pickup_ts")) / 60.0)
    .withColumn("pickup_date", F.to_date("pickup_ts"))
    .withColumn("year", F.year("pickup_ts"))
    .withColumn("month", F.month("pickup_ts"))
    .filter((F.col("trip_distance") > 0) & (F.col("fare_amount") > 0)
            & (F.col("trip_minutes").between(1, 360))
            & (F.col("year") == 2024)))

# Cтроим агрегатную статистику
stats = (cleaned
    .groupBy("year", "month", "pickup_date")
    .agg(F.count("*").alias("trips"),
         F.round(F.avg("trip_distance"), 2).alias("avg_distance"),
         F.round(F.sum("total_amount"), 2).alias("revenue"),
         F.round(F.avg("tip_amount"), 2).alias("avg_tip")))

# Пишем поездки партиционированно в паркет на HDFS
# (trips.write.mode("overwrite").partitionBy("year", "month")
#       .parquet("/data/nyc_taxi/curated/trips"))

# База в metastore
spark.sql("CREATE DATABASE IF NOT EXISTS taxi")

spark.sql("DROP TABLE IF EXISTS taxi.trips_cleaned")

# Пишем поездки партиционированно в паркет через metastore
(cleaned.write.mode("overwrite").format("parquet")
      .partitionBy("year", "month").saveAsTable("taxi.trips_cleaned"))

spark.sql("DROP TABLE IF EXISTS taxi.trips_stats")

# Пишем статистику в паркет через metastore
(stats.write.mode("overwrite").format("parquet").saveAsTable("taxi.trips_stats"))

# Посчитаем записи по партициям
spark.sql("SELECT year, month, COUNT(*) c FROM taxi.trips_clean GROUP BY year, month ORDER BY 1,2").show()

spark.stop()