---
title: openSUSE 10.3 CD and DVD with a faulty installer? Reinstall the bootloader!
seoTitle: "openSUSE 10.3 faulty installer: reinstall GRUB bootloader"
description: openSUSE 10.3 installed from CD or DVD does not boot and says Operative System not present? Reinstall the GRUB bootloader from the grub shell.
date: '2008-06-25'
url: /opensuse-10-3-cd-and-dvd-with-fault-installer-reinstall-the-bootloade/
slug: opensuse-10-3-cd-and-dvd-with-fault-installer-reinstall-the-bootloade
topic: linux
topics:
- linux
tags:
- linux
- grub
- opensuse
---
Today I tested the new openSUSE 10.3 with KDE, both the CD and the DVD version, on an old Packard Bell Desk Pro. After a long wait during installation, at the automatic reboot I got a classic black screen with the message "*Operative System not present*". After a fruitless search on the net for some information, I thought that the installer had failed to install the bootloader, so I tried to do it manually. Here are all the steps I followed:

 - Boot the openSUSE installation CD/DVD and enter **Recovery** mode
 - Run grub and enter its own shell
 - From here run these commands:

```
grub> root (hd0,1)
grub> setup (hd0)
grub> quit
```
    
Where:  
 - **hd0,1 => sda2**  
 - **hd0 => sda**

Restart the system and magically the installation will go on.
