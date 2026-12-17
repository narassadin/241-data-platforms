#!/usr/bin/env bash
set -euo pipefail

# Подключение и cli 
JDBC_URL="${JDBC_URL:-jdbc:hive2://team-28-en:10300}"
HIVE_USER="${HIVE_USER:-team28c}"
HDFS_BASE="${HDFS_BASE:-/user/hive/external}"
HDFS_BIN="${HDFS_BIN:-$HOME/narassadin/apps/hadoop/bin/hdfs}"
BEELINE_BIN="${BEELINE_BIN:-$HOME/narassadin/apps/hive/bin/beeline}"

# Помощь
if [ $# -lt 3 ]; then
  echo "Usage: $0 <file.csv> <table> "partition:type=value" \"col:type,col:type\" [--skip-header]" >&2
  echo "Example: $0 order.csv orders "date:string=2026-12-17" "id:int,customer_id:int,item:string,price:decimal\(10,2\)" --skip-header" >&2
  exit 1
fi

CSV="$1"
TABLE="$2"
PARTITION="$3"
SCHEMA="$4"
HEADER="${5:-}"

# Проверяем параметры
if [[ ! -f "$CSV" ]]; then
    echo "File not found: $CSV" >&2
    exit 1
fi
if [[ ! "$TABLE" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
    echo "Bad table name: $TABLE" >&2;
    exit 1;
fi

PAIR_RE="[A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9\(\),<> ]+"

if [[ ! "$PARTITION" =~ ^${PAIR_RE}=.*$ ]]; then
    echo "Bad partiton column definition: $TABLE" >&2;
    exit 1;
fi

if [[ ! "$SCHEMA" =~ ^${PAIR_RE}(,${PAIR_RE})*$ ]]; then
    echo "Bad schema syntax: $SCHEMA" >&2;
    exit 1;
fi

# Переводим в SQL переменные
PARTCOL="${PARTITION%%=*}"
PARTCOL="${PARTCOL//:/ }"
P1="${PARTITION%%:*}"   
P2="${PARTITION#*=}"  
PARTVALUE="$P1=$P2"
PARTVALUEQ="$P1='$P2'"
SCHEMA="${SCHEMA//:/ }"

TBLPROPS=""
if [ "$HEADER" = "--skip-header" ]; then
    TBLPROPS="TBLPROPERTIES ('skip.header.line.count'='1')"
fi

TARGET="$HDFS_BASE/$TABLE"
echo "Copying $CSV to hdfs:$TARGET"

# Создаем директорию в hadoop
"$HDFS_BIN" dfs -mkdir -p "$TARGET/$PARTVALUE"
exit_code=$?
if [[ exit_code -ne 0 ]]; then
    echo "HDFS mkdir failed with exit code $exit_code"
    exit $exit_code
fi

# Копируем в hadoop
"$HDFS_BIN" dfs -put -f "$CSV" "$TARGET/$PARTVALUE/"
exit_code=$?
if [[ exit_code -ne 0 ]]; then
    echo "HDFS put failed with exit code $exit_code"
    exit $exit_code
fi

# Hive SQL
SQL="CREATE EXTERNAL TABLE IF NOT EXISTS \`$TABLE\` ($SCHEMA)
PARTITIONED BY ($PARTCOL)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '$TARGET'
$TBLPROPS;
ALTER TABLE \`$TABLE\` ADD IF NOT EXISTS PARTITION ($PARTVALUEQ) LOCATION '$TARGET/$PARTVALUE';"

# DEBUG echo $SQL; exit 

# Выполняем SQL
echo "Creating table $TABLE"
"$BEELINE_BIN" -u "$JDBC_URL" -n "$HIVE_USER" -e "$SQL"

exit_code=$?
if [[ exit_code -eq 0 ]]; then
    echo "Done."
else
    echo "Creation failed with exit code $exit_code"
    exit $exit_code
fi



