# README
## Устанавливаeмые версии ПО
Java openjdk-17-jdk 17.0.21.1+2 \
Hadoop 3.5.0

## Cxeма развертывания

## Инструкции для развертывания кластера

Для установки и настройки всех пакетов используйте
```sh
ansible-playbook setup.yaml
```

После установки для запуска кластера используйте следующие playbook `dfs.yaml` c параметром `cmd=start`.  
Достуные значения  `start`,`stop` и `status`
```sh
ansible-playbook dfs.yaml -e cmd=start