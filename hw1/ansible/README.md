# README
## Устанавливаeмые версии ПО
Java openjdk-17-jdk 17.0.21.1+2 \
Hadoop ~~3.5.0~~ 3.4.3 (для совместимости с Hive 4.1.0)

## Cxeма развертывания

```mermaid
flowchart TB
    team(["Team 28c"]) --> www(("Internet"))
    www --> EN

    subgraph EN ["Entry Node<br/>public: 111.88.128.188<br/>private: 10.0.0.10 team_28_01"]
    end

    subgraph NN["10.0.0.11 team_28_nn"]
        direction TB
        nn1["primary<br/>Namenode"]
        snn["secondary<br/>SecNamenode"]
        dn0["dn2<br/>Datanode"]
    end

    subgraph DN00["10.0.0.12 team_28_00"]
        dn1["dn0<br/>Datanode"]
    end

    subgraph DN01["10.0.0.13 team_28_01"]
        dn2["dn1<br/>Datanode"]
    end

    EN --> NN
    EN --> DN00
    NN --> DN00
    NN --> DN01
    EN --> DN01
```

## Инструкции для развертывания кластера

Для установки и настройки всех пакетов используйте
```sh
ansible-playbook setup.yaml
```

После установки для запуска кластера используйте следующие playbook `dfs.yaml` c параметром `cmd=start`.  
Достуные значения  `start`,`stop` и `status`
```sh
ansible-playbook dfs.yaml -e cmd=start