---
title: Come ridurre le dimensioni delle immagini di backup di Raspberry Pi
seoTitle: Ridurre le immagini di backup del Raspberry Pi
description: Uno script bash che riduce il backup della SD del Raspberry Pi fatto con dd, usando losetup, resize2fs, parted e truncate per portarlo al minimo.
date: '2016-09-13'
url: /it/how-to-shrink-raspberry-pi-backup-images/
slug: how-to-shrink-raspberry-pi-backup-images
topic: linux
topics:
- linux
tags:
- raspberry
- backup
---

Quando faccio il backup della SD card del mio Raspberry Pi, un problema che ho sempre avuto è lo spazio di archiviazione che mi serve: con il comando *dd* l'immagine di backup risultante ha esattamente le dimensioni dell'intera SD card e, con schede di memoria da 32GB o più, lo spazio sul mio PC finirebbe molto presto.

Per questo ho scritto un piccolo script che prende l'immagine *grande*, la ridimensiona al minimo e la comprime con gzip.

Per completezza, questo è il comando che uso per creare l'immagine della SD card:

```
sudo dd if=/dev/mmcblk0 of=/path/to/image.img bs=1M
```

Ora puoi usare il seguente script per ridurre l'immagine:

```
sudo ./raspberrypi_image_resize.sh /path/to/image.img
```

```bash
#!/bin/bash
#
# Copyright 2016 - Matteo Mattei <matteo.mattei@gmail.com>
# This script is intended to be used to shrink raspberry pi images
# created with dd client command.

# Check if you are root
if [ ! $(id -u) -eq 0 ]; then
    echo "ERROR: This program must run as root"
    exit 1
fi

IMG=${1}
# Check if the file exists
if [ ! -f ${IMG} ]; then
    echo "ERROR: File ${IMG} does not exist"
    exit 1
fi

if [ -z "$(which parted 2> /dev/null)" ]; then
    echo "ERROR: parted command not found - please install it and retry"
    exit 1
fi
if [ -z "$(which losetup 2> /dev/null)" ]; then
    echo "ERROR: losetup command not found - please install it and retry"
    exit 1
fi
if [ -z "$(which resize2fs 2> /dev/null)" ]; then
    echo "ERROR: resize2fs command not found - please install it and retry"
    exit 1
fi
if [ -z "$(which truncate 2> /dev/null)" ]; then
    echo "ERROR: truncate command not found - please install it and retry"
    exit 1
fi
if [ -z "$(which gzip 2> /dev/null)" ]; then
    echo "ERROR: gzip command not found - please install it and retry"
    exit 1
fi
INFO=$(parted -m ${IMG} unit B print | grep ext4)

NUM=$(echo ${INFO} | awk -F':' '{print $1}')
START=$(echo ${INFO} | awk -F':' '{print $2}')
OLD=$(echo ${INFO} | awk -F':' '{print $3}')
DUMMY=$(echo ${INFO} | awk -F':' '{print $4}')

START=${START::-1}
OLD=${OLD::-1}

LOOPBACK=$(losetup -f --show -o $START $IMG)
e2fsck -p -f ${LOOPBACK}
if [ ! ${?} -eq 0 ]; then
    echo "ERROR: filesystem seems corrupted"
    losetup -d ${LOOPBACK}
    exit 1
fi

INFO=$(resize2fs -P ${LOOPBACK} 2>&1)
SIZE=$(echo ${INFO} | awk -F': ' '{print $2}')
SIZE=$((${SIZE} + 1024))

resize2fs -p ${LOOPBACK} ${SIZE}

losetup -d ${LOOPBACK}
SIZE=$(( ${SIZE} * 4096 + ${START} ))

parted ${IMG} rm ${NUM}
parted -s ${IMG} unit B mkpart primary ${START} ${SIZE}

SIZE=$(( ${SIZE} + 58720257 ))
truncate -s ${SIZE} ${IMG}

gzip -9 ${IMG}
```

Il processo richiede un po' di tempo e alla fine troverai che la dimensione dell'immagine compressa è drasticamente ridotta. Questo è un esempio con una SD card da 8GB prima e dopo la compressione:

```
-rw-r--r-- 1 matteo matteo 8026849280 Sep 10 15:45 image.img
-rw-r--r-- 1 matteo matteo  468097056 Sep 12 12:57 image.img.gz
```

Quindi da un file da 8GB abbiamo ottenuto un file da 460MB.