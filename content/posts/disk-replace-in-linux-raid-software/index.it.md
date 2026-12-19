---
title: Sostituire un disco in un RAID software su Linux
description: "Sostituisci un disco guasto in un RAID software Linux con mdadm: segnalo come failed, rimuovilo, copia le partizioni con sfdisk e ricostruisci l'array."
date: '2010-12-28'
url: /it/disk-replace-in-linux-raid-software/
slug: disk-replace-in-linux-raid-software
topic: linux
topics:
- linux
tags:
- bash
- linux
- raid
---
A volte capita che, dopo molto tempo di utilizzo, un disco si danneggi e inizi a dare qualche problema... Cosa succede quando il disco fa parte di un RAID software? Se il disco in difficoltà è uno solo, i dati sono al sicuro, ma devi sostituirlo il prima possibile per evitare brutte sorprese! So che cambiare un disco in un RAID software è sempre molto frustrante.

Comunque, quando un disco in RAID 5 o in RAID 1 deve essere sostituito, devi seguire questi passi:

 1.  Guarda */proc/mdstat*: se è tutto ok (cioè devi sostituire un disco che contiene dei settori danneggiati ma il RAID è ancora integro) segna la partizione difettosa come failed (sdb1 nel mio caso), altrimenti continua dal punto 2:

    ```mdadm --manage /dev/md0 --fail /dev/sdb1```

 2.  Rimuovi quella partizione dall'array RAID:
    ```mdadm --manage /dev/md0 --remove /dev/sdb1```

 3.  Spegni il PC, sostituisci il disco e riaccendi il PC.
 4.  A questo punto, se digiti ```cat /proc/mdstat``` dovresti vedere **[U_U]**. 
 5. Copia ora la tabella delle partizioni da un disco funzionante (sda) al disco appena inserito (sdb):
    ```sfdisk -d /dev/sda | sfdisk /dev/sdb```
 6. Aggiungi la nuova partizione all'array:
    ```mdadm --manage /dev/md0 --add /dev/sdb1```
 7. Fatto!
    
Quando hai finito, digita
```
cat /proc/mdstat
```
e attendi la ricostruzione dell'array.

Alla fine del processo (che può durare anche alcune ore, a seconda della dimensione della partizione) dovresti avere tutte "U" (**[UUU]**).
