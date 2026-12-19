---
title: Come usare la Tessera Sanitaria Europea su Archlinux
description: Usa la Tessera Sanitaria elettronica su Arch Linux con il lettore di smart card bit4id, pcsc-lite e Firefox per accedere ai servizi online della regione.
date: '2011-01-08'
url: /it/how-to-use-the-european-healt-card-on-archlinux/
slug: how-to-use-the-european-healt-card-on-archlinux
topic: linux
topics:
- linux
tags:
- linux
- archlinux
- usb
---
Da qualche mese le regioni stanno spedendo a casa dei cittadini la nuova tessera sanitaria elettronica. Queste tessere sono dotate di un **microchip**. Lo scopo è lo stesso delle precedenti, con in più la possibilità di essere lette da un lettore di smart card e di memorizzare, se vuoi, il tuo *fascicolo sanitario elettronico*.

Questo ti permette di entrare nel sito della tua regione e vedere tutti i farmaci che hai assunto, i tuoi ricoveri ospedalieri ecc...

Cominciamo! In questo articolo ti mostro come usare questa tessera con il lettore fornito dall'URP dell'ospedale, con Archlinux e più in generale con Linux.

Per chi non ha il lettore, consiglio di comprare il **miniLector bit4id** direttamente dall'URP dell'ospedale della tua zona, perché il suo prezzo è fisso (in Italia) a 4,20 Euro invece dei quindici/venti Euro a cui viene venduto altrove.

La prima cosa da fare è collegare il lettore bit4id a una porta USB libera del PC e digitare **lsusb** in un terminale. Dovresti ottenere una riga come questa:

```
Bus 001 Device 003: ID 072f:90cc Advanced Card Systems, Ltd ACR38 SmartCard Reader
```
Ora installa i pacchetti necessari:

```
pacman -Sy ccid pcsclite pcsc-tools pcsc-perl
yaourt -Sy --aur libminilector38u-bit4id libasecnsp11
```

Come root esegui *pcsc_scan*; dovresti ottenere un output simile a questo:

```
[root@barracuda ~]# pcsc_scan
PC/SC device scanner
V 1.4.17 (c) 2001-2009, Ludovic Rousseau <ludovic.rousseau@free.fr>
Compiled with PC/SC lite version: 1.6.4
Scanning present readers...
0: ACS ACR 38U-CCID 00 00
Sat Jan  8 17:45:24 2011
  Reader 0: ACS ACR 38U-CCID 00 00
  Card state: Card inserted
  ATR: 3B DF 18 00 81 31 FE 7D 00 6B 15 0C 01 80 01 01 01 43 4E 53 10 31 80 F9
```

A questo punto devi configurare Firefox per l'autenticazione. Procedi così:

 1. Assicurati che il lettore sia collegato al PC e che la tessera sia inserita
 2. Avvia Firefox e seleziona *Modifica -> Preferenze -> Avanzate -> Crittografia -> Dispositivi di sicurezza*
 3. Clicca sul pulsante *Carica* e inserisci *EuropeanHealtCard* come descrizione e */usr/lib/libaseCnsP11.so* come percorso.
 4. Per verificare che tutto funzioni correttamente, prova ad aprire il link https://servizi.arubapec.it/crtest/showcert.php e inserisci il tuo PIN.

Se l'autenticazione va a buon fine, dovresti vedere un messaggio di benvenuto.

Ora ti basta accedere al tuo fascicolo sanitario elettronico dal sito della tua regione usando il PIN fornito durante l'attivazione della tessera.

Per una guida sulla configurazione della Tessera Sanitaria Europea con Ubuntu dai un'occhiata al [blog](http://www.andreagrandi.it/2010/11/11/utilizzare-la-carta-sanitaria-europea-su-ubuntu-linux/) di Andrea Grandi.

Per maggiori informazioni su Linux e la Tessera Sanitaria Europea guarda il sito di [Regione Toscana](http://www.regione.toscana.it/web/guest/guida_linux).
