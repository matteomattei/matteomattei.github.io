---
title: Speed-up your virtual machine created with VMware Player
seoTitle: Speed up a VMware Player virtual machine
description: Speed up a slow VMware Player virtual machine by adding a few memory options to its .vmx file, such as MemTrimRate and mainMem.useNamedFile.
date: '2012-03-20'
url: /speed-up-your-virtual-machine-created-with-vmware-player/
slug: speed-up-your-virtual-machine-created-with-vmware-player
topic: linux
topics:
- linux
tags:
- virtualization
- tricks
- vmware
---
![VMware logo](/public/posts_images/vmware_logo.jpg)

If your virtual machine created with VMware Player becomes very slow and takes a long time to complete some operations it's time to improve its performance!
Close your VM and open the `*.vmx` file with a text editor. Then add at the end of the file the following lines:

```
mainMem.useNamedFile = "FALSE"
sched.mem.pshare.enable = "FALSE"
MemTrimRate = 0
MemAllowAutoScaleDown = "FALSE"
prefvmx.useRecommendedLockedMemSize = "TRUE"
prefvmx.minVmMemPct = "100"
```

Make sure to not duplicate the keywords (in case you already have some lines set) otherwise the VM will not start. The above lines totally reserve the memory requested by the VM to the guest system and avoid continuously asking the host (and so to the swap file) for new memory chunks.

Try it yourself and give me feedback!
