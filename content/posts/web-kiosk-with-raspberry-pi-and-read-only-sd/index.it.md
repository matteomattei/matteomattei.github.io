---
title: Come costruire un web kiosk con Raspberry Pi e rendere la SD di sola lettura
seoTitle: Web kiosk con Raspberry Pi e SD in sola lettura
description: "Costruisci un web kiosk con un Raspberry Pi 1 o 2 e Raspbian Lite: X11, il window manager Matchbox e Midori a schermo intero, con la SD in sola lettura."
date: '2016-02-16'
url: /it/web-kiosk-with-raspberry-pi-and-read-only-sd/
slug: web-kiosk-with-raspberry-pi-and-read-only-sd
topic: linux
topics:
- linux
tags:
- kiosk
- raspberry
---
Scarica l'ultima distribuzione Raspbian Lite (Jessie nel mio caso) dal [sito ufficiale di Raspberry](https://downloads.raspberrypi.org/raspbian_lite_latest).

Poi decomprimi il file e scrivi l'immagine sulla scheda SD:

```
sudo dd if=2016-02-09-raspbian-jessie-lite.img of=/dev/mmcblk0 bs=1M
```

Accendi l'RPi2 (o RPi1) con la scheda SD inserita e fai il login:

user: **pi**
password: **raspberry**

Ora configura la rete (IP statico via cavo nel mio caso) modificando */etc/dhcpcd.conf* e aggiungendo le seguenti righe in fondo:

```
# my custom static settings
interface eth0
static ip_address=192.168.1.130/24
static routers=192.168.1.254
static domain_name_servers=192.168.1.254
```

Configura il kiosk
-------------------

Esegui **raspi-config** per personalizzare alcune impostazioni:

```
sudo raspi-config
```

In particolare,

- Imposta la localizzazione (tastiera e locale di sistema)
- Abilita SSH
- Espandi la partizione root
- Imposta il login automatico su console (B2)

Alla fine riavvia il tuo Raspberry Pi in modo che la nuova dimensione del file system abbia effetto.

Fai di nuovo il login, aggiorna il sistema e installa tutto il software necessario:

```
sudo apt-get update
sudo apt-get dist-upgrade
sudo apt-get install midori matchbox-window-manager xserver-xorg x11-xserver-utils unclutter xinit
```

Ora aggiungi il gruppo **tty** all'utente **pi**, perché *pi* deve gestire i device /dev/ttyX, e sistema i permessi di conseguenza a ogni avvio del sistema:

```
gpasswd -a pi tty
sed -i '/^exit 0/c\chmod g+rw /dev/tty?\nexit 0' /etc/rc.local
```

Ora crea uno script di avvio:

```vi /home/pi/startkiosk.sh```

```
#!/bin/bash

# disable DPMS (Energy Star) features.
xset -dpms

# disable screen saver
xset s off

# don't blank the video device
xset s noblank

# disable mouse pointer
unclutter &

# run window manager
matchbox-window-manager -use_cursor no -use_titlebar no  &

# run browser
midori -e Fullscreen -a http://www.google.com
```

e rendilo eseguibile:

```chmod +x /home/pi/startkiosk.sh```

Poi aggiungi le seguenti righe in fondo a */home/pi/.bashrc*:

```
if [ -z "${SSH_TTY}" ]; then
  xinit ~/startkiosk.sh
fi
```

Queste tre righe fanno partire X solo quando facciamo il login direttamente come *pi*, non da SSH.

Rendere la SD di sola lettura
--------------------------

Fai un backup del tuo */etc/fstab* attuale e creane uno nuovo con il seguente contenuto:

```
proc            /proc           proc    defaults          0       0
/dev/mmcblk0p1  /boot           vfat    ro                0       2
/dev/mmcblk0p2  /               ext4    ro                0       1
tmpfs           /tmp            tmpfs   defaults,noatime,mode=1777      0       0
tmpfs           /var/log        tmpfs   defaults,noatime,mode=0755      0       0
tmpfs           /var/lib/systemd tmpfs   defaults,noatime,mode=0755      0       0
tmpfs           /run            tmpfs   defaults,noatime,mode=0755      0       0
```

Poi crea un piccolo script che ti aiuti a passare il file system dalla modalità lettura-scrittura a sola lettura e viceversa ogni volta che ti serve:

```vi /home/pi/mountfs.sh```

```
#!/bin/bash

case "${1}" in
        rw)
                sudo mount -o remount,rw /
                echo "Filesystem mounted in READ-WRITE mode"
                ;;
        ro)
                sudo mount -o remount,ro /
                echo "Filesystem mounted in READ-ONLY mode"
                ;;
        *)
                if [ -n "$(mount | grep mmcblk0p2 | grep -o 'rw')" ]
                then
                        echo "Filesystem is mounted in READ-WRITE mode"
                else
                        echo "Filesystem is mounted in READ-ONLY mode"
                fi
                echo "Usage ${0} [rw|ro]"
                ;;
esac
```

Ecco fatto, riavvia il tuo RPi e goditi il tuo web kiosk *sicuro*!
