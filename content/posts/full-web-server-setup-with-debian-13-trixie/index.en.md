---
title: Full web server setup with Debian 13 (Trixie)
seoTitle: Full web server setup with Debian 13 (Trixie)
description: "Set up a Debian 13 Trixie web server with Nginx, PHP-FPM 8.4, MariaDB 11.8, phpMyAdmin, Postfix, ufw firewall and Let's Encrypt, one PHP pool per site."
date: 2026-12-21
url: /full-web-server-setup-with-debian-13-trixie/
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

This is the Debian 13 (Trixie) edition of the guide I update with every Debian release: a LEMP server ready to host several sites, each isolated in its own system user, PHP-FPM pool and database. Compared with the [Debian 12 version](/full-web-server-setup-with-debian-12-bookworm/), the firewall is `ufw` instead of Shorewall, certificates come straight from Certbot's Nginx plugin, and phpMyAdmin runs in its own PHP-FPM pool behind HTTP authentication.

On Trixie the main packages are Nginx 1.26, PHP 8.4, MariaDB 11.8 and Certbot 4.0. Run every command as root on a fresh installation; in the examples the site is `example.com` and the system user is `example`.

![Path of a request: the browser crosses the firewall and reaches Nginx, which hands PHP requests to PHP-FPM over a Unix socket, and PHP queries MariaDB](schema-richiesta.en.svg)

## Update the system and set hostname and timezone

```bash
apt update
apt full-upgrade
```

Set the fully qualified hostname (FQDN) and the timezone:

```bash
hostnamectl set-hostname web1.example.com
timedatectl set-timezone Europe/Rome
```

Add a line with the server's public IP and its name to `/etc/hosts`, right below the `localhost` line:

```
xxx.xxx.xxx.xxx web1.example.com web1
```

Check that the FQDN is applied:

```bash
hostname -f
```

It must answer `web1.example.com`.

## Install the packages

```bash
apt install nginx php-fpm php-cli php-mysql php-curl php-gd php-mbstring php-xml php-zip \
    mariadb-server certbot python3-certbot-nginx ufw apache2-utils postfix bsd-mailx
```

During the installation `postfix` asks a few questions:

- **General type of mail configuration:** select **Internet Site**
- **System mail name:** enter the FQDN, for example `web1.example.com`

Then install phpMyAdmin separately, because its questions are different:

```bash
apt install phpmyadmin
```

- **Web server to reconfigure automatically:** select nothing (not even Apache) and continue
- **Configure database for phpmyadmin with dbconfig-common?** select **Yes**
- **MySQL application password for phpmyadmin:** leave it empty, a random one is generated

On Trixie `php-fpm` installs PHP 8.4 and starts the `php8.4-fpm` service. You can check it:

```bash
php -v
systemctl is-active nginx php8.4-fpm mariadb
```

## Enable the firewall

Open the SSH port before enabling `ufw`, or you will lock yourself out of the server:

```bash
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
ufw status
```

If your SSH listens on a port other than 22, use that one. Everything else inbound is dropped.

## Secure MariaDB

```bash
mariadb-secure-installation
```

Answer the questions like this: `unix_socket` authentication **Y** (root logs in through the socket, no password), change the root password **n**, remove anonymous users **Y**, disallow remote root login **Y**, remove the `test` database **Y**, reload privileges **Y**.

From then on you can log in as root with `mariadb`, no password. Create the site's database and user:

```bash
mariadb <<'SQL'
CREATE DATABASE example CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'example'@'localhost' IDENTIFIED BY 'A_LONG_RANDOM_PASSWORD';
GRANT ALL PRIVILEGES ON example.* TO 'example'@'localhost';
SQL
```

The user can only connect from `localhost` and only sees its own database. To generate the password you can use `openssl rand -base64 24` (more handy commands in [some useful openssl commands](/list-of-some-useful-openssl-commands/)).

## Create the site's user and folders

Every site runs with its own user, so a compromised site cannot read the files of the others:

```bash
adduser --disabled-password --gecos "" example
mkdir -p /home/example/www /home/example/logs
chown example:example /home/example/www /home/example/logs
chmod 711 /home/example
```

The `chmod 711` is needed because `adduser` creates the home with `700` permissions: Nginx (user `www-data`) must be able to traverse it to reach `www`, without being able to list its content.

## Configure the site's PHP-FPM pool

Create `/etc/php/8.4/fpm/pool.d/example.conf`:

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

The site's PHP processes run as `example`; the socket is accessible only to Nginx. With `pm = ondemand` processes are spawned when requests arrive and exit after 30 seconds of inactivity, handy on a server with many low-traffic sites.

The default `www` pool is no longer needed: disable it by renaming the file, then reload PHP-FPM:

