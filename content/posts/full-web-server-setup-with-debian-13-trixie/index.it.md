---
title: Setup completo di un web server con Debian 13 (Trixie)
seoTitle: Setup completo di un web server con Debian 13 Trixie
description: "Configura un web server Debian 13 Trixie con Nginx, PHP-FPM 8.4, MariaDB 11.8, phpMyAdmin, Postfix, firewall ufw e Let's Encrypt, un pool PHP per sito."
date: 2026-12-21
url: /it/full-web-server-setup-with-debian-13-trixie/
slug: full-web-server-setup-with-debian-13-trixie
topic: linux
topics:
- linux
tags:
- linux
- server
- debian
- nginx
- php
- mariadb
draft: false
---

Questa è la versione per Debian 13 (Trixie) della guida che aggiorno a ogni rilascio di Debian: un server LEMP pronto per ospitare più siti, ciascuno isolato in un utente di sistema, un pool PHP-FPM e un database separati. Rispetto alla [versione per Debian 12](/it/full-web-server-setup-with-debian-12-bookworm/) il firewall è `ufw` al posto di Shorewall, i certificati si ottengono direttamente con il plugin Nginx di Certbot e phpMyAdmin gira in un suo pool PHP-FPM, dietro autenticazione HTTP.

Su Trixie i pacchetti principali sono Nginx 1.26, PHP 8.4, MariaDB 11.8 e Certbot 4.0. Tutti i comandi vanno eseguiti come root su una installazione appena fatta; negli esempi il sito è `example.com` e l'utente di sistema è `example`.

![Schema del percorso di una richiesta: il browser attraversa il firewall e arriva a Nginx, che passa le richieste PHP a PHP-FPM tramite socket Unix, e PHP interroga MariaDB](schema-richiesta.it.svg)

## Aggiorna il sistema e imposta hostname e fuso orario

```bash
apt update
apt full-upgrade
```

Imposta l'hostname completo (FQDN) e il fuso orario:

```bash
hostnamectl set-hostname web1.example.com
timedatectl set-timezone Europe/Rome
```

Aggiungi in `/etc/hosts` una riga con l'IP pubblico del server e il suo nome, subito sotto la riga di `localhost`:

```
xxx.xxx.xxx.xxx web1.example.com web1
```

Controlla che l'FQDN sia applicato:

```bash
hostname -f
```

Deve rispondere `web1.example.com`.

## Installa i pacchetti

```bash
apt install nginx php-fpm php-cli php-mysql php-curl php-gd php-mbstring php-xml php-zip \
    mariadb-server certbot python3-certbot-nginx ufw apache2-utils postfix bsd-mailx
```

Durante l'installazione compaiono alcune domande di `postfix`:

- **General type of mail configuration:** seleziona **Internet Site**
- **System mail name:** inserisci l'FQDN, per esempio `web1.example.com`

Poi installa phpMyAdmin separatamente, perché le sue domande sono diverse:

```bash
apt install phpmyadmin
```

- **Web server to reconfigure automatically:** non selezionare nulla (nemmeno Apache) e continua
- **Configure database for phpmyadmin with dbconfig-common?** seleziona **Yes**
- **MySQL application password for phpmyadmin:** lascia vuoto, ne viene generata una casuale

Su Trixie `php-fpm` installa PHP 8.4 e avvia il servizio `php8.4-fpm`. Puoi verificarlo:

```bash
php -v
systemctl is-active nginx php8.4-fpm mariadb
```

## Attiva il firewall

Prima di abilitare `ufw` apri la porta SSH, altrimenti ti chiudi fuori dal server:

```bash
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
ufw status
```

Se il tuo SSH ascolta su una porta diversa dalla 22, usa quella. Tutto il resto in ingresso viene scartato.

## Metti in sicurezza MariaDB

```bash
mariadb-secure-installation
```

Alle domande rispondi così: autenticazione `unix_socket` **Y** (root entra dal socket, senza password), cambio della password di root **n**, rimozione degli utenti anonimi **Y**, divieto di login remoto per root **Y**, rimozione del database `test` **Y**, ricarica dei privilegi **Y**.

Da root puoi poi entrare con `mariadb`, senza password. Crea il database e l'utente del sito:

```bash
mariadb <<'SQL'
CREATE DATABASE example CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'example'@'localhost' IDENTIFIED BY 'A_LONG_RANDOM_PASSWORD';
GRANT ALL PRIVILEGES ON example.* TO 'example'@'localhost';
SQL
```

