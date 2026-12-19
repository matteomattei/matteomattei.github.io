---
title: Nascondere file e directory in Apache disabilitando la navigazione
seoTitle: "Nascondere file e directory in Apache: no directory listing"
description: "Impedisci ad Apache di elencare i file di una directory senza pagina index: disabilita la navigazione con Options -Indexes in httpd.conf o in .htaccess."
date: '2008-05-14'
url: /it/hide-file-and-directory-in-apache-disabling-browsing/
slug: hide-file-and-directory-in-apache-disabling-browsing
topic: linux
topics:
- linux
tags:
- apache
- linux
- tricks
---
Se vuoi disabilitare la navigazione di file e directory sul tuo web server Apache, in modo che nessun utente possa vedere il contenuto di una directory (se non è presente index.php/index.html), devi modificare un po' la configurazione di Apache oppure aggiungere una nuova istruzione nel file *.htaccess*.

Ti mostro come fare in entrambi i casi:

 1.  **Configurazione di Apache: httpd.conf/virtual-hosts**  
Modifica il tuo virtualhost aggiungendo queste righe:

```
<Directory "/home/httpd/html/mydomain/files">
    Options -Indexes
</Directory>
```

 2.  **.htaccess**  
Aggiungi questa riga al file .htaccess:

```
Options -Indexes
```

Nel primo caso devi riavviare il server Apache.
