---
title: Come risolvere la distorsione audio di Skype su Ubuntu 13.04 e versioni precedenti
seoTitle: Audio distorto di Skype su Ubuntu 13.04 e precedenti
description: Risolvi l'audio distorto e gracchiante di Skype su Ubuntu 13.04 e precedenti cambiando una riga di /etc/pulse/default.pa (PulseAudio) e riavviando.
date: '2013-07-07'
url: /it/how-to-resolve-the-audio-distortion-in-skype-on-ubuntu-13-04-and-previous-versions/
slug: how-to-resolve-the-audio-distortion-in-skype-on-ubuntu-13-04-and-previous-versions
topic: linux
topics:
- linux
tags:
- audio
- skype
- ubuntu
---
Se hai problemi con l'audio di Skype su Ubuntu (distorsione, gracchiamenti, rumore...) il modo più semplice per risolverli è modificare il file */etc/pulse/default.pa*, cambiare una riga e riavviare il sistema.

Da:
```
load-module module-udev-detect use_ucm=0
```

A:
```
load-module module-udev-detect use_ucm=0 tsched=0
```

Per semplicità puoi eseguire il comando seguente, che fa tutto il lavoro:

```
sudo sed -i "{s/^load-module module-udev-detect use_ucm=0$/load-module module-udev-detect use_ucm=0 tsched=0/g}" /etc/pulse/default.pa
```

Ora riavvia il sistema e l'audio di Skype dovrebbe funzionare bene!
