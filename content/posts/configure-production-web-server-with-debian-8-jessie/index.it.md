---
title: Configurare un web server di produzione con Debian 8 Jessie
seoTitle: Web server di produzione con Debian 8 Jessie
description: "Configura un web server di produzione su Debian 8 Jessie: Apache, PHP-FPM, MySQL, Postfix, phpMyAdmin, firewall Shorewall, Node.js e CouchDB."
date: '2015-11-08'
url: /it/configure-production-web-server-with-debian-8-jessie/
slug: configure-production-web-server-with-debian-8-jessie
topic: linux
topics:
- linux
tags:
- server
- postfix
- mysql
- php
- apache
- firewall
---
> **Versione più recente:** [Setup completo di un web server con Debian 12 (Bookworm)](/it/full-web-server-setup-with-debian-12-bookworm/)

Questa è la lista dei servizi che installeremo e configureremo:

- Apache
- PHP-FPM
- MySQL
- Postfix
- phpMyAdmin
- Shorewall
- Node.js
- CouchDB

Prima di tutto configura l'accesso al server con chiave SSH. Assicurati di avere una coppia di chiavi RSA nella cartella *~/.ssh/* del tuo PC. Supponendo che xxx.xxx.xxx.xxx sia l'indirizzo IP pubblico del tuo server, esegui il comando seguente per copiare la chiave pubblica:

```
ssh-copy-id root@xxx.xxx.xxx.xxx
```

Imposta la configurazione della shell di root e aggiorna il sistema:

```
cp /etc/skel/.bashrc /root/.bashrc
apt-get update
apt-get upgrade
apt-get dist-upgrade
```

Configura un nome di dominio completo (FQDN) in */etc/hosts*:

```
127.0.0.1       localhost.localdomain localhost
xxx.xxx.xxx.xxx srv1.mycompany.com srv1
```
dove xxx.xxx.xxx.xxx è l'indirizzo IP pubblico assegnato dal tuo provider.

Installa il server e il client MySQL:

```
apt-get install mysql-server mysql-client

New password for the MySQL "root" user: xxx
Repeat password for the MySQL "root" user: xxx

[...]

[Warning] Using unique option prefix key_buffer instead of key_buffer_size is deprecated and will be removed in a future release. Please use the full name instead.
```

Correggi l'avviso di configurazione di MySQL qui sopra:

```
sed -i "{s/^key_buffer/key_buffer_size/g}" /etc/mysql/my.cnf
```

Abilita lo slow query log di MySQL:

```
sed -i "{s/^#slow_query_log_file /slow_query_log_file /g}" /etc/mysql/my.cnf
sed -i "{s/^#slow_query_log /slow_query_log /g}" /etc/mysql/my.cnf
sed -i "{s/^#long_query_time /long_query_time /g}" /etc/mysql/my.cnf
sed -i "{s/^#log_queries_not_using_indexes/log_queries_not_using_indexes/g}" /etc/mysql/my.cnf
```

Riavvia il server MySQL:

```
systemctl restart mysql
```

Installa Apache (**mpm-worker** serve per usare **PHP-FPM**):

```
apt-get install apache2-mpm-worker
```

Installa PHP-FPM e le relative estensioni PHP:

```
apt-get install libapache2-mod-fastcgi php5-fpm php5 php-pear php5-readline php5-gd php5-mysql php5-mcrypt mcrypt php5-imagick imagemagick php5-curl
```

Configura Apache in modo adeguato:

```
sed -i "{s#^Timeout 300#Timeout 45#g}" /etc/apache2/apache2.conf
sed -i "{s#^KeepAliveTimeout 5#KeepAliveTimeout 15#g}" /etc/apache2/apache2.conf
sed -i "{s#^ServerTokens OS#ServerTokens Minimal#g}" /etc/apache2/conf-enabled/security.conf
sed -i "{s#^ServerSignature On#ServerSignature Off#g}" /etc/apache2/conf-enabled/security.conf
```

Abilita i moduli Apache necessari e riavvia il server Apache:

```
a2enmod actions fastcgi alias proxy prxy_http ssl
service apache2 restart
```

Configura l'umask corretta per PHP-FPM e riavvia il demone:

```
sed -i "{s#^\[Service\]#[Service]\nUMask=0022#g}" /etc/systemd/system/multi-user.target.wants/php5-fpm.service

systemctl daemon-reload
systemctl restart php5-fpm.service
```

Installa e configura phpMyAdmin:

```
apt-get install phpmyadmin

Web server to reconfigure automatically: [apache2]
Configure database for phpmyadmin with dbconfig-common? [Yes]
Password of the database's administrative user: [xxx]
MySQL application password for phpmyadmin: [xxx]
Password confirmation: [xxx]
```

Rendi MySQL più sicuro:

```
mysql_secure_installation

Enter current password for root (enter for none): [xxx]
Change the root password? [Y/n] [n]
Remove anonymous users? [Y/n] [Y]
Disallow root login remotely? [Y/n] [Y]
Remove test database and access to it? [Y/n] [Y]
Reload privilege tables now? [Y/n] [Y]
```

