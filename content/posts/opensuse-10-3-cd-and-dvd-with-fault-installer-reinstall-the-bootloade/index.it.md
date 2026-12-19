---
title: CD e DVD di openSUSE 10.3 con installer difettoso? Reinstalla il bootloader!
seoTitle: "openSUSE 10.3 con installer difettoso: reinstallare GRUB"
description: openSUSE 10.3 installato da CD o DVD non parte e dice Operative System not present? Reinstalla il bootloader GRUB dalla shell di grub.
date: '2008-06-25'
url: /it/opensuse-10-3-cd-and-dvd-with-fault-installer-reinstall-the-bootloade/
slug: opensuse-10-3-cd-and-dvd-with-fault-installer-reinstall-the-bootloade
topic: linux
topics:
- linux
tags:
- linux
- grub
- opensuse
---
Oggi ho provato la nuova openSUSE 10.3 con KDE, sia in versione CD che DVD, su un vecchio Packard Bell Desk Pro. Dopo una lunga attesa durante l'installazione, al riavvio automatico mi è comparsa la classica schermata nera con il messaggio "*Operative System not present*". Dopo una ricerca inutile in rete per trovare qualche informazione, ho pensato che l'installer non fosse riuscito a installare il bootloader e quindi ho provato a farlo a mano. Ecco tutti i passaggi che ho seguito:

 - Avvia il CD/DVD di installazione di openSUSE ed entra in modalità **Recovery**
 - Esegui grub ed entra nella sua shell
 - Da qui esegui questi comandi:

```
grub> root (hd0,1)
grub> setup (hd0)
grub> quit
```
    
Dove:  
 - **hd0,1 => sda2**  
 - **hd0 => sda**

Riavvia il sistema e, come per magia, l'installazione proseguirà.
