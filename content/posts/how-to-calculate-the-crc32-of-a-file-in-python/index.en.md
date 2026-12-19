---
title: How to calculate the crc32 of a file in Python
description: "Calculate the CRC32 checksum of a file in Python with binascii.crc32: a short function that takes the file path and returns the value."
date: '2013-03-21'
url: /how-to-calculate-the-crc32-of-a-file-in-python/
slug: how-to-calculate-the-crc32-of-a-file-in-python
topic: programming
topics:
- programming
tags:
- python
- algorithms
---
Calculating the crc32 of a file in Python is very simple but I often forget how to do it. For this reason I put this snippet here:

```python
#!/usr/bin/env python

import binascii

def CRC32_from_file(filename):
    buf = open(filename,'rb').read()
    buf = (binascii.crc32(buf) & 0xFFFFFFFF)
    return "%08X" % buf
```

You can simply call the *CRC32_from_file()* function passing a file with its full path as argument.
