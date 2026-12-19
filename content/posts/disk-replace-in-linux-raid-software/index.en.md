---
title: Disk replace in Linux raid software
description: "Replace a failing disk in a Linux software RAID with mdadm: mark it failed, remove it, copy the partition table with sfdisk and rebuild the array."
date: '2010-12-28'
url: /disk-replace-in-linux-raid-software/
slug: disk-replace-in-linux-raid-software
topic: linux
topics:
- linux
tags:
- bash
- linux
- raid
---
Sometimes it happens that, after a long time of usage, one disk is going to be damaged and starts to give some trouble... What happens when the disk is part of a software RAID? If the failing disk is only one, all data are safe but you have to replace the disk as soon as possible in order to avoid very ugly surprises! I know it is always very frustrating to replace a disk in a software RAID.

However, when a disk in RAID 5 or in RAID 1 should be replaced, you have to follow these steps:

 1.  Take a look at */proc/mdstat*, if everything is ok (e.g. you have to replace a disk that contains some corrupted sectors but the RAID is still intact) mark the bad partition as failed (sdb1 in my case), otherwise continue from step 2:

    ```mdadm --manage /dev/md0 --fail /dev/sdb1```

 2.  Remove that partition from the RAID array:
    ```mdadm --manage /dev/md0 --remove /dev/sdb1```

 3.  Shut down the PC, replace the disk and power on the PC again.
 4.  At this point if you type ```cat /proc/mdstat``` you should see **[U_U]**. 
 5. Copy now the partition table from a working disk (sda) to the newly inserted disk (sdb):
    ```sfdisk -d /dev/sda | sfdisk /dev/sdb```
 6. Add the new partition to the array:
    ```mdadm --manage /dev/md0 --add /dev/sdb1```
 7. Done!
    
When you have finished, type
```
cat /proc/mdstat
```
and wait for the array rebuild.

At the end of the process (that can also take some hours, depending on the size of the partition) you should have all "U" (**[UUU]**).
