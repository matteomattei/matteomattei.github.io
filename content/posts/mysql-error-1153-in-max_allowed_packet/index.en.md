---
title: MySQL error 1153 in max_allowed_packet
description: "Fix MySQL error 1153 (packet bigger than max_allowed_packet) during a database import: raise max_allowed_packet in my.cnf and restart mysqld."
date: '2008-09-22'
url: /mysql-error-1153-in-max_allowed_packet/
slug: mysql-error-1153-in-max_allowed_packet
topic: linux
topics:
- linux
tags:
- linux
- mysql
- tricks
---
Today I got an unusual error during a database import on MySQL:

```
ERROR 1153 (08S01) at line 3854: Got a packet bigger than 'max_allowed_packet' bytes
```

To solve this it is sufficient to edit the MySQL configuration file (*/etc/my.cnf* on Linux) and set a suitably big value for **max\_allowed\_packet**. In my case I set it to **100M**.

Restart the **mysqld** daemon and now the import will go fine!
