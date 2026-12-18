
# README
## Инструкции для настройки Spark

Для установки и настройки Spark используйте
```sh
ansible-playbook spark-install.yaml
```

Для загрузки Spark скрипта используйте
```sh
ansible-playbook scripts-deploy.yaml
```
Для загрузки требуемых скрипту данных c HuggingFace в HDFS используйте
```sh
ansible-playbook scripts-deploy.yaml
```

После этого на хосте `team-28-en` можно запустить  скрипт который проведет обработку и загрузку в HIVE
```sh
cd /narassadin
set -a
source vars.env
spark-submit ~/narassadin/scripts/etl_nytaxi.py
```

Для проверки результатов скрипта используйте следующую комманду, запущенную на хосте
```sh
beeline -u jdbc:hive2://team-28-en:10300 -e "SELECT * FROM taxi.trips_stats limit 10;"
```
