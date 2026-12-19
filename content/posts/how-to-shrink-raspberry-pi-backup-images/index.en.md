---
title: How to shrink Raspberry Pi backup images
seoTitle: How to shrink Raspberry Pi backup images
description: A bash script that shrinks a Raspberry Pi SD card backup made with dd, using losetup, resize2fs, parted and truncate to cut the image to its minimum.
date: '2016-09-13'
url: /how-to-shrink-raspberry-pi-backup-images/
slug: how-to-shrink-raspberry-pi-backup-images
topic: linux
topics:
- linux
tags:
- raspberry
- backup
---

When I back up my Raspberry Pi SD card, one problem I have always faced is how much storage space I have to use: with the *dd* command the resulting backup image is exactly the same size as the whole SD card and, with memory cards of 32GB or more, the storage of my PC would run out pretty soon.

That said, I wrote a little script that takes the *big* image, resizes it to the minimum and compresses it using gzip.

Just for completeness, this is the command I use to create the image of the SD card:

```
sudo dd if=/dev/mmcblk0 of=/path/to/image.img bs=1M
```

Now you can use the following script to shrink the image:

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

The process takes some time and at the end you will find that the size of the compressed image is drastically reduced. This is an example of an 8GB SD card before and after the compression:

```
-rw-r--r-- 1 matteo matteo 8026849280 Sep 10 15:45 image.img
-rw-r--r-- 1 matteo matteo  468097056 Sep 12 12:57 image.img.gz
```

So from an 8GB file, we have obtained a 460MB file.