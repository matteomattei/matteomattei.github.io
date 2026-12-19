---
title: Mount NFS share using VirtualBox under NAT
description: Mounting an NFS share on VirtualBox with the Ethernet interface in NAT can be painful. This article explains how to do it.
date: '2015-05-07'
url: /nfs-mount-under-nat-on-virtualbox/
slug: nfs-mount-under-nat-on-virtualbox
topic: linux
topics:
- linux
tags:
- nfs
- virtualbox
- nat
---
I am using Ubuntu 14.04 (but this is valid for other Linux distributions too) running under VirtualBox. My network interface is set to **NAT** and I am running NFS version 4 (NFSv4).

Every time I try to mount a remote share I always get the following error:

```
matteo@vm:~$ sudo mount -t nfs xxx.xxx.xxx.xxx:/opt/share /mnt/remote
mount.nfs: access denied by server while mounting xxx.xxx.xxx.xxx:/opt/share
```

And in the kernel log (dmesg) I see this:

```
[ 1351.443078] RPC: server xxx.xxx.xxx.xxx requires stronger authentication.
```

The issue here is that the NFS client is trying to use the UDP protocol to access the remote host. You can verify it by capturing the network traffic with Wireshark (or tcpdump).
In this case it is sufficient to force the use of the TCP protocol when you mount the share:

```
matteo@vm:~$ sudo mount -t nfs xxx.xxx.xxx.xxx:/opt/share /mnt/remote -o proto=tcp
matteo@vm:~$
```

Another option is to change your network adapter in VirtualBox from **NAT** to **BRIDGE**.

That's all for the moment.
