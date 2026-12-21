---
title: Setup completo di un web server con Debian 12 (Bookworm)
seoTitle: Setup completo di un web server con Debian 12 Bookworm
description: "Configura passo passo un web server Debian 12 Bookworm: Nginx, PHP-FPM, MariaDB, phpMyAdmin, Postfix, firewall Shorewall, SFTP e SSL Let's Encrypt."
date: '2024-07-23'
url: /it/full-web-server-setup-with-debian-12-bookworm/
slug: full-web-server-setup-with-debian-12-bookworm
topic: linux
topics:
- linux
tags:
- linux
- server
- mariadb
- debian
- nginx
- php
- iptables
- postfix
- ssl
- letsencrypt
- sftp
lastmod: 2026-12-21
---

> **Nota:** è disponibile la versione aggiornata di questa guida per [Debian 13 (Trixie)](/it/full-web-server-setup-with-debian-13-trixie/).

## Configura bash e aggiorna il sistema

```
apt update
apt dist-upgrade
```

## Configura correttamente l'hostname

Assicurati di avere le due righe seguenti (con lo stesso formato) all'inizio del file _/etc/hosts_

```
127.0.0.1       localhost.localdomain localhost
xxx.xxx.xxx.xxx web1.myserver.com web1
```

Nota: _xxx.xxx.xxx.xxx_ è l'indirizzo IP pubblico assegnato al tuo server.

Aggiungi il tuo hostname completo (per esempio `web1.myserver.com`) a `/etc/hostname` e applicalo:

```
hostname -F /etc/hostname
```

Poi, per verificare che l'FQDN sia valido e applicato correttamente, digita questo:

```
hostname -f
// the answer should be web1.myserver.com
```

## Installa tutti i pacchetti necessari

```
apt install wget vim git acl screen rsync net-tools pwgen mariadb-server mariadb-client nginx iptables shorewall php php-cli php-curl php-dev php-gd php-imagick php-imap php-memcache php-pspell php-tidy php-xmlrpc php-pear php-fpm php-mbstring php-mysql certbot phpmyadmin python3-pip python3-tld postfix ntp ca-certificates bsd-mailx tree
```

### Postfix:

