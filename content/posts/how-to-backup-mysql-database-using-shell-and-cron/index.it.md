---
title: Come fare il backup di un database MySQL con shell e cron
seoTitle: Backup dei database MySQL con shell e cron
description: Uno script shell da lanciare con cron che salva ogni database MySQL in un file gzip separato con mysqldump e ti avvisa via email se il backup fallisce.
date: '2014-12-03'
url: /it/how-to-backup-mysql-database-using-shell-and-cron/
slug: how-to-backup-mysql-database-using-shell-and-cron
topic: linux
topics:
- linux
tags:
- linux
- cron
- mysql
- backup
---
Dato che l'ho fatto decine di volte e ogni volta ho riscritto il codice da zero, ho deciso di scrivere un semplice script per fare il backup di tutti i database MySQL separatamente, per non reinventare ogni volta la ruota.

Lo script seguente va configurato con:

- l'utente root di MySQL.
- la password dell'utente root di MySQL.
- l'indirizzo email a cui ricevere le notifiche in caso di errori.
- la cartella di destinazione dei backup.
- il numero di copie da tenere prima di sovrascrivere il backup più vecchio.

```bash
#!/bin/bash

DB_USER="root"
DB_PASSWORD="yourdbrootpassword"
MAIL_NOTIFICATION="matteo.mattei@gmail.com"
BACKUP_FOLDER="/root/mysql_backup"
NUM_COPIES=7

for db in $(mysql -u${DB_USER} -p${DB_PASSWORD} -e 'show databases;' | grep -Ev "^(Database|mysql|information_schema)$")
do
    echo "processing ${db}"
    [ -d "${BACKUP_FOLDER}/${db}" ] || mkdir -p "${BACKUP_FOLDER}/${db}"
    cd "${BACKUP_FOLDER}/${db}"
    mysqldump --opt -u${DB_USER} -p${DB_PASSWORD} "${db}" | gzip > dump_$(date +%F_%T).sql.gz || mail -s "error backing up database ${db}" ${MAIL_NOTIFICATION}
    while [ `ls dump_* | wc -l` -gt ${NUM_COPIES} ]
    do
        FIRST=`ls -t dump_* | tail -n1`
        rm -f "${FIRST}"
    done
done

mkdir -p ${BACKUP_FOLDER}/ALL_DATABASES
cd ${BACKUP_FOLDER}/ALL_DATABASES
mysqldump --opt -u${DB_USER} -p${DB_PASSWORD} --events --ignore-table=mysql.event --all-databases | gzip > all_$(date +%F_%T).sql.gz || mail -s "error backing up all databases" ${MAIL_NOTIFICATION}
while [ `ls all_* | wc -l` -gt ${NUM_COPIES} ]
do
    FIRST=`ls -t all_* | tail -n1`
    rm -f "${FIRST}"
done
```

NOTA: dato che la password di root di MySQL è in chiaro, è importante limitare l'accesso allo script:

```
chown root.root mysql_backup.sh
chmod 770 mysql_backup.sh
```

Poi, per impostare un cron job che lo esegua automaticamente ogni giorno, apri */etc/crontab* e aggiungi la riga seguente in fondo:

```
# mysql backup
32 4  *  *  *   root    /root/mysql_backup.sh
```