Crea un gruppo per SFTP e configura SFTP in modo sicuro con una directory chroot:

```
addgroup sftponly

cat <<EOF >> /etc/ssh/sshd_config
Match Group sftponly
   ChrootDirectory %h
   ForceCommand internal-sftp -u 0022
   AllowTcpForwarding no
   AllowAgentForwarding no
   PermitTunnel no
   X11Forwarding no
EOF

service ssh restart
```

Installa e configura il firewall:

```
apt-get install shorewall

cd /usr/share/doc/shorewall/examples/one-interface
cp interfaces /etc/shorewall/interfaces
cp policy /etc/shorewall/policy
cp rules /etc/shorewall/rules
cp zones /etc/shorewall/zones

echo "HTTP/ACCEPT net \$FW" >> /etc/shorewall/rules
echo "HTTPS/ACCEPT net \$FW" >> /etc/shorewall/rules
echo "SSH/ACCEPT  net \$FW" >> /etc/shorewall/rules

sed -i "{s#^startup=0#startup=1#g}" /etc/default/shorewall

systemctl restart shorewall
```

Installa e configura Postfix:

```
apt-get install postfix heirloom-mailx

General type of mail configuration: [Internet Site]
System mail name: [your FQDN as reported by hostname -f]
```

Installa le dipendenze di CouchDB:

```
apt-get install libmozjs185-1.0 libmozjs185-dev build-essential curl erlang-nox erlang-dev libnspr4 libnspr4-0d libnspr4-dev libcurl4-openssl-dev curl libicu-dev
```

Ora crea l'account di CouchDB:

```
useradd -d /var/lib/couchdb couchdb
mkdir -p /usr/local/{lib,etc}/couchdb /usr/local/var/{lib,log,run}/couchdb /var/lib/couchdb
chown -R couchdb:couchdb /usr/local/{lib,etc}/couchdb /usr/local/var/{lib,log,run}/couchdb
chmod -R g+rw /usr/local/{lib,etc}/couchdb /usr/local/var/{lib,log,run}/couchdb
```

Scarica e installa CouchDB:

```
cd /root
wget http://apache.panu.it/couchdb/source/1.6.1/apache-couchdb-1.6.1.tar.gz
tar xzf apache-couchdb-1.6.1.tar.gz
cd apache-couchdb-1.6.1
./configure --prefix=/usr/local --with-js-lib=/usr/lib --with-js-include=/usr/include/js --enable-init
make && make install
```

Configura lo script di avvio di CouchDB ed eseguilo:

```
chown couchdb:couchdb /usr/local/etc/couchdb/local.ini
ln -s /usr/local/etc/init.d/couchdb /etc/init.d/couchdb
/etc/init.d/couchdb start
update-rc.d couchdb defaults
```

Configura un proxy Apache per inoltrare tutte le richieste per un dominio specifico a localhost:5984 (CouchDB) tramite SSL. Per farlo, crea un nuovo virtual host per l'URL del tuo DB creando il file */etc/apache2/site-available/db.mysite.com.conf* con il seguente contenuto:


```
<VirtualHost *:443>
    ServerAdmin info@matteomattei.com
    ServerName db.mysite.com

    ErrorLog /var/www/vhosts/db.mysite.com/logs/error.log
    CustomLog /var/www/vhosts/db.mysite.com/logs/access.log combined

    SSLEngine On
    SSLCertificateFile      /etc/ssl/certs/ssl-cert-snakeoil.pem
    SSLCertificateKeyFile /etc/ssl/private/ssl-cert-snakeoil.key

    <FilesMatch "\.(cgi|shtml|phtml|php)$">
        SSLOptions +StdEnvVars
    </FilesMatch>
    <Directory /usr/lib/cgi-bin>
        SSLOptions +StdEnvVars
    </Directory>
    BrowserMatch "MSIE [2-6]" \
        nokeepalive ssl-unclean-shutdown \
        downgrade-1.0 force-response-1.0
    BrowserMatch "MSIE [17-9]" ssl-unclean-shutdown

    AllowEncodedSlashes On
    ProxyRequests Off
    ProxyPreserveHost On
    KeepAlive On
    <Proxy *>
        Order deny,allow
        Allow from all
    </Proxy>
    ProxyPass / http://localhost:5984/ nocanon
    ProxyPassReverse / http://localhost:5984/
</VirtualHost>
```

Crea la cartella */var/www/vhosts/db.mysite.com/logs* per salvare i log e riavvia il server Apache:


```
mkdir -p /var/www/vhosts/db.mysite.com/logs
service apache2 restart
```

Ora l'interfaccia Futon di CouchDB dovrebbe essere raggiungibile all'indirizzo [https://db.mysite.com/_utils](https://db.mysite.com/_utils). Ricordati però di configurare l'autenticazione in */usr/local/etc/couchdb/local.ini* per limitare l'accesso al DB ai soli utenti autenticati.

Ora installa l'ultima versione di Node.js:

```
apt-get install -y curl
curl -sL https://deb.nodesource.com/setup_5.x | bash -
apt-get install -y nodejs
```

Installa globalmente il process manager pm2 per Node:

```
npm install pm2 -g
```
