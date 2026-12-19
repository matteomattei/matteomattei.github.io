---
title: Utenti virtuali su vsftpd
description: Configura vsftpd su Linux con utenti virtuali, ognuno chiuso nella sua directory chroot, per dare a più account FTP cartelle diverse dello stesso dominio.
date: '2011-02-04'
url: /it/virtual-users-on-vsftpd/
slug: virtual-users-on-vsftpd
topic: linux
topics:
- linux
tags:
- linux
- ftp
- virtualization
- vsftp
---
![Logo di vsftpd](/public/posts_images/vsftpd_logo.jpg)
Di solito configuro [*vsftp*](http://vsftpd.beasts.org) sui web server per permettere l'accesso FTP in base ai domini. Qualche giorno fa un mio cliente mi ha chiesto di creare più utenti FTP per un singolo dominio, ognuno con una cartella root diversa all'interno di quel dominio.

Questa è la mia solita configurazione di **/etc/vsftpd.conf**

```
listen=YES
anonymous_enable=NO
local_enable=YES
virtual_use_local_privs=YES
write_enable=YES
connect_from_port_20=YES
xferlog_enable=YES
pam_service_name=vsftpd
guest_enable=YES
guest_username=www-data
user_sub_token=$USER
local_root=/var/www/$USER
chroot_local_user=YES
hide_ids=YES
force_dot_files=YES
ftpd_banner=Welcome to my private FTP service.
local_umask=022
```

e questo è il mio **/etc/pam.d/vsftpd**

```
auth required pam_pwdfile.so pwdfile /etc/ftpd.passwd
account required pam_permit.so
```

La prima volta ho creato il file **/etc/ftpd.passwd** in questo modo:

```
htpasswd -c -d -b /etc/ftpd.passwd domain1.com <password>
```

Per gli utenti successivi basta omettere il parametro "**-c**":

```
htpasswd -d -b /etc/ftpd.passwd domain2.com <password>
```

Con questa semplice configurazione tutti gli utenti hanno queste credenziali:

 - host: domain1.com
 - username: domain1.com
 - password: password
 - port: 21
 - Root folder: /var/www/domain1/

Ora il punto è: come possiamo creare più utenti per un singolo dominio, ognuno con una cartella root diversa?
La risposta è piuttosto semplice, seguimi!

Crea la cartella **/var/www/users** e aggiungi la riga seguente in fondo a */etc/vsftpd.conf*

```
user_config_dir=/var/www/users
```

Dentro la cartella */var/www/users* crea un file per ogni utente virtuale (per esempio l'utente **user1.domain1.com**) contenente una riga con la directory root di quell'utente:

```
echo "local_root=/var/www/domain1.com/pub/user1" > /var/www/users/user1.domain1.com
```

Ora aggiungi il nuovo utente/password in */etc/ftpd.passwd* come al solito:

```
htpasswd -d -b /etc/ftpd.passwd user1.domain1.com <password>
```

Riavvia il server vsftpd e prova la tua nuova configurazione!
