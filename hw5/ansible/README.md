
# README
## Инструкции для настройки Prefect и Flow

Для установки Prefect используйте
```sh
ansible-playbook spark-install.yaml
```

Для запуска cервера и воркеров, а также деплоя flow скрипта
```sh
ansible-playbook scripts-deploy.yaml
```

Для доступа к Web UI сервера  используйте следующую команду для port forwarding.
После этого станут доступны интерфейсы сервиса по адресу http://localhost:10302
```sh
ssh team28c@2.59.83.133 -i ~/.ssh/edu.hse.ru -N -L 4500:10.28.0.10:4500
```

Поле этого задеплоенный flow можно запустить либо через UI, либо залогинившись на хост `team-28-en`  
следующей командой
```sh
export PREFECT_API_URL=http://127.0.0.1:4500/api
source /narassadin/apps/perfect/bin/activate
prefect deployment run 'nytaxi-yarn-etl/nytaxi-etl'
```

