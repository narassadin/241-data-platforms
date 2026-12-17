
# README
## Инструкции для настройки Hive Metastore и Hive Server 2

Для установки и настройки PostrgreSQL используйте
```sh
ansible-playbook pgsql-install.yaml
ansible-playbook pgsql-configure-and-run.yaml
```

Для установки и настройки Hive используйте
```sh
ansible-playbook hive-install.yaml
ansible-playbook hive-configure-an
```

Для доступа к Web UI HiveServer2 используйте следующую команду для port forwarding.
После этого станут доступны интерфейсы сервиса по адресу http://localhost:10302
```sh
ssh team28c@2.59.83.133 -i ~/.ssh/edu.hse.ru -N -L 10302:10.28.0.11:10302
```

Для установки скриптов загрузки СVS в external таблицы Hive, включая примеры СVS, используйте
```sh
ansible-playbook scripts-deploy.yaml
```
