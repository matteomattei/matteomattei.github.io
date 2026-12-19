---
title: Condividere la connessione internet con la LAN, proteggere tutto con un firewall e configurare un server DHCP su Linux
seoTitle: "Condividere internet con la LAN: Shorewall e DHCP su Linux"
description: "Condividi la connessione internet con la LAN su Linux: un firewall Shorewall con due interfacce e masquerading, più dnsmasq come server DHCP."
date: '2016-02-22'
url: /it/share-internet-connection-to-the-lan-with-dhcp-server/
slug: share-internet-connection-to-the-lan-with-dhcp-server
topic: linux
topics:
- linux
tags:
- server
- networking
- firewall
- shorewall
- dnsmasq
---


Ho un router con un indirizzo IP pubblico statico fornito dall'ISP e devo condividere l'accesso a internet con tutti i PC della LAN. Per farlo mi serve un server con due interfacce Ethernet (eth0 ed eth1) che faccia da firewall e da server DHCP. Quel server verrà usato anche come web server per pubblicare dei contenuti nella LAN e su internet.

La mia configurazione è questa:

- **eth0** con **indirizzo IP pubblico statico** fornito dall'ISP.
- **eth1** con **indirizzo IP privato statico** assegnato da me e collegata a uno switch.

Installa Shorewall:

```
apt-get install shorewall
```

Parti dalla configurazione di esempio di Shorewall con due interfacce:

```
cd /usr/share/doc/shorewall/examples/two-interfaces/
cp interfaces /etc/shorewall/
cp masq /etc/shorewall/
cp policy /etc/shorewall/
cp rules /etc/shorewall/
cp zones /etc/shorewall/
cp stoppedrules /etc/shorewall/
```

Ora configura */etc/network/interfaces* (io uso Debian Jessie):

```
auto lo
iface lo inet loopback

auto eth0
iface eth0 inet static
address xxx.xxx.xxx.xxx
netmask yyy.yyy.yyy.yyy
gateway zzz.zzz.zzz.zzz

auto eth1
iface eth1 inet static
address 192.168.0.1
netmask 255.255.255.0
```

dove:

- **xxx.xxx.xxx.xxx** è l'indirizzo IP pubblico fornito dall'ISP
- **yyy.yyy.yyy.yyy** è la netmask fornita dall'ISP
- **zzz.zzz.zzz.zzz** è il gateway fornito dall'ISP

E */etc/resolv.conf*:

```
# Google DNS
nameserver 8.8.8.8
nameserver 8.8.4.4
```

Ora configura Shorewall perché faccia da firewall e condivida la connessione internet con tutti i dispositivi della LAN.

File: `/etc/shorewall/interfaces`

```
#ZONE   INTERFACE       OPTIONS
net     eth0            dhcp,tcpflags,nosmurfs,routefilter,logmartians,sourceroute=0
loc     eth1            dhcp,tcpflags,nosmurfs,routefilter,logmartians
```

File: `/etc/shorewall/zones`

```
#ZONE   TYPE    OPTIONS                 IN                      OUT
#                                       OPTIONS                 OPTIONS
fw      firewall
net     ipv4
loc     ipv4
```

File: `/etc/shorewall/policy`

```
#SOURCE         DEST            POLICY          LOG LEVEL       LIMIT:BURST

$FW             net             ACCEPT
$FW             loc             ACCEPT
loc             net             ACCEPT
net             all             DROP            info
# THE FOLLOWING POLICY MUST BE LAST
all             all             REJECT          info
```

File: `/etc/shorewall/rules`

```
?SECTION ALL
?SECTION ESTABLISHED
?SECTION RELATED
?SECTION INVALID
?SECTION UNTRACKED
?SECTION NEW

#       Don't allow connection pickup from the net
#
Invalid(DROP)   net             all             tcp
#
#       Accept DNS connections from the firewall to the network
#
DNS(ACCEPT)     $FW             net
DNS(ACCEPT)     loc             $FW
#
#       Accept SSH connections from the local network for administration
#
SSH(ACCEPT)     loc             $FW
#
#       Allow Ping from the local network
#
Ping(ACCEPT)    loc             $FW

#
# Drop Ping from the "bad" net zone.. and prevent your log from being flooded..
#

Ping(DROP)      net             $FW

ACCEPT          $FW             loc             icmp
ACCEPT          $FW             net             icmp
#

# custom rules
SSH(ACCEPT)     net             $FW
Web(ACCEPT)     net             $FW
Web(ACCEPT)     loc             $FW

# DNAT rules (useful for natting a service on a device)
# this rule opens port 8080 from internet to port 80 of 192.168.0.2 in TCP
#DNAT            net             loc:192.168.0.2:80     tcp     8080
```

