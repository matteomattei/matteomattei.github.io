---
title: Come creare eseguibili autonomi in Python
description: "Trasforma uno script Python 3 in un eseguibile autonomo con PyInstaller e la compressione UPX: un unico file che gira senza Python installato."
date: '2015-12-09'
url: /it/create-self-contained-executables-in-python/
slug: create-self-contained-executables-in-python
topic: programming
topics:
- programming
tags:
- python
---
Questa è una guida velocissima su come creare eseguibili Python autonomi (per tutte le piattaforme). Prima di tutto installa [PyInstaller](http://www.pyinstaller.org) (io uso **pip3** perché lavoro con Python 3.x):

```
sudo pip3 install pyinstaller
```

Ora installa **upx** per una compressione migliore:

```
sudo apt-get install upx
```

Ora sei pronto a creare il tuo eseguibile autonomo:

```
pyinstaller \
    --onefile \
    --noconfirm \
    --noconsole \
    --clean \
    --log-level=WARN \
    --key=MySuperSecretPassword \
    --strip \
    myscript.py
```

L'eseguibile risultante sarà messo nella cartella *dist* e si chiamerà *myscript*.
Ecco cosa fa ciascun parametro:

 - ``--onefile`` permette di creare un unico binario autonomo.
 - ``--noconfirm`` sostituisce la cartella di output senza chiedere conferma.
 -  ``--noconsole`` va usato nelle applicazioni GUI senza console. Altrimenti va usato ``--console``.
 - ``--clean`` pulisce la cache di PyInstaller e rimuove i file temporanei.
 - ``--log-level=WARN`` mostra solo avvisi ed errori durante la build.
 - ``--key=yourkey`` usa la chiave indicata per cifrare il bytecode Python (sì, è sicuro!).
 - ``--strip`` rimuove le informazioni di debug dall'eseguibile e dalle librerie condivise.

Per Windows, se vuoi aggiungere anche l'icona al file exe risultante, puoi aggiungere questo parametro:

```
--icon-file=myapplication.ico
```

L'applicazione va ricompilata solo una volta per ogni piattaforma per cui vuoi rilasciarla. So che il binario risultante sarà un po' pesante (~24MB per un'applicazione GUI PySide su Linux), ma bisogna considerare che contiene l'interprete stesso e tutte le librerie necessarie!!!
