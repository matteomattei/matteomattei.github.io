---
title: Setup completo di un web server con Debian 9 (Stretch)
description: "Configura un web server Debian 9 Stretch: Apache, Varnish, PHP, MariaDB, phpMyAdmin, Postfix, firewall Shorewall, vsftpd e SSL Let's Encrypt."
date: '2017-12-31'
url: /it/full-web-server-setup-with-debian-9-stretch/
slug: full-web-server-setup-with-debian-9-stretch
topic: linux
topics:
- linux
tags:
- linux
- server
- mariadb
- varnish
- debian
- php
- iptables
- postfix
- ssl
- letsencrypt
---
> **Versione più recente:** [Setup completo di un web server con Debian 12 (Bookworm)](/it/full-web-server-setup-with-debian-12-bookworm/)

## Configura bash e aggiorna il sistema

```
cp /etc/skel/.bashrc /root/.bashrc
apt-get update
apt-get dist-upgrade
```

## Configura correttamente l'hostname
Assicurati di avere le due righe seguenti (con lo stesso formato) all'inizio del file */etc/hosts*

```
127.0.0.1       localhost.localdomain localhost
xxx.xxx.xxx.xxx web1.myserver.com web1
```

Nota: *xxx.xxx.xxx.xxx* è l'indirizzo IP pubblico assegnato al tuo server.

## Installa tutti i pacchetti necessari
```
apt-get install vim git acl screen rsync net-tools php mysql-server mysql-client apache2 iptables phpmyadmin varnish shorewall vsftpd php-cli php-curl php-dev php-gd php-imagick php-imap php-memcache php-pspell php-recode php-tidy php-xmlrpc php-pear postfix apg ca-certificates bsd-mailx
```

### MariaDB/PhpMyAdmin:

 - web server to reconfigure automatically: **apache2**
 - configure database for phpmyadmin with dbconfig-common? **Yes**
 - MySQL application password for phpmyadmin: [blank]

