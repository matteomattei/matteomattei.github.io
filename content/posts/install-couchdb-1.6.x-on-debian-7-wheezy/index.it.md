---
title: Installare CouchDB 1.6.x su Debian 7 (Wheezy)
description: "Installa CouchDB 1.6.x dai sorgenti su Debian 7 Wheezy: dipendenze, account couchdb, compilazione, link simbolici e verifica finale del funzionamento."
date: '2015-01-09'
url: /it/install-couchdb-1.6.x-on-debian-7-wheezy/
slug: install-couchdb-1.6.x-on-debian-7-wheezy
topic: linux
topics:
- linux
tags:
- linux
- server
- couchdb
- debian
- erlang
---

Configura il repository e installa tutte le dipendenze
------------------------------------------------------

```
echo "deb http://packages.erlang-solutions.com/debian wheezy contrib" >> /etc/apt/sources.list
wget -qO - http://packages.erlang-solutions.com/debian/erlang_solutions.asc | apt-key add -
apt-get update
apt-get install -y build-essential curl erlang-nox erlang-dev libmozjs185-1.0 libmozjs185-dev libcurl4-openssl-dev libicu-dev
```

Crea l'account CouchDB
----------------------

```
useradd -d /var/lib/couchdb couchdb
mkdir -p /usr/local/{lib,etc}/couchdb /usr/local/var/{lib,log,run}/couchdb /var/lib/couchdb
chown -R couchdb:couchdb /usr/local/{lib,etc}/couchdb /usr/local/var/{lib,log,run}/couchdb
chmod -R g+rw /usr/local/{lib,etc}/couchdb /usr/local/var/{lib,log,run}/couchdb
```

Installa CouchDB
----------------

```
wget http://apache.panu.it/couchdb/source/1.6.1/apache-couchdb-1.6.1.tar.gz
tar xzf apache-couchdb-1.6.1.tar.gz
cd apache-couchdb-1.6.1
./configure --prefix=/usr/local --with-js-lib=/usr/lib --with-js-include=/usr/include/js --enable-init
make && make install
```

Crea i symlink e avvia il database
----------------------------------

```
chown couchdb:couchdb /usr/local/etc/couchdb/local.ini
ln -s /usr/local/etc/init.d/couchdb /etc/init.d/couchdb
/etc/init.d/couchdb start
update-rc.d couchdb defaults
```

Verifica che tutto funzioni
---------------------------

```
curl http://127.0.0.1:5984/
```

L'output dovrebbe essere così:

```
{"couchdb":"Welcome","uuid":"5da242ff50cecec904d6caf36be34194","version":"1.6.1","vendor":{"name":"The Apache Software Foundation","version":"1.6.1"}}
```

Finalizza la configurazione
---------------------------
Per connetterti da remoto modifica */usr/local/etc/couchdb/local.ini* e cambia:

```
bind_address 127.0.0.1
```

in:

```
bind_address to 0.0.0.0
```

Riavvia il database:

```
service couchdb restart
```

E da un browser web visita il Futon di CouchDB:

```
http://HOST:5984/_utils
```
