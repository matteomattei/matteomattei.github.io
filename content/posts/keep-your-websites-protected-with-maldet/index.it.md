---
title: Proteggi i tuoi siti web con Maldet
description: "Proteggi i tuoi siti web dal malware con Linux Malware Detect (maldet): installalo, configuralo e fai scansionare il web server ogni giorno da cron."
date: '2016-08-09'
url: /it/keep-your-websites-protected-with-maldet/
slug: keep-your-websites-protected-with-maldet
topic: linux
topics:
- linux
tags:
- maldet
- server
- web
- security
---

LMD (Linux Malware Detect), chiamato anche *maldet*, è uno scanner di malware per Linux sviluppato da [rfxn.com](https://www.rfxn.com) e rilasciato con licenza GNU GPLv2, progettato attorno alle minacce tipiche degli ambienti di hosting condiviso.

Questa guida ti mostra come installare, configurare ed eseguire maldet una volta al giorno in un cronjob.

Per prima cosa scarica l'ultima versione di maldetect, decomprimila e installala:

```
cd /usr/local/src
wget http://www.rfxn.com/downloads/maldetect-current.tar.gz
tar -zxvf maldetect-current.tar.gz
cd maldetect-*
./install.sh
```

Ora modifica il file di configurazione */usr/local/maldetect/conf.maldet* e imposta i seguenti valori:

```
email_alert="1"
email_addr="your-email@example.com"
quarantine_hits="1"
quarantine_clean="1"
default_monitor_mode="/path/to/monitor"
```

Il default monitor_mode viene usato da **inotify** nel caso tu voglia la protezione in tempo reale, altrimenti puoi affidarti solo al cronjob già configurato in */etc/cron.daily*.

Per la protezione in tempo reale avvia il monitor inotify di maldet: ```/etc/init.d/maldet start```

Ora aggiorna le definizioni dei malware ed esegui la tua prima scansione:

```
maldet -d                  # update the program
maldet -u                  # update malware definitions
maldet -a /path/to/scan    # scan all files in the path
```

L'ultimo comando può richiedere molto tempo, a seconda del numero di file da analizzare.