La configurazione qui sopra permette le connessioni SSH sia dalla rete locale sia da remoto, oltre all'accesso web.

File: `/etc/shorewall/masq`

```
#INTERFACE:DEST         SOURCE          ADDRESS         PROTO   PORT(S) IPSEC   MARK    USER/   SWITCH  ORIGINAL
#                                                                                       GROUP           DEST
eth0                    eth1
```

File: `/etc/shorewall/stoppedrules`

```
#ACTION         SOURCE          DEST            PROTO   DEST            SOURCE
#                                                       PORT(S)         PORT(S)
ACCEPT          eth1            -
ACCEPT          -               eth1
```

Ora modifica `/etc/shorewall/shorewall.conf` e imposta:

```
STARTUP_ENABLED=Yes
IP_FORWARDING=On
```

In particolare, l'ultima riga è necessaria per condividere la connessione internet con la LAN.
Ora modifica `/etc/default/shorewall` e imposta:

```
startup=1
```

Ora avvia Shorewall:

```
/etc/init.d/shorewall start
```

Ora prova a configurare un PC della LAN con un indirizzo IP statico, per esempio:

```
address: 192.168.0.200
netmask: 255.255.255.0
gateway: 192.168.0.1
```

Perfetto, il PC dovrebbe riuscire ad accedere a internet!
Ma dobbiamo fare ancora un passo, perché non vogliamo assegnare un indirizzo IP statico a ogni PC (o dispositivo) della LAN. Quindi dobbiamo installare un server DHCP.

```
apt-get install dnsmasq
```

Ora fai un backup della configurazione di default di dnsmasq e crea un nuovo `/etc/dnsmasq.conf` con qualcosa di simile a questo:

```
interface=eth1
dhcp-range=192.168.0.50,192.168.0.150,12h
dhcp-host=60:E3:27:8D:88:64,accesspoint,192.168.0.10
dhcp-host=F8:32:E5:84:3A:1F,pc1,192.168.0.11
dhcp-host=F8:32:E5:84:2D:71,pc2,192.168.0.12
dhcp-host=F8:32:E5:84:2D:B6,pc3,192.168.0.13
```

La prima riga specifica l'**interface** su cui gira il server DHCP (eth1 nel mio caso).
La seconda riga (**dhcp-range**) è l'intervallo di indirizzi IP che il server DHCP fornirà, con un lease di 12 ore. In questo caso dall'indirizzo 192.168.0.50 all'indirizzo 192.168.0.150.
Tutte le altre righe servono a definire i dispositivi con IP statico. La sintassi è:

`dhcp-host=DEVICE_MAC_ADDRESS,DEVICE_NAME,DEVICE_IP`

Oltre al DHCP e al caching DNS, dnsmasq offre anche un'altra funzione interessante: ogni voce che imposti in */etc/hosts* sul server viene inoltrata automaticamente a tutti i dispositivi della LAN. Questo significa che se vogliamo impostare un nome semplice per raggiungere il web server dalla LAN, basta modificare /etc/hosts e aggiungere il nome del server:

```
127.0.0.1       localhost
192.168.0.1     myserver
```

Questo permette a tutti i dispositivi della LAN di raggiungere il server usando `myserver`.

Ora riavvia dnsmasq:

```
/etc/init.d/dnsmasq restart
```

Per elencare tutti i dispositivi che hanno ricevuto un nuovo indirizzo IP, il file da guardare è `/var/lib/misc/dnsmasq.leases`

Risorse:
-----------------
- [Documentazione ufficiale di Shorewall](http://shorewall.net/two-interface.htm)
- [Guida a dnsmasq](https://wiki.archlinux.org/index.php/Dnsmasq)
