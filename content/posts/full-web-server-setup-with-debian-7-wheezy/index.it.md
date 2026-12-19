---
title: Setup completo di un web server con Debian 7 (Wheezy)
description: "Configura passo passo un web server Debian 7 Wheezy: Apache, Varnish, PHP, MySQL, phpMyAdmin, Postfix, firewall Shorewall e vsftpd per l'FTP."
date: '2014-12-08'
url: /it/full-web-server-setup-with-debian-7-wheezy/
slug: full-web-server-setup-with-debian-7-wheezy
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
apt-get install php5 mysql-server mysql-client apache2 iptables phpmyadmin varnish shorewall vsftpd php5-cli php5-curl php5-dev php5-gd php5-idn php5-imagick php5-imap php5-memcache php5-ming php5-pspell php5-recode php5-snmp php5-sqlite php5-tidy php5-xcache php5-xmlrpc php-apc php-pear php-xml-rpc postfix apg ca-certificates heirloom-mailx
```

### MySQL/PhpMyAdmin:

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


## Configurazione di FTP
Ferma il server VSFTP:

```
/etc/init.d/vsftpd stop
```

Crea un backup della configurazione:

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
touch /etc/vsftpd/chroot_list
```

Avvia il server VSFTP:

```
/etc/init.d/vsftpd start
```

## Configurazione di Apache
Ferma il web server Apache:

```
/etc/init.d/apache2 stop
```

Fai un backup della configurazione di Apache:

```
cp /etc/apache2/apache2.conf /etc/apache2/apache2.conf.backup
```

Modifica le righe seguenti in */etc/apache2/apache2.conf*

 - Da **Timeout 300** a **Timeout 45**
 - Da **KeepAliveTimeout 5** a **KeepAliveTimeout 15**
 - Cambia la sezione **mpm_prefork_module** come segue:

```
  <IfModule mpm_prefork_module>
      StartServers         5
      MinSpareServers      5
      MaxSpareServers      10
      ServerLimit          400
      MaxClients           400
      MaxRequestsPerChild  10000
  </IfModule>
```

Modifica */etc/apache2/ports.conf* e cambia la porta **80** con **8080**, dato che useremo Varnish:

```
NameVirtualHost *:8080
Listen 8080
```

Cambia la porta (da **80** a **8080**) anche nel virtual host predefinito */etc/apache2/sites-enabled/000-default*.
Ora riavvia Apache:

```
/etc/init.d/apache2 restart
```

## Configurazione di Varnish
Ferma il demone Varnish:

```
/etc/init.d/varnish stop
```

Apri */etc/varnish/default.vcl* e assicurati che la sezione backend sia fatta così:

```
backend default {
    .host = "127.0.0.1";
    .port = "8080";
    .connect_timeout = 600s;
    .first_byte_timeout = 600s;
    .between_bytes_timeout = 600s;
}
```

Ora modifica */etc/default/varnish* e imposta la variabile **DAEMON_OPTS** in questo modo:

```
DAEMON_OPTS="-a :80 \
                -T localhost:6082 \
                -f /etc/varnish/default.vcl \
                -p thread_pools=4 \
                -p thread_pool_max=1500 \
                -p listen_depth=2048 \
                -p lru_interval=1800 \
                -h classic,169313 \
                -p max_restarts=6 \
                -p connect_timeout=600 \
                -p send_timeout=2000 \
                -s malloc,2G"
```

Riavvia Varnish:

```
/etc/init.d/varnish restart
```

## Configurazione di MySQL
MySQL è già configurato. Ti basta attivare il log delle query lente (spesso utile quando si indagano caricamenti di pagina lenti). Per farlo, apri */etc/mysql/my.cnf* e decommenta le due righe seguenti:

```
log_slow_queries       = /var/log/mysql/mysql-slow.log
long_query_time = 2

```

## Configura le regole del firewall Shorewall
Copia la configurazione predefinita per una sola interfaccia:

```
cp /usr/share/doc/shorewall/examples/one-interface/interfaces /etc/shorewall/interfaces
cp /usr/share/doc/shorewall/examples/one-interface/policy /etc/shorewall/policy
cp /usr/share/doc/shorewall/examples/one-interface/rules /etc/shorewall/rules
cp /usr/share/doc/shorewall/examples/one-interface/zones /etc/shorewall/zones
```

Ora apri il file */etc/shorewall/policy* e cambia la riga:

```
net             all             DROP            info
```

togliendo la direttiva *info*, dato che riempie i log di sistema:

```
net             all             DROP
```

Ora apri */etc/shorewall/rules* e aggiungi le regole seguenti in fondo al file:

```
HTTP/ACCEPT     net             $FW
SSH/ACCEPT      net             $FW
FTP/ACCEPT      net             $FW

# real apache since varnish listens on port 80
#ACCEPT         net             $FW             tcp             8080
```

NOTA: nel caso tu voglia permettere il traffico ICMP (Ping) da host remoti specifici, devi aggiungere una regola simile alla seguente, dove xxx.xxx.xxx.xxx è l'indirizzo IP remoto, prima della regola **Ping(DROP)**:

```
Ping(ACCEPT)    net:xxx.xxx.xxx.xxx       $FW
```

Ora modifica */etc/default/shorewall* e cambia **startup=0** in **startup=1**.
Ora puoi avviare il firewall:

```
/etc/init.d/shorewall start
```

## Configurazione di Postfix
Ferma il server Postfix:

```
/etc/init.d/postfix stop
```

Modifica */etc/mailname* e imposta il nome di dominio del tuo server, per esempio:

```
server1.mycompany.com
```

Poi, per monitorare il traffico di posta proveniente da PHP, devi modificare */etc/php5/apache2/php.ini*. Vai nella sezione **[mail function]** e imposta le due opzioni seguenti:

```
sendmail_path = /usr/local/bin/sendmail-wrapper
auto_prepend_file = /usr/local/bin/env.php
```

Ora crea i due file qui sopra:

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

Aggiungi anche */usr/local/bin/* alla lista open_basedir di PHP in **/etc/apache2/conf.d/phpmyadmin.conf**:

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
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/ADD_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/ADD_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/ADD_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/ADD_FTP_VIRTUAL_USER.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/ALIAS_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/DEL_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/DEL_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/DEL_FTP_VIRTUAL_USER.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/DOMAIN_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/MYSQL_CREATE.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/UPDATE_ALL_FTP_PASSWORD.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/UPDATE_FTP_PASSWORD.sh
chmod 770 *.sh
```

Scarica anche gli strumenti che verranno usati con cron:

```
cd /root/cron_scripts
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/cron_scripts/backup_mysql.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/LAMP/cron_scripts/mysql_optimize.sh
chmod 770 *.sh
```

 - Modifica */root/ADD_DOMAIN.sh* e cambia la variabile **ADMIN_EMAIL** con il tuo indirizzo email.
 - Modifica */root/MYSQL_CREATE.sh* e cambia la variabile **MYSQL_ROOT_PASSWORD** con la password di root di MySQL.
 - Modifica */root/cron_scripts/backup_mysql.sh* e cambia la variabile **DB_PASSWORD** con la password di root di MySQL e **MAIL_NOTIFICATION** con il tuo indirizzo email.
 - Modifica */root/cron_scripts/mysql_optimize.sh* e cambia la variabile **MYSQL_ROOT_PASSWORD** con la password di root di MySQL.

## Configura CRON
Modifica */etc/crontab* e aggiungi le righe seguenti in fondo:

```
# mysql optimize tables
3  4  *  *  7   root    /root/mysql_optimize.sh

# mysql backup
32 4  *  *  *   root    /root/backup_mysql.sh

```
