---
title: Migliorare sicurezza e prestazioni di Apache
description: "Consigli rapidi per un server Apache di produzione: calcola MaxClients per prefork con uno script e imposta KeepAlive, Timeout e ServerTokens."
date: '2016-08-09'
url: /it/enforce-apache-security-and-performance/
slug: enforce-apache-security-and-performance
topic: linux
topics:
- linux
tags:
- apache
- server
- security
---

I web server Apache in produzione devono essere ben configurati per quanto riguarda sicurezza e prestazioni. Ecco qualche consiglio veloce per rendere i tuoi server più sicuri e performanti.

Per prima cosa devi verificare se stai usando il modulo **prefork**:

```
apachectl -V | grep -i mpm
```

Se prefork è abilitato, dovresti vedere una riga come questa:

```
Server MPM:     prefork
```

In tal caso, ho scritto un semplice script per calcolare il numero di **MaxClients** che il tuo server può supportare:

```bash
#!/bin/bash

TOTAL_MEMORY=$(grep "^MemTotal:" /proc/meminfo | awk '{print $2}')
MYSQL_MEMORY=$(ps aux | grep mysql | grep -v "grep" | grep "^mysql" | awk '{print $6}' | sort | head -n 1)
APACHE_MEMORY_PROCESSES=$(ps aux | grep 'apache' | grep -v "grep" | awk '{print $6}' | sort)

APACHE_INSTANCES=0
APACHE_TOTAL_MEMORY=0
for i in ${APACHE_MEMORY_PROCESSES}
do
    APACHE_TOTAL_MEMORY=$(( ${APACHE_TOTAL_MEMORY} + ${i} ))
    APACHE_INSTANCES=$(( ${APACHE_INSTANCES} + 1 ))
done
APACHE_MEMORY=$(( ${APACHE_TOTAL_MEMORY} / ${APACHE_INSTANCES} ))

TOTAL_MEMORY_MB=$(( ${TOTAL_MEMORY} / 1024 ))
MYSQL_MEMORY_MB=$(( ${MYSQL_MEMORY} / 1024 ))
APACHE_MEMORY_MB=$(( ${APACHE_MEMORY} / 1024 ))

LEFT_MEMORY=$(( ${TOTAL_MEMORY_MB} - ${MYSQL_MEMORY_MB} - 50 ))
MAX_CLIENT=$(( ${LEFT_MEMORY} / ${APACHE_MEMORY_MB} ))

echo "MaxClients=${MAX_CLIENT}"
```

In pratica questo numero viene calcolato con questa formula:

**(TOTAL_RAM - MYSQL_RAM - 50MB) / APACHE_RAM**

Quindi modifica */etc/apache2/apache2.conf* su Debian/Ubuntu e */etc/httpd/conf/httpd.conf* su RedHat/CentOS e imposta la sezione prefork così:

```
<IfModule prefork.c>
    StartServer 5
    MinSpareServers 5
    MaxSpareServers 10
    MaxClients 300            # value calculated
    MaxRequestPerChild 3000   # 3000 is a good number, avoid to leave it at 0
</IfModule>
```

Imposta ora alcuni parametri che influiscono su sicurezza e prestazioni.
A seconda della tua distribuzione potrebbero essere già impostati nei seguenti file:

Debian/Ubuntu:

 - */etc/apache2/apache2.conf*
 - */etc/apache2/conf.d/security*

RedHat/CentOS:

 - */etc/httpd/conf/httpd.conf*
 - */etc/httpd/conf/extra/httpd-default.conf*

```
ServerTokens Prod
ServerSignature Off
HostnameLookups Off
Timeout 45
KeepAlive On
MaxKeepAliveRequests 100
KeepAliveTimeout 15
```

Ora testa la configurazione di Apache e, se tutto va bene, riavvia il web server:

```
apachectl configtest

/etc/init.d/httpd restart    # RedHat/CentOS
/etc/init.d/apache2 restart  # Debian/Ubuntu
```
