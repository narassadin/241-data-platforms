
# README
## Инструкции для настройки YARN

Для установки и настройки YARN используйте
```sh
ansible-playbook yarn-configure.yaml
```

После настройки используйте следующие скрипты для запуска и остановки YARN сервисов
```sh
ansible-playbook yarn-start.yaml

ansible-playbook yarn-stop.yaml
```

Для доступа к Web UI сервисов используйте следующую команду для port forwarding
```sh
ssh team28c@2.59.83.133 -i ~/.ssh/edu.hse.ru -N -L 10170:10.28.0.11:10170 \
-L 8488:10.28.0.11:8488 -L 20288:10.28.0.11:20288
```
После этого станут доступны интерфейсы сервисов
- Name node http://localhost:10170
- Resource manager http://localhost:8488
- Job History server http://localhost:20288