---
title: Setup completo di un web server con Debian 10 (Buster)
description: "Configura passo passo un web server Debian 10 Buster: Apache, PHP-FPM, MariaDB, phpMyAdmin, Postfix, firewall Shorewall, SFTP e SSL Let's Encrypt."
date: '2019-07-28'
url: /it/full-web-server-setup-with-debian-10-buster/
slug: full-web-server-setup-with-debian-10-buster
topic: linux
topics:
- linux
tags:
- linux
- server
- mariadb
- debian
- php
- iptables
- postfix
- ssl
- letsencrypt
- sftp
---
> **Versione più recente:** [Setup completo di un web server con Debian 12 (Bookworm)](/it/full-web-server-setup-with-debian-12-bookworm/)

## Configura bash e aggiorna il sistema

```
cp /etc/skel/.bashrc /root/.bashrc
apt-get update
apt-get dist-upgrade
```

## Configura correttamente l'hostname

Assicurati di avere le due righe seguenti (con lo stesso formato) all'inizio del file _/etc/hosts_

```
127.0.0.1       localhost.localdomain localhost
xxx.xxx.xxx.xxx web1.myserver.com web1
```

Nota: _xxx.xxx.xxx.xxx_ è l'indirizzo IP pubblico assegnato al tuo server.

## Installa tutti i pacchetti necessari

```
apt install wget vim git acl screen rsync net-tools pwgen php mariadb-server mariadb-client apache2 iptables shorewall php php-cli php-curl php-dev php-gd php-imagick php-imap php-memcache php-pspell php-recode php-tidy php-xmlrpc php-pear php-fpm php-mbstring php-mysql postfix ca-certificates bsd-mailx
```

### Postfix:

