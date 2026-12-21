---
title: Monitor SSH access and send email when someone logs in
seoTitle: Monitor SSH access and send email when someone logs in
description: "Get an email whenever someone logs in to your server over SSH: an rsyslog rule watches sshd sessions and runs a Python script that sends the alert."
date: '2019-08-21'
url: /monitor-ssh-access-and-send-email-when-someone-logins/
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

In order to monitor SSH access we can rely on **rsyslog** since all SSH accesses are recorded in /var/log/auth.log.
Start by creating a custom rsyslog configuration `/etc/rsyslog.d/90-ssh.conf` with the following content:

```ini
if $programname == 'sshd' and $msg contains 'session opened for user' then {
    ^/usr/local/bin/log_access.py
}
```

Basically we are telling rsyslog to look for lines where the program name is **sshd** and the message contains **session opened for user**.
Every time the above condition is matched, rsyslog will call the script we are going to create passing the entire log line as a parameter.

Assuming we want to receive an email with the user who has logged in, open your editor and create the file `/usr/local/bin/log_access.py`:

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

Make the file executable:

```
chmod +x /usr/local/bin/log_access.py
```

Remember to fill the SMTP data at the beginning of the script.
As you can see the above script also logs all logins to `/var/log/logins.log`.

Feel free to do what you want in the Python script, the above is only an example!

Now restart rsyslog and check that everything works as expected.

```
/etc/init.d/rsyslog restart
```

Let me know your use cases and whether this article helps you!

If you are setting up a server from scratch, you will find every step in [Full web server setup with Debian 13 (Trixie)](/full-web-server-setup-with-debian-13-trixie/).
