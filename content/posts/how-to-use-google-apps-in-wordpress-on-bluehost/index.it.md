---
title: Come usare Google Apps in WordPress su Bluehost
description: Un rapido tutorial per configurare il tuo blog WordPress su Bluehost in modo da usare Google Apps e i relativi servizi email
date: '2011-01-12'
url: /it/how-to-use-google-apps-in-wordpress-on-bluehost/
slug: how-to-use-google-apps-in-wordpress-on-bluehost
topic: linux
topics:
- linux
tags:
- wordpress
- bluehost
- email
- tricks
---
In questi giorni ho passato molto tempo a cercare un modo per cambiare l'indirizzo email dell'amministratore su [Bluehost](http://www.bluehost.com) e ho trovato una soluzione che funziona! Il problema è che Bluehost usa *Exim* come mail server, configurato per richiedere un indirizzo email valido e registrato.

Questo è il mio scenario:

 - Alcuni domini con il record *mx* puntato a Google Apps (userò *myprivatedomain.com* come esempio).
 - Nessuna casella creata su Bluehost, perché ho già creato delle caselle con Google Apps.
 - *myprivatedomain.com* con *info@myprivatedomain.com* come email dell'amministratore impostata in *Settings -> General* nel pannello di Bluehost.

A questo punto, ogni email inviata dai commenti ha questo header:

```
user <user@boxXXX.bluehost.com>
```

Voglio cambiarlo per avere questo indirizzo nei miei commenti:

```
info <info@myprivatedomain.com>
```

Questi sono i passi da seguire:

 1. Accedi al cPanel di Bluehost e vai su **Mail -> MX Entry**. Qui seleziona il tuo host (*myprivatedomain.com*), aggiungi questi record MX come nell'immagine qui sotto e assicurati di impostare **Remote Mail Exchanger**:
    *   1 ASPMX.L.GOOGLE.COM.
    *   5 ALT1.ASPMX.L.GOOGLE.COM
    *   5 ALT2.ASPMX.L.GOOGLE.COM
    *   10 ASPMX2.GOOGLEMAIL.COM
    *   10 ASPMX3.GOOGLEMAIL.COM

    ![Pannello MX Entry di Bluehost impostato su Remote Mail Exchanger con i record MX di Google](/public/posts_images/mx_google_bluehost_1.jpg)

 2. Ora la consegna delle email dovrebbe funzionare. Tuttavia, se vuoi cambiare il campo "*From email*", installa il plugin [mail from](http://wordpress.org/extend/plugins/mail-from/) e configuralo così:
     - Sender Name -> YourName
     - User Name -> info
     - Domain Name -> myprivatedomain.com

    ![Pagina Mail From Options del plugin Mail From di WordPress](/public/posts_images/wp_mail_from_plugin.jpg)

Tutto qui! Ora prova a scrivere un commento e guarda la tua casella di posta.

**Aggiornamento 2013/11/02:**
Come ha evidenziato Amanda nei commenti qui sotto, è anche necessario aggiungere un account per ogni indirizzo configurato in Google Apps. Quindi vai su *cPanel di Bluehost > Email Accounts* e aggiungi un account per ogni indirizzo. Aggiungere gli indirizzi agli account Bluehost, anche se lì non funzioneranno davvero, sembra renderli *attendibili* e ti permette di inviare con quegli indirizzi.
