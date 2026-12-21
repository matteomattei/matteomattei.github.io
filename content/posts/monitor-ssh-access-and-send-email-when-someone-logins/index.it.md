---
title: Monitorare gli accessi SSH e inviare una email quando qualcuno fa login
seoTitle: Monitorare gli accessi SSH e ricevere una email a ogni login
description: "Ricevi una email ogni volta che qualcuno entra nel tuo server via SSH: una regola rsyslog controlla le sessioni sshd e lancia uno script Python di avviso."
date: '2019-08-21'
url: /it/monitor-ssh-access-and-send-email-when-someone-logins/
slug: monitor-ssh-access-and-send-email-when-someone-logins
topic: linux
topics:
- linux
tags:
- linux
- server
- ssh
- rsyslog
- python
lastmod: 2026-12-21
---

Per monitorare gli accessi SSH possiamo affidarci a **rsyslog**, dato che tutti gli accessi SSH vengono registrati in /var/log/auth.log.
Inizia creando una configurazione rsyslog personalizzata `/etc/rsyslog.d/90-ssh.conf` con il seguente contenuto:

```ini
if $programname == 'sshd' and $msg contains 'session opened for user' then {
    ^/usr/local/bin/log_access.py
}
```

In pratica stiamo dicendo a rsyslog di cercare le righe in cui il nome del programma è **sshd** e il messaggio contiene **session opened for user**.
Ogni volta che la condizione sopra è soddisfatta, rsyslog chiamerà lo script che stiamo per creare, passandogli come parametro l'intera riga di log.

Supponiamo di voler ricevere una email con l'utente che ha effettuato l'accesso: apri il tuo editor e crea il file `/usr/local/bin/log_access.py`:

```python
#!/usr/bin/env python

import sys
import smtplib

smtp_port = 587
smtp_server = ""
smtp_user = ""
smtp_password = ""
sender_email = "noreply@myserver.com"
receiver_email = "youremail@domain.com"
message = """
Subject: SSH login to my server

"""

if len(sys.argv) == 0:
    sys.exit(0)

line = sys.argv[1].strip()

f = open('/var/log/logins.log','a')
f.write(line+"\n")
f.close()

message += line
server = smtplib.SMTP(smtp_server, smtp_port)
server.starttls()
server.login(smtp_user, smtp_password)
server.sendmail(sender_email, receiver_email, message)
```

Rendi il file eseguibile:

```
chmod +x /usr/local/bin/log_access.py
```

Ricordati di inserire i dati SMTP all'inizio dello script.
Come puoi vedere, lo script sopra registra anche tutti i login in `/var/log/logins.log`.

Sentiti libero di fare quello che vuoi nello script Python, quello sopra è solo un esempio!

Ora riavvia rsyslog e verifica che tutto funzioni come previsto.

```
/etc/init.d/rsyslog restart
```

Fammi sapere i tuoi casi d'uso e se questo articolo ti è stato utile!

Se stai configurando un server da zero, trovi tutti i passi nella guida [Setup completo di un web server con Debian 13 (Trixie)](/it/full-web-server-setup-with-debian-13-trixie/).