L'utente può connettersi solo da `localhost` e vede solo il suo database. Per generare la password puoi usare `openssl rand -base64 24` (altri comandi utili li trovi in [alcuni comandi openssl](/it/list-of-some-useful-openssl-commands/)).

## Crea l'utente e le cartelle del sito

Ogni sito gira con un utente suo, così un sito compromesso non può leggere i file degli altri:

```bash
adduser --disabled-password --gecos "" example
mkdir -p /home/example/www /home/example/logs
chown example:example /home/example/www /home/example/logs
chmod 711 /home/example
```

Il `chmod 711` serve perché `adduser` crea la home con permessi `700`: Nginx (utente `www-data`) deve poterla attraversare per arrivare a `www`, senza però poterne elencare il contenuto.

## Configura il pool PHP-FPM del sito

Crea `/etc/php/8.4/fpm/pool.d/example.conf`:

```ini
[example]
user = example
group = example
listen = /run/php/php8.4-fpm-example.sock
listen.owner = www-data
listen.group = www-data

pm = ondemand
pm.max_children = 10
pm.process_idle_timeout = 30s

php_admin_flag[log_errors] = on
php_admin_value[error_log] = /home/example/logs/php-error.log
```

I processi PHP del sito girano come `example`; il socket è accessibile solo a Nginx. Con `pm = ondemand` i processi nascono quando arrivano le richieste e si chiudono dopo 30 secondi di inattività, comodo su un server con tanti siti poco visitati.

Il pool `www` di default non serve più: disattivalo rinominando il file, poi ricarica PHP-FPM:

```bash
mv /etc/php/8.4/fpm/pool.d/www.conf /etc/php/8.4/fpm/pool.d/www.conf.disabled
php-fpm8.4 -t
systemctl reload php8.4-fpm
```

`php-fpm8.4 -t` controlla la sintassi prima del reload.

## Configura Nginx

Crea `/etc/nginx/sites-available/example.com`:

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name example.com www.example.com;

    root /home/example/www;
    index index.php index.html;

    access_log /home/example/logs/access.log;
    error_log  /home/example/logs/error.log;

    location / {
        try_files $uri $uri/ =404;
    }

    location ~ \.php$ {
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:/run/php/php8.4-fpm-example.sock;
    }

    # hide dotfiles, except /.well-known (needed by Let's Encrypt)
    location ~ /\.(?!well-known) {
        deny all;
    }
}
```

Attivalo e ricarica Nginx:

```bash
ln -s /etc/nginx/sites-available/example.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

Per provare che Nginx, PHP e il database parlano tra loro, crea un file di prova:

```bash
cat > /home/example/www/test.php <<'PHP'
<?php
echo "PHP " . PHP_VERSION . "\n";
$db = new mysqli('localhost', 'example', 'A_LONG_RANDOM_PASSWORD', 'example');
echo "MariaDB " . $db->server_info . "\n";
PHP
chown example:example /home/example/www/test.php
curl -H "Host: example.com" http://127.0.0.1/test.php
```

Se vedi le due versioni è tutto a posto. Poi **cancella il file di prova**:

```bash
rm /home/example/www/test.php
```

## Ottieni il certificato Let's Encrypt

Il DNS di `example.com` e `www.example.com` deve già puntare al server. Con il plugin Nginx, Certbot ottiene il certificato, modifica il server block e aggiunge il redirect da HTTP a HTTPS:

```bash
certbot --nginx -d example.com -d www.example.com -m you@example.com --agree-tos --redirect
```

Il rinnovo è automatico, gestito da un timer di systemd. Verifica che sia attivo e che il rinnovo funzioni:

```bash
systemctl list-timers certbot.timer
certbot renew --dry-run
```

## Configura phpMyAdmin

phpMyAdmin si installa in `/usr/share/phpmyadmin`. Lo pubblichiamo su un sottodominio dedicato (qui `pma.example.com`, che deve puntare al server) con un pool PHP-FPM che gira come `www-data`. Crea `/etc/php/8.4/fpm/pool.d/phpmyadmin.conf`:

```ini
[phpmyadmin]
user = www-data
group = www-data
listen = /run/php/php8.4-fpm-phpmyadmin.sock
listen.owner = www-data
listen.group = www-data

pm = ondemand
pm.max_children = 5
pm.process_idle_timeout = 30s
```

```bash
php-fpm8.4 -t
systemctl reload php8.4-fpm
```

