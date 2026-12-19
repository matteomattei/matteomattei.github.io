---
title: Setup completo di un web server con Debian 8 (Jessie)
description: "Configura passo passo un web server Debian 8 Jessie: Apache, Varnish, PHP, MySQL, phpMyAdmin, Postfix, firewall Shorewall e vsftpd per l'FTP."
date: '2016-02-20'
url: /it/full-web-server-setup-with-debian-8-jessie/
slug: full-web-server-setup-with-debian-8-jessie
topic: linux
topics:
- linux
tags:
- linux
- server
- mysql
- varnish
- debian
- php
- iptables
- postfix
---
> **Versione più recente:** [Setup completo di un web server con Debian 12 (Bookworm)](/it/full-web-server-setup-with-debian-12-bookworm/)

## Configura bash e aggiorna il sistema

```
cp /etc/skel/.bashrc /root/.bashrc
apt-get update
apt-get dist-upgrade
```

## Configura correttamente l'hostname
Assicurati di avere le due righe seguenti (con lo stesso formato) all'inizio del file */etc/hosts*:

```
127.0.0.1       localhost.localdomain localhost
xxx.xxx.xxx.xxx web1.myserver.com web1
```

Nota: *xxx.xxx.xxx.xxx* è l'indirizzo IP pubblico assegnato al tuo server.

## Installa tutti i pacchetti necessari
```
apt-get install php5 mysql-server mysql-client apache2 iptables phpmyadmin varnish shorewall vsftpd php5-cli php5-curl php5-dev php5-gd php5-imagick php5-imap php5-memcache php5-pspell php5-recode php5-sqlite php5-tidy php5-xcache php5-xmlrpc php-pear php-xml-rpc postfix apg ca-certificates heirloom-mailx
```

### MySQL/phpMyAdmin:

 - mysql root password: xxx
 - repeat mysql root password: xxx
 - web server to reconfigure automatically: **apache2**
 - configure database for phpmyadmin with dbconfig-common? **Yes**
 - Password of the database's administrative user: xxx
 - Password for phpmyadmin: xxx
 - Password confirmation: xxx

