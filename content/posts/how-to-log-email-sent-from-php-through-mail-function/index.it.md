---
title: Come registrare nei log le email inviate da PHP con la funzione mail()
seoTitle: Log delle email inviate da PHP con la funzione mail()
description: In un ambiente LAMP spesso è utile registrare da quale virtual host vengono inviate le email. Lo script in questo articolo mostra come fare.
date: '2013-02-03'
url: /it/how-to-log-email-sent-from-php-through-mail-function/
slug: how-to-log-email-sent-from-php-through-mail-function
topic: programming
topics:
- programming
tags:
- bash
- linux
- php
- email
- postfix
- security
- server
- spam
---
Se hai un sito web in un ambiente a virtualhost che è sotto attacco e inizia a inviare tonnellate di email, a volte è difficile capire da dove parta l'attacco (soprattutto se hai diversi virtual host). Con un piccolo script PHP, però, puoi capire da quale cartella arriva l'attacco.

Crea il file seguente in un posto sicuro e chiamalo *phpsendmail*:

```php
#!/usr/bin/php
<?php
$sendmail = '/usr/sbin/sendmail';
$logfile = '/var/log/mail_php.log';

/* Get email content */
$logline = '';
$mail = '';
$fp = fopen('php://stdin', 'r');

while ($line = fgets($fp))
{
  if(preg_match('/^to:/i', $line) || preg_match('/^from:/i', $line))
  {
    $logline .= trim($line).' ';
  }
  $mail .= $line;
}

/* Build sendmail command */
$cmd = 'echo ' . escapeshellarg($mail) . ' | '.$sendmail.' -t -i';
for ($i = 1; $i &lt; $_SERVER['argc']; $i++)
{
  $cmd .= escapeshellarg($_SERVER['argv'][$i]).' ';
}

/* Log line */
$path = isset($_ENV['PWD']) ? $_ENV['PWD'] : $_SERVER['PWD'];
file_put_contents($logfile, date('Y-m-d H:i:s') . ' ' . $logline .'  ==> ' .$path."\n", FILE_APPEND);

/* Call sendmail */
return shell_exec($cmd);
?>
```

Ora crea il file di log e imposta i permessi corretti:

```
touch /var/log/mail_php.log
chmod 777 /var/log/mail_php.log
chmod 777 /path/to/phpsendmail
```

Ora devi modificare la configurazione di php.ini (*/etc/php5/apache2/php.ini* in Debian). Cerca la sezione **[mail function]** e impostala così:

```
[mail function]
;SMTP = localhost
;smtp_port = 25
sendmail_path = /path/to/phpsendmail
```

Ora puoi riavviare Apache e guardare il file */var/log/mail_php.log*.  
Il suo contenuto dovrebbe essere simile a questo:

```
2013-02-03 17:50:57  To: mail1@domain1.com From: mail2@domain2.com ==> /var/www/vhosts/domain1/httpdocs
2013-02-03 17:50:59  To: mail3@domain3.com From: mail4@domain4.com ==> /var/www/vhosts/domain2/httpdocs/libraries
2013-02-03 17:51:02  To: mail5@domain5.com From: mail6@domain6.com ==> /var/www/vhosts/domain2/httpdocs/assets
```
Aggiornamento agosto 2014
-------------------------
Ho trovato un modo più comodo per farlo... e mi ha salvato la vita con alcuni server colpiti da migliaia di email di SPAM. Ti basta creare un paio di file:

`env.php`

```php
<?php
putenv("HTTP_HOST=".@$_SERVER["HTTP_HOST"]);
putenv("SCRIPT_NAME=".@$_SERVER["SCRIPT_NAME"]);
putenv("SCRIPT_FILENAME=".@$_SERVER["SCRIPT_FILENAME"]);
putenv("DOCUMENT_ROOT=".@$_SERVER["DOCUMENT_ROOT"]);
putenv("REMOTE_ADDR=".@$_SERVER["REMOTE_ADDR"]);
?>
```

`sendmail-wrapper`

```
#!/bin/sh
logger -p mail.info sendmail-wrapper.sh: \
  site=${HTTP_HOST}, \
  client=${REMOTE_ADDR}, \
  script=${SCRIPT_NAME}, \
  pwd=${PWD}, \
  uid=${UID}, \
  user=$(whoami)
/usr/sbin/sendmail -t -i $*
```

Ora, come sopra, imposta i permessi corretti e modifica php.ini:

```
chmod +x /usr/local/bin/sendmail-wrapper
chmod +x /usr/loca/bin/env.php
```

```
[mail function]
;SMTP = localhost
;smtp_port = 25
sendmail_path = /usr/local/bin/sendmail-wrapper
auto_prepend_file = /usr/local/bin/env.php
```

Riavvia Apache e guarda /var/log/mail.info. Ora il contenuto è simile al seguente:

```
Aug 18 20:35:42 vps74403 logger: sendmail-wrapper.sh: site=www.example.com, client=77.221.130.44, script=/WP/wp-content/uploads/flags/plugin.php, pwd=/var/www/vhosts/example.com/WP/wp-content/uploads/flags, uid=, user=www-data
Aug 18 20:35:42 vps74403 logger: sendmail-wrapper.sh: site=www.example.com, client=77.221.130.44, script=/WP/wp-content/uploads/flags/plugin.php, pwd=/var/www/vhosts/example.com/WP/wp-content/uploads/flags, uid=, user=www-data
Aug 18 20:35:42 vps74403 logger: sendmail-wrapper.sh: site=www.example.com, client=77.221.130.44, script=/WP/wp-content/uploads/flags/plugin.php, pwd=/var/www/vhosts/example.com/WP/wp-content/uploads/flags, uid=, user=www-data
```
