---
title: Come configurare una chroot jail SFTP sicura
description: "Dai agli utenti un accesso SFTP chiuso nella loro home usando solo OpenSSH: un gruppo sftponly, ChrootDirectory e internal-sftp in sshd_config."
date: '2019-08-23'
url: /it/how-to-configure-a-secure-sftp-chroot-jail/
slug: how-to-configure-a-secure-sftp-chroot-jail
topic: linux
topics:
- linux
tags:
- linux
- server
- ssh
- sftp
---

Se hai un server Linux, openssh è quasi sempre già presente, quindi senza nessun altro strumento puoi configurare una chroot jail SFTP super sicura per permettere ai tuoi utenti di accedere al server limitando la visibilità alla loro home directory.

Inizia creando un nuovo gruppo di sistema Linux chiamato sftponly:

```
groupadd --system sftponly
```

Creiamo un gruppo di sistema perché vogliamo un ID inferiore a 1000, in modo che ogni nuovo utente prenda un UID sequenziale.
Ora apri _/etc/ssh/sshd_config_ e assicurati di avere le seguenti righe:

```
PasswordAuthentication yes
ChallengeResponseAuthentication no
```

Ora sostituisci la riga che inizia con **Subsystem** con la seguente:

```
Subsystem sftp internal-sftp
```

Questa riga dice a SSH di usare il suo sottosistema sftp interno per gestire le connessioni SFTP.

Ora aggiungi le seguenti righe in fondo al file:

```
Match Group sftponly
    ChrootDirectory %h
    X11Forwarding no
    AllowTcpForwarding no
    ForceCommand internal-sftp
```

In pratica la sezione sopra descrive come gestire le connessioni degli utenti appartenenti al gruppo _sftponly_.
In particolare diciamo a SSH di fare il chroot degli utenti nella loro home directory, di non permettere X11 e TCP forwarding e di forzare l'uso dell'interfaccia sftp interna.

Fatto questo, riavvia il server ssh per rendere attive le modifiche:

```
/etc/init.d/ssh restart
```

Ora il server SFTP è pronto per essere usato, ma devi tenere a mente alcune regole importanti, altrimenti non funzionerà!

1. la home directory di ogni utente deve appartenere a **root:root**
2. la home directory di ogni utente deve avere permessi **0755**
3. ogni utente deve appartenere al gruppo **sftponly**
4. ogni cartella di primo livello nella home directory dell'utente deve appartenere a **\${USER}:sftponly**

Facciamo un esempio: crea un nuovo utente _matteo_ senza shell di login, assegnalo al gruppo _sftponly_ e imposta una password:

```
useradd --create-home --shell /usr/sbin/nologin --user-group matteo
usermod --groups sftponly matteo
passwd matteo
```

Supponiamo di volere i seguenti permessi:

```
mkdir /home/matteo/pics    # write access by user matteo
mkdir /home/matteo/musics  # write access by user matteo
mkdir /home/matteo/logs    # read only access by user matteo
```

Configura le cartelle in questo modo:

```
chown root:root /home/matteo
chmod 755 /home/matteo
chown matteo:sftponly /home/matteo/pics
chown matteo:sftponly /home/matteo/musics
chown matteo:sftponly /home/matteo/logs
chmod 555 /home/matteo/logs
```

Ora prova con il client a riga di comando _sftp_ o con _FileZilla_ e testa il tuo nuovo server SFTP.
I file creati da una sessione SFTP apparterranno a matteo:matteo.

Come puoi vedere, questa configurazione è molto utile per i web server che usano _PHP-FPM_, dove ogni VirtualHost gira con il proprio utente e i propri privilegi: puoi limitare l'accesso per utente con una connessione SFTP sicura ed evitare allo stesso tempo tutti i problemi legati alla gestione dei permessi dei file e alla configurazione di un server FTP/FTPS separato.

Spero che questo articolo ti piaccia. Se ti è piaciuto, lascia un commento!
