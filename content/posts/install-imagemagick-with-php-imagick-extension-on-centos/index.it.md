---
title: Installare ImageMagick con l'estensione PHP imagick su CentOS
seoTitle: Installare ImageMagick e l'estensione PHP imagick su CentOS
description: Installa ImageMagick e l'estensione PHP imagick su CentOS con yum e pecl, risolvi l'errore di compilazione dovuto a /tmp noexec e abilita il modulo.
date: '2008-10-08'
url: /it/install-imagemagick-with-php-imagick-extension-on-centos/
slug: install-imagemagick-with-php-imagick-extension-on-centos
topic: linux
topics:
- linux
tags:
- linux
- php
- centos
- imagick
---
Per installare ImageMagick con l'estensione PHP imagick su Linux CentOS bisogna seguire questi passaggi:

```
yum install ImageMagick
yum install ImageMagick-devel
pecl install imagick
```

Se ottieni un errore come questo:  
```
root@myhost [~]# pecl install imagick
downloading imagick-3.0.1.tgz ...
Starting to download imagick-3.0.1.tgz (93,920 bytes)
.....................done: 93,920 bytes
13 source files, building
running: phpize
Configuring for:
PHP Api Version:         20090626
Zend Module Api No:      20090626
Zend Extension Api No:   220090626
Please provide the prefix of Imagemagick installation [autodetect] :
building in /var/tmp/pear-build-root/imagick-3.0.1
running: /root/tmp/pear/imagick/configure --with-imagick
checking for egrep... grep -E
checking for a sed that does not truncate output... /bin/sed
checking for cc... cc
checking for C compiler default output file name... a.out
checking whether the C compiler works... configure: error: cannot run C compiled programs.
If you meant to cross compile, use `--host'.
See `config.log' for more details.
ERROR: `/root/tmp/pear/imagick/configure --with-imagick' failed
```

Guarda la tua cartella /tmp... quasi sicuramente è montata con il flag **noexec**. Rimontala senza **noexec** e riprova:  

```
mount -o remount,rw /tmp
```

Alla fine dell'installazione, crea un file di inclusione per il modulo **imagick.so** e riavvia Apache:

```
echo "extension=imagick.so" > /etc/php.d/imagick.ini
/etc/init.d/httpd restart
```

Verifica il corretto caricamento del modulo imagick con:

```
php -m | grep imagick
```
