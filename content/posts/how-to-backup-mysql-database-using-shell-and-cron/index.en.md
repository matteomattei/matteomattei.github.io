---
title: How to backup MySQL database using shell and cron
seoTitle: How to backup MySQL database using shell and cron
description: A shell script for cron that dumps every MySQL database to its own gzip file with mysqldump, plus a full dump, and emails you if a backup fails.
date: '2014-12-03'
url: /how-to-backup-mysql-database-using-shell-and-cron/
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
Given that I did it dozens of times and every time I rewrote the code from scratch, I decided to write a simple script to back up all MySQL databases separately, so as not to reinvent the wheel every time.

The following script must be configured with:

- the MySQL root user.
- the password of MySQL root user.
- the email address to receive the notifications in case of failures.
- the destination folder of the backups.
- the number of copies to keep before overwriting the old backup.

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

NOTE: given that the MySQL root password is in clear text, it is important to limit access to the script:

```
chown root.root mysql_backup.sh
chmod 770 mysql_backup.sh
```

Then, to set up a cron job that does it automatically every day, open */etc/crontab* and add the following line at the bottom:

```
# mysql backup
32 4  *  *  *   root    /root/mysql_backup.sh
```
