---
title: Installare GoAccess per monitorare le statistiche del web server
seoTitle: Installare GoAccess per le statistiche del web server
description: Installa GoAccess dai sorgenti su CentOS e usalo per trasformare i log di accesso di Apache o Nginx in report dettagliati e statistiche del web server.
date: '2016-08-09'
url: /it/install-and-configure-goaccess-on-centos-to-monitor-apache-statistics/
slug: install-and-configure-goaccess-on-centos-to-monitor-apache-statistics
topic: linux
topics:
- linux
tags:
- centos
- server
- monitor
- apache
---

[GoAccess](https://goaccess.io/) è un ottimo strumento che analizza i log di Apache e crea un report in vari formati, estraendo moltissimi dati e statistiche interessanti. Questa guida è stata testata su CentOS 6.x ma dovrebbe essere molto simile anche per altre distribuzioni.

Per prima cosa installa alcune dipendenze, dato che compileremo i sorgenti:

```
yum install glib2 glib2-devel glibc make
```

Scarica il codice sorgente di goaccess, compilalo e installalo:

```
cd /usr/loca/src
wget http://tar.goaccess.io/goaccess-1.0.2.tar.gz
tar xzf goaccess-1.0.2.tar.gz
cd goaccess-1.0.2
./configure
make
make install
```

Ora avvia goaccess e seleziona dall'elenco proposto il formato del file di log di Apache. Se sai già come viene generato il file di log di Apache, puoi modificare il file di configurazione */usr/local/etc/goaccess.conf* con i pattern appropriati per **time-format**, **date-format** e **log-format**. Nel mio caso ho questi:

```
time-format %H:%M:%S
date-format %d/%b/%Y
log-format %h %^[%d:%t %^] "%r" %s %b
```

Crea una cartella *goaccess* dentro la document root di un virtualhost (in modo che sia raggiungibile dal web):

```
mkdir /var/www/vhosts/myhost.com/public_html/goaccess
chown myuser.myuser /var/www/vhosts/myhost.com/public_html/goaccess
```

Ora modifica */etc/crontab* e aggiungi un cronjob per goaccess che viene eseguito ogni 10 minuti:

```
*/10 * * * *    myuser    /usr/local/bin/goaccess -f /usr/local/apache/logs/access_log -a -d -o /var/www/vhosts/myhost.com/public_html/goaccess/index.html &> /dev/null 
```

In genere è una buona idea proteggere la cartella goaccess con una password, in modo che nessuno tranne te possa accedere alle statistiche del web server.

```
cat << EOF > /var/www/vhosts/myhost.com/public_html/goaccess/.htaccess
AuthType Basic
AuthName "GoAccess"
AuthUserFile /home/myuser/goaccess_htpasswd
Require valid-user
EOF

htpasswd -c /home/myuser/goaccess_htpasswd myuser
```

Ora ogni 10 minuti le statistiche del tuo web server Apache (o Nginx) vengono analizzate e servite in una bella interfaccia web HTML!