### Postfix:

 - Seleziona **Internet Site**
 - System mail name: (inserisci qui l'FQDN, per esempio web1.myserver.com)


## Configura FTP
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
cat << "EOF" > /etc/vsftpd.conf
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
EOF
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

Modifica le seguenti righe in */etc/apache2/apache2.conf*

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

Modifica */etc/apache2/ports.conf* e cambia la porta **80** in **8080**, dato che useremo Varnish:

```
Listen 8080
```

Cambia la porta (da **80** a **8080**) anche nel virtual host predefinito */etc/apache2/sites-enabled/000-default.conf*

Abilita alcuni moduli Apache utili:
```
a2enmod ssl
a2enmod rewrite
a2enmod headers
a2enmod deflate
a2enmod proxy
a2enmod proxy_http
```

Ora riavvia Apache:

```
/etc/init.d/apache2 restart
```

## Configura Varnish
Ferma il demone Varnish:

```
/etc/init.d/varnish stop
```

Fai un backup del tuo */etc/varnish/default.vcl* e creane uno nuovo con questo contenuto:

```
vcl 4.0;
import std;

# Default backend definition. Set this to point to your content server.
backend default {
    .host = "127.0.0.1";
    .port = "8080";
    .connect_timeout = 600s;
    .first_byte_timeout = 600s;
    .between_bytes_timeout = 600s;
}

sub vcl_recv {
    # Happens before we check if we have this in cache already.
    #
    # Typically you clean up the request here, removing cookies you don't need,
    # rewriting the request, etc.

    if (req.url ~ "^/phpmyadmin") {
        return (pass);
    }

    if ((client.ip != "127.0.0.1" && std.port(server.ip) == 80) &&
        (
          (req.http.host ~ "localhost")
          # ENSURE HTTPS - DO NOT REMOVE THIS LINE
        )
    ){
        set req.http.x-redir = "https://" + req.http.host + req.url;
        return (synth(750, ""));
    }
}

sub vcl_synth {
  # Listen to 750 status from vcl_recv.
  if (resp.status == 750) {
    # Redirect to HTTPS with 301 status.
    set resp.status = 301;
    set resp.http.Location = req.http.x-redir;
    return(deliver);
  }
}

sub vcl_backend_response {
    # Happens after we have read the response headers from the backend.
    #
    # Here you clean the response headers, removing silly Set-Cookie headers
    # and other mistakes your backend does.
}

sub vcl_deliver {
    # Happens when we have all the pieces we need, and are about to send the
    # response to the client.
    #
    # You can do accounting or modifying the final object here.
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

Ora dobbiamo fare alcune modifiche anche agli script di systemd (questo passaggio è obbligatorio per Debian Stretch!), dato che systemd non considera le impostazioni in /etc/default/varnish.

Modifica */lib/systemd/system/varnish.service* e cambia la porta 6081 con la porta 80:

```
[Unit]
Description=Varnish HTTP accelerator
Documentation=https://www.varnish-cache.org/docs/4.1/ man:varnishd

[Service]
Type=simple
LimitNOFILE=131072
LimitMEMLOCK=82000
ExecStart=/usr/sbin/varnishd -j unix,user=vcache -F -a :80 -T localhost:6082 -f /etc/varnish/default.vcl -S /etc/varnish/secret -s malloc,256m
ProtectSystem=full
ProtectHome=true
PrivateTmp=true
PrivateDevices=true

[Install]
WantedBy=multi-user.target
```

Riavvia Varnish:

```
systemctl daemon-reload
systemctl restart varnish.service
```

## Configura MariaDB

Metti in sicurezza l'installazione di MariaDB:

```
mysql_secure_installation
```

- Enter current password for root (enter for none): **[ENTER]**
- Set root password? [Y/n] **Y**
- Scrivi la tua *MARIADB_ROOT_PASSWORD*
- Remove anonymous users? [Y/n] **Y**
- Disallow root login remotely? [Y/n] **Y**
- Remove test database and access to it? [Y/n] **Y**
- Reload privilege tables now? [Y/n] **Y**

Istruisci MariaDB a usare la password nativa:
```
mysql -u root mysql -e "update user set plugin='mysql_native_password' where user='root'; flush privileges;"
```

Imposta la password di root di MariaDB in un file di configurazione (la stessa password configurata prima!)
```
cat << EOF > /root/.my.cnf
[client]
user = root
password = MARIADB_ROOT_PASSWORD
EOF
```
Abilita il logging delle slow query di MySQL (spesso utile per il debug dei caricamenti lenti delle pagine):

```
sed -i "{s/^#slow_query_log_file /slow_query_log_file /g}" /etc/mysql/mariadb.conf.d/50-server.cnf
sed -i "{s/^#long_query_time /long_query_time /g}" /etc/mysql/mariadb.conf.d/50-server.cnf
sed -i "{s/^#log_slow_rate_limit /log_slow_rate_limit /g}" /etc/mysql/mariadb.conf.d/50-server.cnf
sed -i "{s/^#log_slow_verbosity /log_slow_verbosity /g}" /etc/mysql/mariadb.conf.d/50-server.cnf
sed -i "{s/^#log-queries-not-using-indexes/log-queries-not-using-indexes/g}" /etc/mysql/mariadb.conf.d/50-server.cnf
```

MySQL è ora configurato, quindi riavvialo:

```
/etc/init.d/mysql restart
```

## Fix per PhpMyAdmin che reindirizza alla porta 8080
Se provi ad accedere a *http://yoursitename/phpmyadmin* vieni reindirizzato a *http://yoursitename:8080/phpmyadmin*, che non funzionerà a meno che tu non apra la regola del firewall per la porta 8080 come descritto più avanti. Questo succede perché il web server in realtà gira sulla porta 8080. Per aggirare il problema e far funzionare PhpMyAdmin sulla porta 80 devi forzare il redirect:
```
cat << "EOF" > /etc/phpmyadmin/conf.d/fix-redirection.php
<?php
$cfg['PmaAbsoluteUri'] = $_SERVER['REQUEST_SCHEME'].'://'.$_SERVER['SERVER_NAME'].'/phpmyadmin';
EOF
```

## Configura le regole del firewall Shorewall
Copia la configurazione predefinita per una sola interfaccia:

```
cd /usr/share/doc/shorewall/examples/one-interface
cp interfaces /etc/shorewall/
cp policy /etc/shorewall/
cp rules /etc/shorewall/
cp zones /etc/shorewall/

cd /usr/share/doc/shorewall6/examples/one-interface
cp interfaces /etc/shorewall6/
cp policy /etc/shorewall6/
cp rules /etc/shorewall6/
cp zones /etc/shorewall6/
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
HTTPS/ACCEPT     net             $FW
SSH/ACCEPT      net             $FW
FTP/ACCEPT      net             $FW

# real apache since varnish listens on port 80
#ACCEPT         net             $FW             tcp             8080
```

Nota: se vuoi permettere il traffico ICMP (Ping) da host remoti specifici devi aggiungere una regola simile alla seguente, dove xxx.xxx.xxx.xxx è l'indirizzo IP remoto, prima della regola **Ping(DROP)**:

```
Ping(ACCEPT)    net:xxx.xxx.xxx.xxx       $FW
```

Ora modifica */etc/default/shorewall* e cambia **startup=0** in **startup=1**
Sei pronto per avviare il firewall:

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

Poi, per monitorare il traffico di posta che arriva da PHP, devi modificare */etc/php/7.0/apache2/php.ini*. Vai alla sezione **[mail function]** e imposta le seguenti due opzioni:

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

Aggiungi anche */usr/local/bin/* all'elenco open_basedir di PHP in */etc/apache2/conf-enabled/phpmyadmin.conf*

```
php_admin_value open_basedir /usr/share/phpmyadmin/:/etc/phpmyadmin/:/var/lib/phpmyadmin/:/usr/local/bin/
```

Riavvia Postfix:

```
/etc/init.d/postfix start
```

## Let's Encrypt
Per ottenere certificati SSL gratuiti con Let's Encrypt installa il potente (e semplice) strumento dehydrated:
```
cd /root
git clone https://github.com/lukas2511/dehydrated.git
cd dehydrated
touch domains.txt
cp docs/examples/config .
```

Prepara la configurazione di Apache2 per Let's Encrypt:
```
cat << EOF > /etc/apache2/conf-available/dehydrated.conf
Alias /.well-known/acme-challenge /var/www/dehydrated
<Directory /var/www/dehydrated>
        Options None
        AllowOverride None

        # Apache 2.x
        <IfModule !mod_authz_core.c>
                Order allow,deny
                Allow from all
        </IfModule>

        # Apache 2.4
        <IfModule mod_authz_core.c>
                Require all granted
        </IfModule>
</Directory>
EOF
```

Abilita la nuova configurazione e ricarica Apache:

```
a2enconf dehydrated
systemctl reload apache2
```

## Rotazione dei log
Per registrare correttamente i log devi sistemare la configurazione di logrotate per Apache:

```
cat << EOF >> /etc/logrotate.d/apache2
/var/www/vhosts/*/logs/access*.log
{
    rotate 30
    missingok
    size 10M
    compress
    delaycompress
    sharedscripts
    postrotate
        /etc/init.d/apache2 reload > /dev/null
    endscript
}

/var/www/vhosts/*/logs/error*.log
{
    rotate 3
    missingok
    compress
    delaycompress
    size 2M
    sharedscripts
    postrotate
        /etc/init.d/apache2 reload > /dev/null
    endscript
}
EOF
```

## Prepara l'ambiente
Crea tutte le directory e i file necessari

```
mkdir /root/cron_scripts
mkdir -p /var/www/vhosts
mkdir -p /etc/vsftpd/users
touch /etc/vsftpd/passwd
```

Ora scarica tutti gli strumenti per gestire il server in locale:

```
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/ADD_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/ADD_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/ADD_FTP_VIRTUAL_USER.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/ADD_SSL.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/ALIAS_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/CLEAN_VARNISH_CACHE.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/DEL_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/DEL_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/DEL_FTP_VIRTUAL_USER.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/DOMAIN_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/MYSQL_CREATE.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/UPDATE_ALL_FTP_PASSWORD.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/UPDATE_FTP_PASSWORD.sh
chmod 770 *.sh
```

Scarica anche gli strumenti che verranno usati con cron:

```
cd /root/cron_scripts
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/cron_scripts/backup_mysql.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian9/LAMP/cron_scripts/mysql_optimize.sh
chmod 770 *.sh
```

 - Modifica */root/ADD_DOMAIN.sh* e cambia la variabile **ADMIN_EMAIL** con il tuo indirizzo email.


## Configura CRON
Modifica */etc/crontab* e aggiungi le seguenti righe in fondo:

```
# mysql optimize tables
3  4  *  *  7   root    /root/cron_scripts/mysql_optimize.sh

# mysql backup
32 4  *  *  *   root    /root/cron_scripts/backup_mysql.sh

# letsencrypt
50 2 * * *      root    /root/dehydrated/dehydrated -c > /dev/null
```
