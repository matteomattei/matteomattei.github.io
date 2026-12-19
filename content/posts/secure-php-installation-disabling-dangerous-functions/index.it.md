---
title: Rendere sicura l'installazione di PHP disabilitando le funzioni pericolose
seoTitle: Rendere sicuro PHP disabilitando le funzioni pericolose
description: Una guida su come rendere più sicura l'installazione di PHP sul tuo server di produzione disabilitando le funzioni pericolose.
date: '2016-08-09'
url: /it/secure-php-installation-disabling-dangerous-functions/
slug: secure-php-installation-disabling-dangerous-functions
topic: linux
topics:
- linux
tags:
- php
- server
- security
---

Gli attacchi che sfruttano le vulnerabilità di PHP sono molto comuni e ogni sysadmin dovrebbe proteggere e rafforzare il più possibile l'infrastruttura del server e la configurazione di PHP per prevenire questo tipo di attacchi. Oggi ti mostro come regolare la configurazione di PHP per disabilitare alcune funzioni **pericolose** e rivelare all'esterno meno informazioni possibili.

Tutte le modifiche che faremo si trovano in *php.ini*:

```
expose_php = Off          # we don't want to let the clients know we are using PHP
display_errors = Off      # in case of error we don't want to show it
register_argc_argv = Off  # for better performance
allow_url_fopen = Off     # no external URL access
allow_url_include = Off   # no external URL access
disable_functions = exec,passthru,shell_exec,system,proc_open,popen,curl_exec,curl_multi_exec,parse_ini_file,show_source # potential dangerous functions to disable
```

Dopodiché riavvia il web server e crea una pagina con `phpinfo()` per assicurarti che i nuovi valori siano stati impostati correttamente.
