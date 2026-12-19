---
title: Come registrare uno streaming video
description: "Registra uno streaming video mms:// in un file su Linux da riga di comando con mplayer -dumpstream: un solo comando che lo salva come file AVI."
date: '2008-04-07'
url: /it/how-to-record-video-streaming/
slug: how-to-record-video-streaming
topic: linux
topics:
- linux
tags:
- linux
- multimedia
- mplayer
- streaming
---
Mi capita spesso di vedere bellissimi video in streaming in vari formati, e persone che cercano di scaricarli senza alcun risultato concreto. Voglio condividere con te come catturare questi stream e convertirli in un formato AVI più **usabile**.

Beh... l'unica cosa da fare è aprire una shell su Linux, controllare di avere mplayer installato ed eseguire questo semplice comando:

    $ mplayer "mms://url" -dumpstream -dumpfile video_out.avi

Dove:

 - **mms://url** è l'URL dello stream video.
 - **video_out.avi** è il file di output del video registrato.

Tutto qui.

**Nota:**  
Questo trucco funziona solo con gli stream riproducibili con mplayer. Per siti come YouTube o simili che codificano il video in formato Flash non è possibile.

**Disclaimer:**
*Le licenze di alcuni siti potrebbero non consentire di scaricare i video. Quindi leggi con attenzione la licenza del sito prima di registrare qualsiasi stream.*