- Seleziona **Internet Site**
- System mail name: (inserisci qui l'FQDN, per esempio web1.myserver.com)

### Web server to reconfigure automatically:

- Non selezionare nulla e continua

### Configure database for phpmyadmin with dbconfig-common?

- Seleziona **Yes**

### MySQL application password for phpmyadmin:

- Lascia vuoto e premi **Ok**

## Configura Nginx

Ferma il web server Nginx:

```
/etc/init.d/nginx stop
```

Fai un backup della configurazione di Nginx:

```
cp /etc/nginx/nginx.conf /etc/nginx/nginx.conf.backup
```

Aggiungi le seguenti righe in _/etc/nginx/nginx.conf_ dopo _tcp_nopush on;_:

```
tcp_nodelay on;
keepalive_timeout 65;
```

E le seguenti righe dopo _gzip on;_:

```
gzip_disable "msie6";

gzip_vary on;
gzip_proxied any;
gzip_comp_level 6;
gzip_buffers 16 8k;
gzip_http_version 1.1;
gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

# max body size
client_max_body_size 10M;
```

Copia alcuni file di configurazione di nginx:

```
mkdir -p /etc/nginx/certs
ln -s /etc/ssl/certs/ssl-cert-snakeoil.pem /etc/nginx/certs/server.crt
ln -s /etc/ssl/private/ssl-cert-snakeoil.key /etc/nginx/certs/server.key

mkdir -p /etc/nginx/global
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/codeigniter_production.conf > /etc/nginx/global/codeigniter_production.conf
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/codeigniter_testing.conf > /etc/nginx/global/codeigniter_testing.conf
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/common.conf > /etc/nginx/global/common.conf
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/dokuwiki.conf > /etc/nginx/global/dokuwiki.conf
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/phpmyadmin.conf > /etc/nginx/global/phpmyadmin.conf
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/plainphp.conf > /etc/nginx/global/plainphp.conf
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/ssl.conf > /etc/nginx/global/ssl.conf
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/nginx/global/wordpress.conf > /etc/nginx/global/wordpress.conf
```

Riavvia Nginx:

```
/etc/init.d/nginx restart
```

## Configura Let's Encrypt

```
certbot register --agree-tos -m <your@email>
```

## Configura MariaDB

Metti in sicurezza l'installazione di MariaDB:

```
mysql_secure_installation
```

- Enter current password for root (enter for none): **[ENTER]**
- Switch to unix_socket authentication [Y/n] **Y**
- Change the root password? [Y/n] **Y**
- New password: _MARIADB_ROOT_PASSWORD_
- Re-enter new password: _MARIADB_ROOT_PASSWORD_
- Remove anonymous users? [Y/n] **Y**
- Disallow root login remotely? [Y/n] **Y**
- Remove test database and access to it? [Y/n] **Y**
- Reload privilege tables now? [Y/n] **Y**

Imposta la password di root di MariaDB in un file di configurazione (la stessa password configurata prima!)

```
cat << EOF > /root/.my.cnf
[client]
user = root
password = MARIADB_ROOT_PASSWORD
EOF
```

_Facoltativo:_ abilita il logging delle slow query di MySQL (spesso utile per il debug dei caricamenti lenti delle pagine):

```
sed -i "{s/^#slow_query_log_file /slow_query_log_file /g}" /etc/mysql/mariadb.conf.d/50-server.cnf
sed -i "{s/^#long_query_time /long_query_time /g}" /etc/mysql/mariadb.conf.d/50-server.cnf
sed -i "{s/^#log_slow_verbosity /log_slow_verbosity /g}" /etc/mysql/mariadb.conf.d/50-server.cnf
sed -i "{s/^#log-queries-not-using-indexes/log-queries-not-using-indexes/g}" /etc/mysql/mariadb.conf.d/50-server.cnf
```

MySQL è ora configurato, quindi riavvialo:

```
/etc/init.d/mariadb restart
```

## Configura le regole del firewall Shorewall

Copia la configurazione predefinita per una sola interfaccia:

```
cd /usr/share/doc/shorewall/examples/one-interface
cp interfaces /etc/shorewall/
cp policy /etc/shorewall/
cp rules /etc/shorewall/
cp zones /etc/shorewall/
```

Ora apri il file _/etc/shorewall/policy_ e cambia la riga:

```
net             all             DROP            info
```

rimuovendo la direttiva _info_, dato che riempie i log di sistema:

```
net             all             DROP
```

Ora apri _/etc/shorewall/rules_ e aggiungi le seguenti regole in fondo al file:

```
HTTP/ACCEPT     net             $FW
HTTPS/ACCEPT    net             $FW
SSH/ACCEPT      net             $FW
```

Nota: se vuoi permettere il traffico ICMP (Ping) da host remoti specifici devi aggiungere una regola simile alla seguente, dove xxx.xxx.xxx.xxx è l'indirizzo IP remoto, prima della regola **Ping(DROP)**:

```
Ping(ACCEPT)    net:xxx.xxx.xxx.xxx       $FW
```

Ora modifica _/etc/default/shorewall_ e cambia **startup=0** in **startup=1**
Sei pronto per avviare il firewall:

```
/etc/init.d/shorewall start
```

## Configura Postfix

Ferma il server Postfix:

```
/etc/init.d/postfix stop
```

Modifica _/etc/mailname_ e imposta il nome di dominio del tuo server, per esempio:

```
server1.mycompany.com
```

Riavvia Postfix:

```
/etc/init.d/postfix start
```

## Seleziona il fuso orario corretto

```
dpkg-reconfigure tzdata
# Select your timezone (for example Europe/Rome)
```

## Rotazione dei log

Per registrare correttamente i log devi sistemare la configurazione di logrotate per Nginx:

```
cat << EOF >> /etc/logrotate.d/nginx
/home/*/*/logs/*.log {
        daily
        missingok
        rotate 14
        compress
        delaycompress
        notifempty
        create 0640 www-data adm
        sharedscripts
        prerotate
                if [ -d /etc/logrotate.d/httpd-prerotate ]; then \
                        run-parts /etc/logrotate.d/httpd-prerotate; \
                fi \
        endscript
        postrotate
                invoke-rc.d nginx rotate >/dev/null 2>&1
        endscript
}
EOF
```

## Installa il gestore dei virtualhost

```
wget -q -O - https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/lemp_manager.py > /usr/local/sbin/lemp_manager.py
chmod 770 /usr/local/sbin/lemp_manager.py
```

Scarica anche gli strumenti che verranno usati con cron:

```
mkdir /root/cron_scripts
cd /root/cron_scripts
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/cron_scripts/backup_mysql.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian12/cron_scripts/mysql_optimize.sh
chmod 770 *.sh
```

## Configura CRON

Modifica _/etc/crontab_ e aggiungi le seguenti righe in fondo:

```
# mysql optimize tables
3  4  *  *  7   root    /root/cron_scripts/mysql_optimize.sh

# mysql backup
32 4  *  *  *   root    /root/cron_scripts/backup_mysql.sh
```

## Come usare il gestore dei virtualhost

Puoi usare il gestore dei virtualhost per aggiungere o rimuovere virtualhost:

```
# lemp_manager

Usage:
/usr/local/sbin/lemp_manager -a|--action=<action> [-d|--domain=<domain>] [-A|--alias=<alias>] [options]

Parameters:
	-a|--action=ACTION
		it is mandatory
	-d|--domain=domain.tld
		can be used only with [add_domain, remove_domain, add_alias, get_certs, get_info]
	-A|--alias=alias.domain.tld
		can be used only with [add_alias, remove_alias, get_info]

Actions:
	add_domain	Add a new domain
	add_alias	Add a new domain alias to an existent domain
	remove_domain	Remove an existent domain
	remove_alias	Remove an existent domain alias
	get_certs	Obtain SSL certificate and deploy it
	get_info	Get information of a domain or a domain alias (username)

Options:
	-f|--fakessl	Use self signed certificate (only usable with [add_domain, add_alias])
```

## Versioni precedenti di questa guida

- [Setup completo di un web server con Debian 11 (Bullseye)](/it/full-web-server-setup-with-debian-11-bullseye/)
- [Setup completo di un web server con Debian 10 (Buster)](/it/full-web-server-setup-with-debian-10-buster/)
- [Setup completo di un web server con Debian 9 (Stretch)](/it/full-web-server-setup-with-debian-9-stretch/)
- [Setup completo di un web server con Debian 8 (Jessie)](/it/full-web-server-setup-with-debian-8-jessie/)
- [Setup completo di un web server con Debian 7 (Wheezy)](/it/full-web-server-setup-with-debian-7-wheezy/)
- [Configurare un web server di produzione con Debian 8 Jessie](/it/configure-production-web-server-with-debian-8-jessie/)