### Postfix:

 - Seleziona **Internet Site**
 - System mail name: (inserisci qui l'FQDN, per esempio web1.myserver.com)


## Configura FTP
Ferma il server VSFTP:

```
/etc/init.d/vsftpd stop
```

Fai un backup della configurazione:

```
mv /etc/vsftpd.conf /etc/vsftpd.conf.backup
```

Aggiungi la nuova configurazione:

```
listen=YES
listen_port=21
anonymous_enable=NO
local_enable=YES
guest_enable=YES
guest_username=nobody
user_sub_token=$USER
local_root=/var/www/vhosts/$USER
virtual_use_local_privs=YES
user_config_dir=/etc/vsftpd/users
pam_service_name=vsftpd_local_and_virtual
chroot_local_user=YES
chroot_list_enable=YES
chroot_list_file=/etc/vsftpd/chroot_list
ftpd_banner=Welcome to my ftp server
write_enable=YES
download_enable=YES
dirlist_enable=YES
local_umask=022
dirmessage_enable=YES
xferlog_enable=YES
xferlog_file=/var/log/xferlog
connect_from_port_20=YES
connect_timeout=60
data_connection_timeout=300
idle_session_timeout=300
local_max_rate=0
max_clients=0
max_per_ip=3
```

Crea un file chroot_list vuoto:

```
mkdir /etc/vsftpd
touch /etc/vsftpd/chroot_list
```

Installa il modulo PAM per gli utenti virtuali:

```
apt-get install libpam-pwdfile
```

E configuralo creando il file ```/etc/pam.d/vsftpd_local_and_virtual``` con questo contenuto:

```
# Standard behaviour for ftpd(8).
auth    required        pam_listfile.so item=user sense=deny file=/etc/ftpusers onerr=succeed

# first try to authenticate local users
auth    sufficient      pam_unix.so

# if that failed, login with virtual user
auth    required        pam_pwdfile.so  pwdfile /etc/vsftpd/passwd

# pam_pwdfile doesn't come with account, so we just permit on success
account required        pam_permit.so
```

Avvia il server VSFTP:

```
/etc/init.d/vsftpd start
```

## Configura Apache
Ferma il web server Apache:

```
/etc/init.d/apache2 stop
```

Fai un backup della configurazione di Apache:

```
cp /etc/apache2/apache2.conf /etc/apache2/apache2.conf.backup
```

Modifica le seguenti righe in */etc/apache2/apache2.conf*:

 - Da **Timeout 300** a **Timeout 45**
 - Da **KeepAliveTimeout 5** a **KeepAliveTimeout 15**

Modifica */etc/apache2/mods-enabled/mpm_prefork.conf*:

```
<IfModule mpm_prefork_module>
        StartServers             5
        MinSpareServers          5
        MaxSpareServers          10
        MaxRequestWorkers        150
        MaxConnectionsPerChild   10000
</IfModule>
```

Modifica */etc/apache2/ports.conf* e cambia la porta **80** in **8080**, visto che useremo Varnish:

```
Listen 8080
```

Cambia la porta (da **80** a **8080**) anche nel virtual host di default */etc/apache2/sites-enabled/000-default.conf*.
Ora riavvia Apache:

```
/etc/init.d/apache2 restart
```

## Configura Varnish
Ferma il demone Varnish:

```
/etc/init.d/varnish stop
```

Apri */etc/varnish/default.vcl* e assicurati che la sezione backend sia così:

```
backend default {
    .host = "127.0.0.1";
    .port = "8080";
    .connect_timeout = 600s;
    .first_byte_timeout = 600s;
    .between_bytes_timeout = 600s;
}
```

Ora modifica */etc/default/varnish* e imposta la variabile **DAEMON_OPTS** così:

```
DAEMON_OPTS="-a :80 \
             -T localhost:6082 \
             -f /etc/varnish/default.vcl \
             -S /etc/varnish/secret \
             -s malloc,256m"
```

Ora dobbiamo fare qualche modifica anche agli script di systemd (questo passaggio è obbligatorio su Debian Jessie!), dato che systemd non considera le impostazioni di /etc/default/varnish:

```
cp /lib/systemd/system/varnish.service /etc/systemd/system/
```

Modifica */etc/systemd/system/varnish.service* e cambia la porta 6081 in porta 80:

```
[Unit]
Description=Varnish HTTP accelerator

[Service]
Type=forking
LimitNOFILE=131072
LimitMEMLOCK=82000
ExecStartPre=/usr/sbin/varnishd -C -f /etc/varnish/default.vcl
ExecStart=/usr/sbin/varnishd -a :80 -T localhost:6082 -f /etc/varnish/default.vcl -S /etc/varnish/secret -s malloc,256m
ExecReload=/usr/share/varnish/reload-vcl

[Install]
WantedBy=multi-user.target
```

Riavvia Varnish:

```
systemctl daemon-reload
systemctl restart varnish.service
```

## Configura MySQL

Correggi l'avviso di configurazione di MySQL:

```
sed -i "{s/^key_buffer/key_buffer_size/g}" /etc/mysql/my.cnf
```

Abilita lo slow query log di MySQL (spesso utile quando si fa il debug di pagine che si caricano lentamente):

```
sed -i "{s/^#slow_query_log_file /slow_query_log_file /g}" /etc/mysql/my.cnf
sed -i "{s/^#slow_query_log /slow_query_log /g}" /etc/mysql/my.cnf
sed -i "{s/^#long_query_time /long_query_time /g}" /etc/mysql/my.cnf
sed -i "{s/^#log_queries_not_using_indexes/log_queries_not_using_indexes/g}" /etc/mysql/my.cnf
```

MySQL è ora configurato, quindi riavvialo:

```
/etc/init.d/mysql restart
```

## Configura le regole del firewall Shorewall
Copia la configurazione di default per una sola interfaccia:

```
cd /usr/share/doc/shorewall/examples/one-interface
cp interfaces /etc/shorewall/
cp policy /etc/shorewall/
cp rules /etc/shorewall/
cp zones /etc/shorewall/
```

Ora apri il file */etc/shorewall/policy* e cambia la riga:

```
net             all             DROP            info
```

rimuovendo la direttiva *info*, dato che riempie i log di sistema:

```
net             all             DROP
```

Ora apri */etc/shorewall/rules* e aggiungi le seguenti regole in fondo al file:

```
HTTP/ACCEPT     net             $FW
SSH/ACCEPT      net             $FW
FTP/ACCEPT      net             $FW

# real apache since varnish listens on port 80
#ACCEPT         net             $FW             tcp             8080
```

NOTA: se vuoi permettere il traffico ICMP (Ping) da un host remoto specifico, devi aggiungere una regola simile alla seguente, dove xxx.xxx.xxx.xxx è l'indirizzo IP remoto, prima della regola **Ping(DROP)**:

```
Ping(ACCEPT)    net:xxx.xxx.xxx.xxx       $FW
```

Ora modifica */etc/default/shorewall* e cambia **startup=0** in **startup=1**.
Sei ora pronto ad avviare il firewall:

```
/etc/init.d/shorewall start
```

## Configura Postfix
Ferma il server Postfix:

```
/etc/init.d/postfix stop
```

Modifica */etc/mailname* e imposta il nome di dominio del tuo server, per esempio:

```
server1.mycompany.com
```

Poi, per monitorare il traffico di posta generato da PHP, devi modificare */etc/php5/apache2/php.ini*. Vai alla sezione **[mail function]** e imposta le seguenti due opzioni:

```
sendmail_path = /usr/local/bin/sendmail-wrapper
auto_prepend_file = /usr/local/bin/env.php
```

Ora crea i due file qui sopra in */usr/local/bin*:

### sendmail-wrapper:

```
#!/bin/sh
logger -p mail.info sendmail-wrapper.sh: site=${HTTP_HOST}, client=${REMOTE_ADDR}, script=${SCRIPT_NAME}, pwd=${PWD}, uid=${UID}, user=$(whoami)
/usr/sbin/sendmail -t -i $*
```

### env.php:

```
<?php
putenv("HTTP_HOST=".@$_SERVER["HTTP_HOST"]);
putenv("SCRIPT_NAME=".@$_SERVER["SCRIPT_NAME"]);
putenv("SCRIPT_FILENAME=".@$_SERVER["SCRIPT_FILENAME"]);
putenv("DOCUMENT_ROOT=".@$_SERVER["DOCUMENT_ROOT"]);
putenv("REMOTE_ADDR=".@$_SERVER["REMOTE_ADDR"]);
?>
```

Ora rendili entrambi eseguibili:

```
chmod +x /usr/local/bin/sendmail-wrapper
chmod +x /usr/local/bin/env.php
```

Aggiungi anche */usr/local/bin/* alla lista open_basedir di PHP in */etc/apache2/conf-enabled/phpmyadmin.conf*:

```
php_admin_value open_basedir /usr/share/phpmyadmin/:/etc/phpmyadmin/:/var/lib/phpmyadmin/:/usr/local/bin/
```

Riavvia Postfix:

```
/etc/init.d/postfix start
```

## Prepara l'ambiente
Crea tutte le cartelle e i file necessari:

```
mkdir /root/cron_scripts
mkdir -p /var/www/vhosts
mkdir -p /etc/vsftpd/users
touch /etc/vsftpd/passwd
```

Ora scarica tutti gli strumenti per gestire il server in locale:

```
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/ADD_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/ADD_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/ADD_FTP_VIRTUAL_USER.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/ALIAS_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/DEL_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/DEL_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/DEL_FTP_VIRTUAL_USER.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/DOMAIN_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/MYSQL_CREATE.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/UPDATE_ALL_FTP_PASSWORD.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/UPDATE_FTP_PASSWORD.sh
chmod 770 *.sh
```

Scarica anche gli strumenti che verranno usati da cron:

```
cd /root/cron_scripts
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/cron_scripts/backup_mysql.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian7/LAMP_24/cron_scripts/mysql_optimize.sh
chmod 770 *.sh
```

 - Modifica */root/ADD_DOMAIN.sh* e cambia la variabile **ADMIN_EMAIL** con il tuo indirizzo email.
 - Modifica */root/MYSQL_CREATE.sh* e cambia la variabile **MYSQL_ROOT_PASSWORD** con la password di root di MySQL.
 - Modifica */root/cron_scripts/backup_mysql.sh* e cambia la variabile **DB_PASSWORD** con la password di root di MySQL e **MAIL_NOTIFICATION** con il tuo indirizzo email.
 - Modifica */root/cron_scripts/mysql_optimize.sh* e cambia la variabile **MYSQL_ROOT_PASSWORD** con la password di root di MySQL.

## Configura cron
Modifica */etc/crontab* e aggiungi le seguenti righe in fondo:

```
# mysql optimize tables
3  4  *  *  7   root    /root/mysql_optimize.sh

# mysql backup
32 4  *  *  *   root    /root/backup_mysql.sh

```
