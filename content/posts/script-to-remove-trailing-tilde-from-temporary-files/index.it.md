---
title: Script per rimuovere la tilde (~) finale dai file temporanei
seoTitle: Script bash per rimuovere i file temporanei con la tilde (~)
description: Un piccolo script bash che cancella i file di backup con la tilde (~) finale lasciati da Kate e da altri editor in una cartella e nelle sue sottocartelle.
date: '2008-05-05'
url: /it/script-to-remove-trailing-tilde-from-temporary-files/
slug: script-to-remove-trailing-tilde-from-temporary-files
topic: linux
topics:
- linux
tags:
- bash
- linux
- tricks
---
Usando kate o editor di testo simili, i file temporanei che vengono salvati hanno una fastidiosa tilde finale che personalmente considero inutile. Sono abituato a stare attento quando modifico un file, quindi non mi servono i *backup*. Per questo motivo ho sviluppato questo mini script in bash per rimuovere i file temporanei da una cartella.

    #!/bin/bash
    rm `find $1 | grep "~$"`

Ho chiamato il file qui sopra **rmm** e l'ho messo nella cartella /usr/bin/.
Per usarlo, posizionati nella cartella in cui hai file con la tilde finale ed eseguilo:  

    $ rmm .

Oppure passa direttamente la cartella come primo argomento:

    $ rmm /home/matteo/src

Questo script è banale e ovviamente può essere migliorato. Se vuoi contribuire, aggiungerò volentieri i tuoi miglioramenti.
