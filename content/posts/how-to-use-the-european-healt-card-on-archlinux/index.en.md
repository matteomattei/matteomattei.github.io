---
title: How to use the European Health Card on Archlinux
description: Use the Italian electronic health card on Arch Linux with a bit4id smart card reader, pcsc-lite and Firefox to access your region's online services.
date: '2011-01-08'
url: /how-to-use-the-european-healt-card-on-archlinux/
slug: how-to-use-the-european-healt-card-on-archlinux
topic: linux
topics:
- linux
tags:
- linux
- archlinux
- usb
---
For some months now the regions have been sending the new electronic health card to people's homes. These cards are featured with a **microchip**. The purpose of these cards is the same as the previous ones, with the addition of the possibility to be read by a smart card reader and to store, if you want, your *electronic health records*.

This lets you enter your region's website and see all the medicines you have taken, your hospital stays etc...

So let's start! In this article I will show you how to use this card with the card-reader provided by the Hospital URP with Archlinux and more in general with Linux.

For those who do not have the reader, I suggest buying the **miniLector bit4id** directly from the URP of the hospital in your area, because its price is fixed (in Italy) at 4.20 Euros instead of the fifteen/twenty Euros it is sold for elsewhere.

The first thing to do is to connect the bit4id reader to a free USB port of your pc and type **lsusb** in a terminal. You should obtain a line like this:

```
Bus 001 Device 003: ID 072f:90cc Advanced Card Systems, Ltd ACR38 SmartCard Reader
```
Now install the needed packages:

```
pacman -Sy ccid pcsclite pcsc-tools pcsc-perl
yaourt -Sy --aur libminilector38u-bit4id libasecnsp11
```

As root, run *pcsc_scan*; you should obtain a similar output:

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

At this point you have to configure Firefox for authentication. Proceed in this way:

 1. Make sure the card reader is connected to the PC and the card is inserted
 2. Run Firefox and select *Edit -> Preferences -> Advanced -> Encryption -> Security Devices*
 3. Click on *Load* button and enter *EuropeanHealtCard* as description and */usr/lib/libaseCnsP11.so* as path.
 4. To verify that everything works correctly, try to open the link https://servizi.arubapec.it/crtest/showcert.php and enter your PIN.

If the authentication is passed, you should see a welcome message.

Now you only need to access your electronic health records from your region website using your PIN provided during the card activation.

For a guide on configuring the European Health Card with Ubuntu take a look at Andrea Grandi's [blog](http://www.andreagrandi.it/2010/11/11/utilizzare-la-carta-sanitaria-europea-su-ubuntu-linux/).

For more information on Linux and the European Health Card, look at [Regione Toscana](http://www.regione.toscana.it/web/guest/guida_linux) website.
