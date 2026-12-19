---
title: Come proteggere la cartella wp-content/uploads in WordPress ed evitare lo spam
seoTitle: Proteggere wp-content/uploads di WordPress dallo spam
description: "Impedisci agli attaccanti di usare la cartella uploads di WordPress per mandare spam: restringi i permessi e blocca gli script in wp-content/uploads."
date: '2014-08-19'
url: /it/protect-wp-content-uploads-folder-and-avoid-spam/
slug: protect-wp-content-uploads-folder-and-avoid-spam
topic: linux
topics:
- linux
tags:
- linux
- wordpress
- email
- postfix
- security
- server
- spam
- apache
---
Di solito il problema non è WordPress in sé, ma a volte installiamo molti plugin di origine poco nota o con dei bug, e questi possono compromettere l'intero server. Così, dopo decine di sessioni di manutenzione su server, riassumo qui tutte le best practice che ho trovato.

 - Se hai il controllo diretto dell'area di amministrazione di WP puoi limitare i permessi sul filesystem della cartella *uploads* al solo utente e gruppo:

```
chmod o-w wp-content/uploads
```

 Ricorda che in questo modo non potrai caricare file dall'area di amministrazione se il web server gira con i privilegi di *other*.
 
 - Controlla l'origine di tutti i plugin e assicurati di tenere aggiornata la tua installazione di WP. Infatti gli attaccanti usano spesso le ultime vulnerabilità per attaccare il tuo server!
 - Usa un utente diverso per ogni dominio. È una best practice generale, perché se un attaccante buca il tuo sito non potrà accedere con le stesse credenziali a tutti gli altri siti presenti sullo stesso server.
 - Impedisci l'esecuzione di script nella cartella *uploads* usando un file .htaccess speciale da mettere in *wp-content/uploads/*

```
<FilesMatch "\.(php|php5|php4|php3|pl|py|sh|cgi)$">
  order deny,allow
  deny from all
</FilesMatch>
```

Questa terza regola è molto importante e mi ha risparmiato parecchi mal di testa.
