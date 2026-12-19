---
title: Errore fatale di PHP con PhpMyAdmin e APC
description: Se PhpMyAdmin e APC vanno in conflitto, devi modificare la configurazione di PHP per disabilitare APC per PhpMyAdmin
date: '2011-11-26'
url: /it/php-fatal-error-with-phpmyadmin-and-apc/
slug: php-fatal-error-with-phpmyadmin-and-apc
topic: linux
topics:
- linux
tags:
- linux
- mysql
- php
- apc
- tricks
---
Se usi PhpMyAdmin e APC, può capitare di ottenere errori come questi:

```
PHP Fatal error:  Call to undefined function PMA_log_user() in /usr/share/webapps/phpMyAdmin/libraries/common.inc.php on line 914
PHP Fatal error:  Call to undefined function PMA_select_language() in /usr/share/webapps/phpMyAdmin/libraries/auth/cookie.auth.lib.php on line 220
PHP Fatal error:  Call to undefined function pma_generate_common_url() in /usr/share/webapps/phpMyAdmin/libraries/header_meta_style.inc.php on line 48
PHP Fatal error:  Call to undefined function PMA_DBI_connect() in /srv/http/librolandia.it/test/phpmyadmin/libraries/common.inc.php on line 916
PHP Fatal error:  Class 'PMA_Error_Handler' not found in /path/to/phpMyAdmin/libraries/common.inc.php on line 58
PHP Fatal error:  Call to undefined function PMA_getenv() in /path/to/phpMyAdmin/libraries/common.inc.php on line 143
```

Se è il tuo caso, devi fare qualche piccola modifica per *disabilitare apc nel virtual host di phpmyadmin*:

```
Alias /phpmyadmin "/usr/share/webapps/phpMyAdmin"
<Directory "/usr/share/webapps/phpMyAdmin">
      AllowOverride All
      Options FollowSymlinks
      Order allow,deny
      Allow from all
      php_admin_value open_basedir "/srv/:/tmp/:/usr/share/webapps/:/etc/webapps:/usr/share/pear/"
      php_admin_value apc.enabled 0
</Directory>
```

Modifica anche il filtro di apc in *php.ini*, nella sezione APC:

```
[APC]
apc.filter="-/usr/share/webapps/phpMyAdmin/.*"
```

Ora riavvia Apache e phpMyAdmin dovrebbe funzionare regolarmente.
