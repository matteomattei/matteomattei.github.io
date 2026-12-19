---
title: Ridurre una partizione Ext4 su VMware Player
description: VMware Tools non riesce a ridurre una partizione root ext4. Riempi lo spazio libero di zeri con dd, poi riduci il vmdk con vmware-vdiskmanager.
date: '2011-06-10'
url: /it/shrink-ext4-partition-on-wmware-player/
slug: shrink-ext4-partition-on-wmware-player
topic: linux
topics:
- linux
tags:
- linux
- vmware
---
![Logo VMware](/public/posts_images/vmware_logo.jpg)
Qualche giorno fa ho passato un po' di tempo a cercare di ridurre la mia appliance Ubuntu 11.04, con la partizione root formattata con il file system *EXT4*.

Il problema principale è che gli attuali VMware tools (8.4.6, build-385536) non supportano la riduzione di ext4. Se esegui ```sudo vmware-toolbox```, la tua partizione root è formattata in ext4 e provi a eseguire lo shrink, può comparire un messaggio di errore come il seguente.

![Scheda Shrink di VMware Tools con l'errore: Please select a partition](/public/posts_images/vmware_shrink_error.jpg)

Comunque c'è un trucco per ridurre la dimensione finale del *vmdk*.
Esegui questo comando in una shell dentro il sistema guest:

```
sudo dd if=/dev/zero of=/zero.raw bs=20480
rm -f /zero.raw
```

Poi spegni l'immagine virtuale e scarica il tool **vdiskmanager** dal [sito di VMware](http://communities.vmware.com/community/vmtn/developer/forums/vddk).

Ora esegui *vmware-vdiskmanager* con il parametro *-k*:

```
vmware-diskmanager -k /path/to/image.vmdk
```

Questa operazione richiede un po' di tempo, ma alla fine otterrai un file immagine vmdk decisamente più piccolo.
