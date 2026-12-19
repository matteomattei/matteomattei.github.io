---
title: CodeSourcery G++ per ColdFire su openSUSE 10.3 e alcuni problemi durante l'installazione dell'IDE
seoTitle: "CodeSourcery G++ per ColdFire su openSUSE 10.3: problemi IDE"
description: Se hai problemi a usare il compilatore CodeSourcery G++ per ColdFire su openSUSE, questo articolo spiega come risolverli
date: '2008-06-26'
url: /it/codesourcery-g_for-coldfire-on-opensuse-10-3-and-some-problems-during-ide-installation/
slug: codesourcery-g_for-coldfire-on-opensuse-10-3-and-some-problems-during-ide-installation
topic: linux
topics:
- linux
tags:
- embedded
- linux
- opensuse
---
In questi giorni al lavoro stiamo valutando se acquistare un IDE con cross-compiler per ColdFire sviluppato da CodeSourcery G++. L'ambiente di sviluppo è sostanzialmente Eclipse ottimizzato per quel cross-compiler. Durante l'installazione del pacchetto abbiamo scoperto un sacco di problemi, sia con l'installazione dell'IDE sia con la successiva installazione della licenza.

Dal sito ufficiale bisogna scaricare il pacchetto *.bin che contiene tutto il necessario, ma dopo averlo eseguito abbiamo sempre ottenuto questo errore:

```
eclipse.bin: xcb_xlib.c:52: xcb_xlib_unlock: Assertion `c->xlib.lock’ failed
```

Per risolvere il problema è sufficiente inserire questa riga in *~/.bashrc*:

```
export LIBXCB_ALLOW_SLOPPY_LOCK=1
```

e ricaricare il file:

```
source ~/.bashrc
```

Bene, procedi con l'installazione e completala. Alla fine dovrebbe comparire un wizard per la licenza, ma da noi non è mai apparso, forse a causa di qualche problema con il MAC address della nostra macchina virtuale (lavoriamo sotto VMware). Quindi abbiamo preparato un nuovo computer con Linux nativo e lo abbiamo scollegato dalla rete (probabilmente il file della licenza di valutazione viene scaricato direttamente da Internet durante l'installazione), abbiamo aspettato che comparisse il wizard, scaricato a mano la licenza dal sito di CodeSourcery e importata nel wizard stesso.

Solo dopo tutte queste correzioni e questi tentativi siamo finalmente riusciti a lavorare con il nuovo ambiente di sviluppo. Purtroppo, usandolo abbiamo scoperto che a volte Eclipse va in crash senza motivo apparente e non abbiamo ancora capito perché.
