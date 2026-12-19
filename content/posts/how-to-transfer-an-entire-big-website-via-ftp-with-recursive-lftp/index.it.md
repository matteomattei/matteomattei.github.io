---
title: Come trasferire un intero sito web via FTP con lftp ricorsivo
seoTitle: Trasferire un intero sito web via FTP con lftp ricorsivo
description: Questo articolo mostra come eseguire il trasferimento FTP di un intero sito web da server a server usando la riga di comando
date: '2009-01-12'
url: /it/how-to-transfer-an-entire-big-website-via-ftp-with-recursive-lftp/
slug: how-to-transfer-an-entire-big-website-via-ftp-with-recursive-lftp
topic: linux
topics:
- linux
tags:
- linux
- ftp
- tricks
---
In questi giorni devo trasferire alcuni siti web grossi da un server a un altro e l'unico modo era una connessione FTP, perché il server di destinazione non offriva nessun altro tipo di accesso. Dato che il numero di file era elevato (circa 12GB), ho creato un piccolo script da usare con **lftp** aperto in una **screen session**, per non tenere occupato il terminale *per giorni*.

Quindi ho creato uno script chiamato *sendfiles.sh* con il seguente contenuto:

```
set ftp:ssl-allow no
open -u username,password example.com
mirror -c -R /source-path /destination-path
quit
```

Dove i campi sono rispettivamente:

**username**: nome utente per l'accesso FTP  
**password**: password per l'accesso FTP  
**example.com**: server FTP di destinazione  
**source-path**: percorso di origine sul server locale  
**destination-path**: percorso remoto sul server FTP (dove / è la root dir dell'FTP)

Per eseguire lo script è sufficiente aprire una **screen session** (se vuoi lasciare il processo in background sul server di origine) e dare questo comando:

```
lftp -f sendfiles.sh
```
