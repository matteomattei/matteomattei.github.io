---
title: Errore MySQL 1153 in max_allowed_packet
description: "Risolvi l'errore MySQL 1153 (pacchetto più grande di max_allowed_packet) durante un import: aumenta max_allowed_packet in my.cnf e riavvia mysqld."
date: '2008-09-22'
url: /it/mysql-error-1153-in-max_allowed_packet/
slug: mysql-error-1153-in-max_allowed_packet
topic: linux
topics:
- linux
tags:
- linux
- mysql
- tricks
---
Oggi ho ottenuto uno strano errore durante l'import di un database su MySQL:

```
ERROR 1153 (08S01) at line 3854: Got a packet bigger than 'max_allowed_packet' bytes
```

Per risolvere è sufficiente modificare il file di configurazione di MySQL (*/etc/my.cnf* su Linux) e impostare un valore abbastanza grande per **max\_allowed\_packet**. Nel mio caso l'ho impostato a **100M**.

Riavvia il demone **mysqld** e ora l'import andrà a buon fine!
