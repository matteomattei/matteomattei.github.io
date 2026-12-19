---
title: Velocizzare una macchina virtuale creata con VMware Player
seoTitle: Velocizzare una macchina virtuale VMware Player
description: Velocizza una macchina virtuale VMware Player lenta aggiungendo alcune opzioni di memoria al file .vmx, come MemTrimRate e mainMem.useNamedFile.
date: '2012-03-20'
url: /it/speed-up-your-virtual-machine-created-with-vmware-player/
slug: speed-up-your-virtual-machine-created-with-vmware-player
topic: linux
topics:
- linux
tags:
- virtualization
- tricks
- vmware
---
![logo VMware](/public/posts_images/vmware_logo.jpg)

Se la tua macchina virtuale creata con VMware Player diventa molto lenta e impiega molto tempo a completare alcune operazioni, è ora di migliorarne le prestazioni!
Chiudi la VM e apri il file `*.vmx` con un editor di testo. Poi aggiungi in fondo al file le righe seguenti:

```
mainMem.useNamedFile = "FALSE"
sched.mem.pshare.enable = "FALSE"
MemTrimRate = 0
MemAllowAutoScaleDown = "FALSE"
prefvmx.useRecommendedLockedMemSize = "TRUE"
prefvmx.minVmMemPct = "100"
```

Assicurati di non duplicare le chiavi (nel caso tu abbia già alcune righe impostate), altrimenti la VM non partirà. Le righe qui sopra riservano completamente al sistema guest la memoria richiesta dalla VM ed evitano di chiedere in continuazione all'host (e quindi al file di swap) nuovi blocchi di memoria.

Provalo e fammi sapere com'è andata!