```bash
mv /etc/php/8.4/fpm/pool.d/www.conf /etc/php/8.4/fpm/pool.d/www.conf.disabled
php-fpm8.4 -t
systemctl reload php8.4-fpm
```

`php-fpm8.4 -t` checks the syntax before the reload.

## Configure Nginx

Create `/etc/nginx/sites-available/example.com`:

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

Enable it and reload Nginx:

```bash
ln -s /etc/nginx/sites-available/example.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

To check that Nginx, PHP and the database talk to each other, create a test file:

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

If you see both versions, everything is fine. Then **delete the test file**:

```bash
rm /home/example/www/test.php
```

## Get the Let's Encrypt certificate

The DNS of `example.com` and `www.example.com` must already point to the server. With the Nginx plugin, Certbot gets the certificate, edits the server block and adds the HTTP to HTTPS redirect:

```bash
certbot --nginx -d example.com -d www.example.com -m you@example.com --agree-tos --redirect
```

Renewal is automatic, handled by a systemd timer. Check that it is active and that renewal works:

```bash
systemctl list-timers certbot.timer
certbot renew --dry-run
```

## Configure phpMyAdmin

phpMyAdmin installs in `/usr/share/phpmyadmin`. We publish it on a dedicated subdomain (here `pma.example.com`, which must point to the server) with a PHP-FPM pool running as `www-data`. Create `/etc/php/8.4/fpm/pool.d/phpmyadmin.conf`:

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

On MariaDB the `root` user logs in through the Unix socket and cannot authenticate from phpMyAdmin: create a dedicated administrator user, with a long random password:

```bash
mariadb <<'SQL'
CREATE USER 'pma_admin'@'localhost' IDENTIFIED BY 'ANOTHER_LONG_PASSWORD';
GRANT ALL PRIVILEGES ON *.* TO 'pma_admin'@'localhost' WITH GRANT OPTION;
SQL
```

Since phpMyAdmin is a heavily attacked target, we put it behind a second password, using Nginx HTTP authentication. The command asks for the password and stores it already hashed:

```bash
printf 'admin:%s\n' "$(openssl passwd -apr1)" > /etc/nginx/.htpasswd
chown root:www-data /etc/nginx/.htpasswd
chmod 640 /etc/nginx/.htpasswd
```

Create `/etc/nginx/sites-available/pma.example.com`:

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

Enable it and get the certificate, so the passwords do not travel in clear text:

```bash
ln -s /etc/nginx/sites-available/pma.example.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
certbot --nginx -d pma.example.com -m you@example.com --agree-tos --redirect
```

Open `https://pma.example.com/`: it first asks for the Nginx `admin` user, then for the phpMyAdmin login with `pma_admin`.

## Configure Postfix

Postfix is only used to send the server's own emails (alerts, cron, PHP): we do not open port 25 inbound. Check that the domain name is the right one:

```bash
cat /etc/mailname
postconf -e "inet_interfaces = loopback-only"
systemctl restart postfix
```

If the name in `/etc/mailname` is not the server's FQDN, fix it and restart Postfix. `inet_interfaces = loopback-only` makes Postfix listen on localhost only. Try sending an email (replace the address):

```bash
echo "Test from the server" | mail -s "Postfix test" you@example.com
tail -n 5 /var/log/mail.log
```

If `/var/log/mail.log` does not exist, use `journalctl -u postfix -n 20`. For the big providers to accept your mail, the PTR (reverse DNS) record of the IP must match the server's FQDN and you should set up the domain's SPF record; many VPS providers block outbound port 25, in which case you need an external SMTP relay.

## Log rotation

The site logs are in `/home/example/logs/`, outside Nginx's standard folder, so `logrotate` does not know them. Create `/etc/logrotate.d/websites`:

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

`copytruncate` copies the log and then empties it without closing the file: Nginx and PHP-FPM keep writing to it with no need to restart.

## Adding a second site

For every new site repeat four steps: user and folders, MariaDB database and user, PHP-FPM pool (changing `[example]`, `user`, `group` and the socket name), Nginx server block and `certbot --nginx`. If you manage many sites it is worth scripting it.

## What to do next

- Get an email on every SSH login: [Monitor SSH access and send email when someone logs in](/monitor-ssh-access-and-send-email-when-someone-logins/).
- Schedule database dumps: [How to backup a MySQL database using shell and cron](/how-to-backup-mysql-database-using-shell-and-cron/).

## Previous versions of this guide

- [Full web server setup with Debian 12 (Bookworm)](/full-web-server-setup-with-debian-12-bookworm/)
- [Full web server setup with Debian 11 (Bullseye)](/full-web-server-setup-with-debian-11-bullseye/)
- [Full web server setup with Debian 10 (Buster)](/full-web-server-setup-with-debian-10-buster/)