Su MariaDB l'utente `root` entra dal socket Unix e non può autenticarsi da phpMyAdmin: crea un utente amministratore apposta, con una password lunga e casuale:

```bash
mariadb <<'SQL'
CREATE USER 'pma_admin'@'localhost' IDENTIFIED BY 'ANOTHER_LONG_PASSWORD';
GRANT ALL PRIVILEGES ON *.* TO 'pma_admin'@'localhost' WITH GRANT OPTION;
SQL
```

Poiché phpMyAdmin è un bersaglio molto attaccato, lo mettiamo dietro una seconda password, con l'autenticazione HTTP di Nginx. Il comando chiede la password e la salva già cifrata:

```bash
printf 'admin:%s\n' "$(openssl passwd -apr1)" > /etc/nginx/.htpasswd
chown root:www-data /etc/nginx/.htpasswd
chmod 640 /etc/nginx/.htpasswd
```

Crea `/etc/nginx/sites-available/pma.example.com`:

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name pma.example.com;

    root /usr/share/phpmyadmin;
    index index.php;

    auth_basic "Restricted area";
    auth_basic_user_file /etc/nginx/.htpasswd;

    location / {
        try_files $uri $uri/ =404;
    }

    location ~ \.php$ {
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:/run/php/php8.4-fpm-phpmyadmin.sock;
    }

    location ~ /\.(?!well-known) {
        deny all;
    }
}
```

Attivalo e ottieni il certificato, così le password non viaggiano in chiaro:

```bash
ln -s /etc/nginx/sites-available/pma.example.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
certbot --nginx -d pma.example.com -m you@example.com --agree-tos --redirect
```

Apri `https://pma.example.com/`: ti chiede prima l'utente `admin` di Nginx, poi il login di phpMyAdmin con `pma_admin`.

## Configura Postfix

Postfix serve solo a spedire le email del server (avvisi, cron, PHP): non apriamo la porta 25 in ingresso. Controlla che il nome di dominio sia quello giusto:

```bash
cat /etc/mailname
postconf -e "inet_interfaces = loopback-only"
systemctl restart postfix
```

Se il nome in `/etc/mailname` non è l'FQDN del server, correggilo e riavvia Postfix. `inet_interfaces = loopback-only` fa ascoltare Postfix solo su localhost. Prova a spedire una email (sostituisci l'indirizzo):

```bash
echo "Test from the server" | mail -s "Postfix test" you@example.com
tail -n 5 /var/log/mail.log
```

Se `/var/log/mail.log` non esiste, usa `journalctl -u postfix -n 20`. Perché i grandi provider accettino la posta, il record DNS PTR (reverse DNS) dell'IP deve corrispondere all'FQDN del server e conviene configurare i record SPF del dominio; molti VPS bloccano l'uscita sulla porta 25, nel qual caso serve un relay SMTP esterno.

## Rotazione dei log

I log del sito sono in `/home/example/logs/`, fuori dalla cartella standard di Nginx, quindi `logrotate` non li conosce. Crea `/etc/logrotate.d/siti-web`:

```
/home/*/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    copytruncate
}
```

`copytruncate` copia il log e poi lo svuota senza chiudere il file: Nginx e PHP-FPM continuano a scriverci senza bisogno di essere riavviati.

## Aggiungere un secondo sito

Per ogni nuovo sito ripeti quattro passi: utente e cartelle, database e utente MariaDB, pool PHP-FPM (cambiando `[example]`, `user`, `group` e il nome del socket), server block Nginx e `certbot --nginx`. Se ne gestisci molti conviene scriverci sopra uno script.

## Cosa fare dopo

- Fatti avvisare a ogni accesso SSH: [Monitorare gli accessi SSH e inviare una email quando qualcuno fa login](/it/monitor-ssh-access-and-send-email-when-someone-logins/).
- Pianifica i dump del database: [Come fare il backup di un database MySQL con shell e cron](/it/how-to-backup-mysql-database-using-shell-and-cron/).

## Versioni precedenti di questa guida

- [Setup completo di un web server con Debian 12 (Bookworm)](/it/full-web-server-setup-with-debian-12-bookworm/)
- [Setup completo di un web server con Debian 11 (Bullseye)](/it/full-web-server-setup-with-debian-11-bullseye/)
- [Setup completo di un web server con Debian 10 (Buster)](/it/full-web-server-setup-with-debian-10-buster/)
