---
title: Montare una share NFS con VirtualBox in NAT
description: Montare una share NFS su VirtualBox con l'interfaccia Ethernet in NAT può essere un'impresa. Questo articolo spiega come fare.
date: '2015-05-07'
url: /it/nfs-mount-under-nat-on-virtualbox/
slug: nfs-mount-under-nat-on-virtualbox
topic: linux
topics:
- linux
tags:
- nfs
- virtualbox
- nat
---
Uso Ubuntu 14.04 (ma vale anche per altre distribuzioni Linux) in esecuzione sotto VirtualBox. La mia interfaccia di rete è impostata su **NAT** e uso NFS versione 4 (NFSv4).

Ogni volta che provo a montare una share remota ottengo sempre il seguente errore:

```
matteo@vm:~$ sudo mount -t nfs xxx.xxx.xxx.xxx:/opt/share /mnt/remote
mount.nfs: access denied by server while mounting xxx.xxx.xxx.xxx:/opt/share
```

E nel log del kernel (dmesg) vedo questo:

```
[ 1351.443078] RPC: server xxx.xxx.xxx.xxx requires stronger authentication.
```

Il problema è che il client NFS sta cercando di usare il protocollo UDP per accedere all'host remoto. Puoi verificarlo catturando il traffico di rete con Wireshark (o tcpdump).
In questo caso basta forzare l'uso del protocollo TCP quando monti la share:

```
matteo@vm:~$ sudo mount -t nfs xxx.xxx.xxx.xxx:/opt/share /mnt/remote -o proto=tcp
matteo@vm:~$
```

Un'altra opzione è cambiare la scheda di rete in VirtualBox da **NAT** a **BRIDGE**.

Per il momento è tutto.
