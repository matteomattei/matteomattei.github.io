---
title: Backup your server on mega.co.nz using megatools
description: In this article I show you how to compile megatools on Debian 7 Wheezy and use it to backup your server data on Mega.co.nz.
date: '2015-02-13'
url: /backup-your-server-on-mega-co-nz-using-megatools/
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
[**Mega**](http://mega.co.nz) is a wonderful and secure online cloud service that offers 50GB of free storage. So I thought it would be great to use it as an additional backup service for my Linux servers. Fortunately there is a good library and a set of tools to access Mega storage from the Linux command line. These tools are called [**megatools**](https://github.com/megous/megatools) and they are released under the GPLv2 license.

In this post I will show you how to compile, install and configure a full backup system for your server using Mega and MegaTools.

First of all, register an account with Mega at [http://mega.co.nz](http://mega.co.nz), then follow these instructions to compile and install megatools.

```
#!/bin/bash

VERSION="1.9.95"

apt-get install -y build-essentials pkg-config libglib2.0-dev libssl-dev libcurl4-openssl-dev libfuse-dev glib-networking

wget http://megatools.megous.com/builds/megatools-${VERSION}.tar.gz
tar xzf megatools-${VERSION}.tar.gz
cd megatools-${VERSION}
./configure && make && make install && ldconfig
```

*Note: the above instructions are valid for Debian 7 Wheezy and Debian 8 Jessie. If you have a different Linux distribution, please install the required dependencies.*

Now that you have MegaTools installed in /usr/local/bin, create a configuration file with your credentials in **/root/.megarc**:

```
[Login]
Username = Your_Mega_Username
Password = Your_Mega_Password
```

Since the password is in clear text, it is important to protect the file:

```
chmod 640 /root/.megarc
```

Now test your Mega installation and login credentials:

```
root@debian:~# megals 
/Contacts
/Inbox
/Root
/Trash
```

If all goes well, you are ready to prepare your backup script. Create a new file called **megabackup.sh** and place it in /root:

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

Make it executable and accessible only to root:

```
chmod 750 /root/megabackup.sh
```

You only need to set up a cron job now to run the backup every day:

```
04 04 * * * root /root/megabackup.sh
```

Update 2015-02-14: MegaFuse
---------------------------

I recently found a better tool to meet my needs. It is called [MegaFuse](https://github.com/matteoserva/MegaFuse) and it works like a Linux mount point.
First of all, download all the needed dependencies:

```
apt-get install libcrypto++-dev libcurl4-openssl-dev libdb5.1++-dev libfreeimage-dev libreadline-dev libfuse-dev make
```

Then download MegaFuse and compile it:

```
git clone https://github.com/matteoserva/MegaFuse
cd MegaFuse
make
```

Now create a configuration file **/root/.megafuse.conf** with your Mega credentials:

```
USERNAME = your_mega_email
PASSWORD = your_mega_password
MOUNTPOINT = /mnt
```

The above configuration assumes you will use /mnt as your mount point (change it if you want).

Protect it in the same way:

```
chmod 640 /root/.megafuse.conf
```

And this is the *revisited* script to do the backup:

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

You can now configure the cron job:

```
04 04 * * * root /root/megafusebackup.sh
```

