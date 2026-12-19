---
title: Backup del server su mega.co.nz con megatools
description: In questo articolo ti mostro come compilare megatools su Debian 7 Wheezy e usarlo per fare il backup dei dati del tuo server su Mega.co.nz.
date: '2015-02-13'
url: /it/backup-your-server-on-mega-co-nz-using-megatools/
slug: backup-your-server-on-mega-co-nz-using-megatools
topic: linux
topics:
- linux
tags:
- linux
- bash
- backup
- megatools
---
[**Mega**](http://mega.co.nz) è un fantastico e sicuro servizio cloud online che offre 50GB di spazio gratuito. Così ho pensato che sarebbe stato ottimo usarlo come servizio di backup aggiuntivo per i miei server Linux. Per fortuna esiste una buona libreria con degli strumenti per accedere allo storage di Mega dalla riga di comando di Linux. Questi strumenti si chiamano [**megatools**](https://github.com/megous/megatools) e sono rilasciati sotto licenza GPLv2.

In questo post ti mostro come compilare, installare e configurare un sistema di backup completo per il tuo server usando Mega e MegaTools.

Prima di tutto registra un account su Mega a [http://mega.co.nz](http://mega.co.nz), poi segui queste istruzioni per compilare e installare megatools.

```
#!/bin/bash

VERSION="1.9.95"

apt-get install -y build-essentials pkg-config libglib2.0-dev libssl-dev libcurl4-openssl-dev libfuse-dev glib-networking

wget http://megatools.megous.com/builds/megatools-${VERSION}.tar.gz
tar xzf megatools-${VERSION}.tar.gz
cd megatools-${VERSION}
./configure && make && make install && ldconfig
```

*Nota: le istruzioni qui sopra sono valide per Debian 7 Wheezy e Debian 8 Jessie. Se hai una distribuzione Linux diversa, installa le dipendenze necessarie.*

Ora che hai MegaTools installato in /usr/local/bin, crea un file di configurazione con le tue credenziali in **/root/.megarc**:

```
[Login]
Username = Your_Mega_Username
Password = Your_Mega_Password
```

Dato che la password è in chiaro, è importante proteggere il file:

```
chmod 640 /root/.megarc
```

Ora prova l'installazione di Mega e le credenziali di accesso:

```
root@debian:~# megals 
/Contacts
/Inbox
/Root
/Trash
```

Se tutto va bene, sei pronto a preparare lo script di backup. Crea un nuovo file chiamato **megabackup.sh** e mettilo in /root:

```bash
#!/bin/bash

SERVER="servername"
DAYS_TO_BACKUP=7
WORKING_DIR="/root/backup_tmp_dir"

BACKUP_MYSQL="true"
MYSQL_USER="root"
MYSQL_PASSWORD="MyRootPassword"

DOMAINS_FOLDER="/var/www"

##################################
# Create local working directory and collect all data
rm -rf ${WORKING_DIR}
mkdir ${WORKING_DIR}
cd ${WORKING_DIR}

# Backup /etc folder
cd /
tar cJf ${WORKING_DIR}/etc.tar.gx etc
cd - > /dev/null

# Backup MySQL
if [ "${BACKUP_MYSQL}" = "true" ]
then
        mkdir ${WORKING_DIR}/mysql
        for db in $(mysql -u${MYSQL_USER} -p${MYSQL_PASSWORD} -e 'show databases;' | grep -Ev "^(Database|mysql|information_schema|performance_schema|phpmyadmin)$")
        do
                #echo "processing ${db}"
                mysqldump --opt -u${MYSQL_USER} -p${MYSQL_PASSWORD} "${db}" | gzip > ${WORKING_DIR}/mysql/${db}_$(date +%F_%T).sql.gz
        done
        #echo "all db now"
        mysqldump --opt -u${MYSQL_USER} -p${MYSQL_PASSWORD} --events --ignore-table=mysql.event --all-databases | gzip > ${WORKING_DIR}/mysql/ALL_DATABASES_$(date +%F_%T).sql.gz
fi

# Backup domains
mkdir ${WORKING_DIR}/domains
for folder in $(find ${DOMAINS_FOLDER} -mindepth 1 -maxdepth 1 -type d)
do
        cd $(dirname ${folder})
        tar cJf ${WORKING_DIR}/domains/$(basename ${folder}).tar.xz $(basename ${folder})
        cd - > /dev/null
done
##################################
# Workaround to prevent dbus error messages
export $(dbus-launch)

# Create base backup folder
[ -z "$(megals --reload /Root/backup_${SERVER})" ] && megamkdir /Root/backup_${SERVER}

# Remove old logs
while [ $(megals --reload /Root/backup_${SERVER} | grep -E "/Root/backup_${SERVER}/[0-9]{4}-[0-9]{2}-[0-9]{2}$" | wc -l) -gt ${DAYS_TO_BACKUP} ]
do
        TO_REMOVE=$(megals --reload /Root/backup_${SERVER} | grep -E "/Root/backup_${SERVER}/[0-9]{4}-[0-9]{2}-[0-9]{2}$" | sort | head -n 1)
        megarm ${TO_REMOVE}
done

# Create remote folder
curday=$(date +%F)
megamkdir /Root/backup_${SERVER}/${curday} 2> /dev/null

# Backup now!!!
megasync --reload --no-progress -l ${WORKING_DIR} -r /Root/backup_${SERVER}/${curday} > /dev/null

# Kill DBUS session daemon (workaround)
kill ${DBUS_SESSION_BUS_PID}
rm -f ${DBUS_SESSION_BUS_ADDRESS}

# Clean local environment
rm -rf ${WORKING_DIR}
exit 0
```

Rendilo eseguibile e accessibile solo a root:

```
chmod 750 /root/megabackup.sh
```

Ora ti basta impostare un cron job che esegua il backup ogni giorno:

```
04 04 * * * root /root/megabackup.sh
```

Aggiornamento 2015-02-14: MegaFuse
---------------------------

Di recente ho trovato uno strumento migliore per quello di cui ho bisogno, si chiama [MegaFuse](https://github.com/matteoserva/MegaFuse) e funziona come un mount point di Linux.
Prima di tutto scarica tutte le dipendenze necessarie:

```
apt-get install libcrypto++-dev libcurl4-openssl-dev libdb5.1++-dev libfreeimage-dev libreadline-dev libfuse-dev make
```

Poi scarica MegaFuse e compilalo:

```
git clone https://github.com/matteoserva/MegaFuse
cd MegaFuse
make
```

Ora crea un file di configurazione **/root/.megafuse.conf** con le tue credenziali di Mega:

```
USERNAME = your_mega_email
PASSWORD = your_mega_password
MOUNTPOINT = /mnt
```

La configurazione qui sopra presuppone che userai /mnt come mount point (cambialo se vuoi).

Proteggilo allo stesso modo:

```
chmod 640 /root/.megafuse.conf
```

Ed ecco lo script *rivisitato* per fare il backup:

```bash
#!/bin/bash
 
SERVER="web1"
DAYS_TO_BACKUP=7
WORKING_DIR="/root/backup_tmp_dir"
 
BACKUP_MYSQL="true"
MYSQL_USER="root"
MYSQL_PASSWORD="your_db_root_password"
 
DOMAINS_FOLDER="/var/www"
 
##################################
# Create local working directory and collect all data
rm -rf ${WORKING_DIR}
mkdir ${WORKING_DIR}
cd ${WORKING_DIR}
 
# Backup /etc folder
cd /
tar cJf ${WORKING_DIR}/etc.tar.gx etc
cd - > /dev/null
 
# Backup MySQL
if [ "${BACKUP_MYSQL}" = "true" ]
then
        mkdir ${WORKING_DIR}/mysql
        for db in $(mysql -u${MYSQL_USER} -p${MYSQL_PASSWORD} -e 'show databases;' | grep -Ev "^(Database|mysql|information_schema|performance_schema|phpmyadmin)$")
        do
                #echo "processing ${db}"
                mysqldump --opt -u${MYSQL_USER} -p${MYSQL_PASSWORD} "${db}" | gzip > ${WORKING_DIR}/mysql/${db}_$(date +%F_%T).sql.gz
        done
        #echo "all db now"
        mysqldump --opt -u${MYSQL_USER} -p${MYSQL_PASSWORD} --events --ignore-table=mysql.event --all-databases | gzip > ${WORKING_DIR}/mysql/ALL_DATABASES_$(date +%F_%T).sql.gz
fi
 
# Backup domains
mkdir ${WORKING_DIR}/domains
for folder in $(find ${DOMAINS_FOLDER} -mindepth 1 -maxdepth 1 -type d)
do
        cd $(dirname ${folder})
        tar cJf ${WORKING_DIR}/domains/$(basename ${folder}).tar.xz $(basename ${folder})
        cd - > /dev/null
done
##################################
/root/MegaFuse -c /root/.megafuse.conf &> /dev/null &
while true
do
        [ ! -z "$(ls /mnt/)" ] && break
        sleep 1
done
# Now we are sure /mnt is mounted
[ ! -d /mnt/backup_${SERVER} ] && mkdir -p /mnt/backup_${SERVER}
 
# Remove old logs
while [ $(ls /mnt/backup_${SERVER}/ | grep -E "^[0-9]{4}-[0-9]{2}-[0-9]{2}$" | wc -l) -gt ${DAYS_TO_BACKUP} ]
do
        TO_REMOVE=$(ls /mnt/backup_${SERVER}/ | grep -E "^[0-9]{4}-[0-9]{2}-[0-9]{2}$" | sort | head -n 1)
        rm -rf /mnt/backup_${SERVER}/${TO_REMOVE}
done
 
# Create remote folder
curday="$(date +%F)"

# Backup now!!!
mv ${WORKING_DIR} /mnt/backup_${SERVER}/${curday}
sync; sync; sync

# Clean local environment (just to make sure)
rm -rf ${WORKING_DIR}
umount /mnt
exit 0
```

Ora puoi configurare il cron job:

```
04 04 * * * root /root/megafusebackup.sh
```
