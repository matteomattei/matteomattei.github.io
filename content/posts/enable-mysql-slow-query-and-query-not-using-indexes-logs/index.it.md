---
title: Abilitare i log delle slow query e delle query che non usano indici in MySQL
seoTitle: Log delle slow query e delle query senza indici in MySQL
description: "Trova le query lente di MySQL: abilita in my.cnf lo slow query log e il log delle query che non usano indici, su Debian o Red Hat, e riavvia MySQL."
date: '2016-08-09'
url: /it/enable-mysql-slow-query-and-query-not-using-indexes-logs/
slug: enable-mysql-slow-query-and-query-not-using-indexes-logs
topic: linux
topics:
- linux
tags:
- mysql
- server
- debug
---

A volte, specialmente in produzione, è importante monitorare come si comporta il database. In generale, quando vedi che i siti web sono lenti a caricarsi e/o ci sono forti picchi di CPU/RAM su MySQL, è una buona idea abilitare il log delle slow query e delle query che non usano indici. Per farlo, modifica */etc/mysql/my.cnf* su Debian (e derivate) oppure */etc/my.cnf* su RedHat (e derivate) e aggiungi le seguenti righe:

```
slow_query_log_file = /var/log/mysql/mysql-slow.log
slow_query_log = 1
long_query_time = 2
log_queries_not_using_indexes
```

Prima di riavviare il server MySQL, crea il file di log e imposta i permessi corretti:

```
touch /var/log/mysql/mysql-slow.log
chown mysql.mysql /var/log/mysql/mysql-slow.log
```

Ora puoi riavviare il server MySQL e verificare che il nuovo file di log (*/var/log/mysql/mysql-slow.log*) venga popolato correttamente:

```
/etc/init.d/mysql restart
```

**Nota**: ti consiglio di tenere abilitato il log delle slow query solo durante il debug, perché consuma molte risorse e, a seconda del codice della tua applicazione, il file di log può diventare enorme in pochi giorni.
