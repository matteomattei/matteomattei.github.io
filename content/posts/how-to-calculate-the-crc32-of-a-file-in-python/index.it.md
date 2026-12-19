---
title: Come calcolare il crc32 di un file in Python
description: "Calcola il checksum CRC32 di un file in Python con binascii.crc32: una breve funzione che riceve il percorso del file e restituisce il valore."
date: '2013-03-21'
url: /it/how-to-calculate-the-crc32-of-a-file-in-python/
slug: how-to-calculate-the-crc32-of-a-file-in-python
topic: programming
topics:
- programming
tags:
- python
- algorithms
---
Calcolare il crc32 di un file in Python è molto semplice, ma spesso mi dimentico come si fa. Per questo motivo metto qui questo snippet:

```python
#!/usr/bin/env python

import binascii

def CRC32_from_file(filename):
    buf = open(filename,'rb').read()
    buf = (binascii.crc32(buf) & 0xFFFFFFFF)
    return "%08X" % buf
```

Puoi semplicemente chiamare la funzione *CRC32_from_file()* passandole come argomento un file con il suo percorso completo.
