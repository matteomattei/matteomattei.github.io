---
title: Estrarre un'immagine multi-file di u-boot in Python
description: "Estrai con Python le immagini da un'immagine multi-file di u-boot creata con mkimage: formato dell'header, tabella delle dimensioni e padding."
date: '2011-10-25'
url: /it/extract-u-boot-multi-file-image-in-python/
slug: extract-u-boot-multi-file-image-in-python
topic: programming
topics:
- programming
tags:
- embedded
- linux
- python
---
Questo semplice pezzo di codice mostra come estrarre/decomprimere con Python un'immagine multi-file di u-boot creata con *mkimage*. Il formato dell'immagine è molto semplice:

```
64 bytes of image header.
4 bytes for the size of first image.
4 bytes for the size of second image.
...
4 bytes of zeros for termination.
image1.
image2.
...
```

Ricorda anche che ogni immagine è allineata (padding) a 4 byte.

```python
#!/usr/bin/env python

import sys

def toNumber(buf):
    """ Convert string in number """
    size = 0
    for b in buf: size=size*256+ord(b)
    return size

if len(sys.argv)!=2:
    sys.stdout.write('Usage %s uboot_image_file\n' % sys.argv[0])
    sys.exit(1)

f = open(sys.argv[1],'rb')
f.seek(64) # skip image header

parts = []

# get file size of all images
while True:
    buf = f.read(4)
    size = toNumber(buf)
    if size==0: break
    parts.append(size)

i = 0
for size in parts:
    pattern = 'file%d.img' % i
    p = open(pattern, 'wb')
    buf = f.read(size)
    p.write(buf)
    p.close()
    if size%4 != 0:
        # 4 byte padding
        f.read(4-(size%4))
    i+=1

f.close()
```
