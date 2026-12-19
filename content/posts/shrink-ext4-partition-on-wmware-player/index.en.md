---
title: Shrink Ext4 partition on VMware player
description: VMware Tools cannot shrink an ext4 root partition. Fill the free space with zeros using dd, then shrink the vmdk with vmware-vdiskmanager.
date: '2011-06-10'
url: /shrink-ext4-partition-on-wmware-player/
slug: shrink-ext4-partition-on-wmware-player
topic: linux
topics:
- linux
tags:
- linux
- vmware
---
![VMware logo](/public/posts_images/vmware_logo.jpg)
A few days ago I spent some time trying to shrink my Ubuntu 11.04 appliance with root partition formatted with *EXT4* filesystem.

The main problem is that the current VMware tools (8.4.6, build-385536) do not support shrinking ext4. If you run ```sudo vmware-toolbox```, your root partition is formatted as ext4 and you try to execute the shrink, an error message like the following could appear.

![VMware Tools Shrink tab showing the error: Please select a partition](/public/posts_images/vmware_shrink_error.jpg)

Anyway there is a trick to reduce the final *vmdk* size.
Run this command within a shell into the guest system:

```
sudo dd if=/dev/zero of=/zero.raw bs=20480
rm -f /zero.raw
```

Then, shut down the virtual image and download the **vdiskmanager** tool from [VMware website](http://communities.vmware.com/community/vmtn/developer/forums/vddk).

Now run the *vmware-vdiskmanager* with the *-k* parameter:

```
vmware-diskmanager -k /path/to/image.vmdk
```

This operation will take a while, but at the end you will get a considerably smaller vmdk image file.