- Seleziona **Internet Site**
- System mail name: (inserisci qui l'FQDN, per esempio web1.myserver.com)

## Configura una jail SFTP con chroot

Crea il gruppo `sftponly`:

```
addgroup --system sftponly
```

Modifica `/etc/ssh/sshd_config` e assicurati di avere le seguenti righe:

```
PasswordAuthentication yes
ChallengeResponseAuthentication no
```

Poi sostituisci la riga _Subsystem_ con la seguente:

```
Subsystem sftp internal-sftp
```

E crea la sezione che permette l'accesso SFTP con chroot agli utenti appartenenti al gruppo `sftponly`.

```
Match Group sftponly
    ChrootDirectory %h
    X11Forwarding no
    AllowTcpForwarding no
    ForceCommand internal-sftp
```

Ora riavvia il server ssh:

```
/etc/init.d/sshd restart
```

Per avere una jail sftp funzionante ci sono 4 regole da rispettare:

1. la home directory di ogni utente deve appartenere a **root:root**
2. la home directory di ogni utente deve avere permessi **0755**
3. ogni utente deve appartenere al gruppo **sftponly**
4. ogni sottocartella nella home directory dell'utente deve appartenere a **\${USER}:sftponly**

## Configura Apache

Ferma il web server Apache:

```
/etc/init.d/apache2 stop
```

Fai un backup della configurazione di Apache:

```
cp /etc/apache2/apache2.conf /etc/apache2/apache2.conf.backup
```

Modifica le seguenti righe in _/etc/apache2/apache2.conf_

- Da **Timeout 300** a **Timeout 45**
- Da **KeepAliveTimeout 5** a **KeepAliveTimeout 15**

Crea una configurazione per phpmyadmin:

```
cat << EOF > /etc/apache2/conf-available/phpmyadmin.conf
Alias /phpmyadmin /usr/share/phpmyadmin

<Directory /usr/share/phpmyadmin>
    Options SymLinksIfOwnerMatch
    DirectoryIndex index.php

    <IfModule mod_php5.c>
        <IfModule mod_mime.c>
            AddType application/x-httpd-php .php
        </IfModule>
        <FilesMatch ".+\.php$">
            SetHandler application/x-httpd-php
        </FilesMatch>

        php_value include_path .
        php_admin_value upload_tmp_dir /var/lib/phpmyadmin/tmp
        php_admin_value open_basedir /usr/share/phpmyadmin/:/etc/phpmyadmin/:/var/lib/phpmyadmin/:/usr/share/php/php-gettext/:/usr/share/php/php-php-gettext/:/usr/share/javascript/:/usr/share/php/tcpdf/:/usr/share/doc/phpmyadmin/:/usr/share/php/phpseclib/
        php_admin_value mbstring.func_overload 0
    </IfModule>
    <IfModule mod_php.c>
        <IfModule mod_mime.c>
            AddType application/x-httpd-php .php
        </IfModule>
        <FilesMatch ".+\.php$">
            SetHandler application/x-httpd-php
        </FilesMatch>

        php_value include_path .
        php_admin_value upload_tmp_dir /var/lib/phpmyadmin/tmp
        php_admin_value open_basedir /usr/share/phpmyadmin/:/etc/phpmyadmin/:/var/lib/phpmyadmin/:/usr/share/php/php-gettext/:/usr/share/php/php-php-gettext/:/usr/share/javascript/:/usr/share/php/tcpdf/:/usr/share/doc/phpmyadmin/:/usr/share/php/phpseclib/
        php_admin_value mbstring.func_overload 0
    </IfModule>

</Directory>

# Authorize for setup
<Directory /usr/share/phpmyadmin/setup>
    <IfModule mod_authz_core.c>
        <IfModule mod_authn_file.c>
            AuthType Basic
            AuthName "phpMyAdmin Setup"
            AuthUserFile /etc/phpmyadmin/htpasswd.setup
        </IfModule>
        Require valid-user
    </IfModule>
</Directory>

# Disallow web access to directories that don't need it
<Directory /usr/share/phpmyadmin/templates>
    Require all denied
</Directory>
<Directory /usr/share/phpmyadmin/libraries>
    Require all denied
</Directory>
<Directory /usr/share/phpmyadmin/setup/lib>
    Require all denied
</Directory>
EOF
```

Configura i moduli e le configurazioni di Apache corretti:

```
a2dismod mpm_worker
a2dismod mpm_prefork

a2enmod mpm_event
a2enmod ssl
a2enmod rewrite
a2enmod headers
a2enmod deflate
a2enmod proxy
a2enmod proxy_http
a2enmod proxy_fcgi
a2enmod http2
a2enmod setenvif

a2enconf security
a2enconf php7.3-fpm
a2enconf phpmyadmin
```

Ora riavvia Apache:

```
/etc/init.d/apache2 restart
```

## Configura MariaDB

Metti in sicurezza l'installazione di MariaDB:

```
mysql_secure_installation
```

- Enter current password for root (enter for none): **[ENTER]**
- Set root password? [Y/n] **Y**
- Scrivi la tua _MARIADB_ROOT_PASSWORD_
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

## Installa phpMyAdmin

La versione di phpmyadmin fornita con la distribuzione non è aggiornata, quindi preferisco installare manualmente l'ultima:

```
export VER="5.0.4"
cd /tmp
wget https://files.phpmyadmin.net/phpMyAdmin/${VER}/phpMyAdmin-${VER}-all-languages.tar.gz
tar xvf phpMyAdmin-${VER}-all-languages.tar.gz
rm -f phpMyAdmin-${VER}-all-languages.tar.gz
mv phpMyAdmin* /usr/share/phpmyadmin
mkdir -p /var/lib/phpmyadmin/tmp
chown -R www-data:www-data /var/lib/phpmyadmin
mkdir /etc/phpmyadmin/
cp /usr/share/phpmyadmin/config.sample.inc.php  /usr/share/phpmyadmin/config.inc.php
```

Ora modifica il file `/usr/share/phpmyadmin/config.inc.php` e imposta la passphrase segreta e la directory temporanea:

```
// https://www.devglan.com/online-tools/bcrypt-hash-generator
$cfg['blowfish_secret'] = 'SECRET_HERE';
[...]
$cfg['TempDir'] = '/var/lib/phpmyadmin/tmp';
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

## Let's Encrypt

Per ottenere certificati SSL gratuiti con Let's Encrypt installa il potente (e semplice) strumento dehydrated:

```
cd /root
git clone https://github.com/lukas2511/dehydrated.git
cd dehydrated
touch domains.txt
cp docs/examples/config .
/root/dehydrated/dehydrated --register --accept-terms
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

Crea tutte le directory e i file necessari:

```
mkdir /root/cron_scripts
mkdir -p /var/www/vhosts
```

Ora scarica tutti gli strumenti per gestire il server in locale:

```
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/ADD_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/ADD_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/ADD_SSL.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/ALIAS_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/DEL_ALIAS.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/DEL_DOMAIN.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/DOMAIN_LIST.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/MYSQL_CREATE.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/UPDATE_SFTP_PASSWORD.sh
chmod 770 *.sh
```

Scarica anche gli strumenti che verranno usati con cron:

```
cd /root/cron_scripts
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/cron_scripts/backup_mysql.sh
wget https://raw.githubusercontent.com/matteomattei/servermaintenance/master/Debian10/LAMP/cron_scripts/mysql_optimize.sh
chmod 770 *.sh
```

- Modifica _/root/ADD_DOMAIN.sh_ e cambia la variabile **ADMIN_EMAIL** con il tuo indirizzo email.

## Configura CRON

Modifica _/etc/crontab_ e aggiungi le seguenti righe in fondo:

```
# mysql optimize tables
3  4  *  *  7   root    /root/cron_scripts/mysql_optimize.sh

# mysql backup
32 4  *  *  *   root    /root/cron_scripts/backup_mysql.sh

# letsencrypt
50 2 * * *      root    /root/dehydrated/dehydrated -c > /dev/null
```
