---
title: Abilitare l'autenticazione SSH senza password con una coppia di chiavi RSA
seoTitle: Login SSH senza password con una coppia di chiavi RSA
description: "Accedi via SSH senza password: genera una coppia di chiavi RSA con ssh-keygen, copia la chiave pubblica sul server e sistema sshd_config."
date: '2016-08-09'
url: /it/enable-ssh-authentication-without-password-using-rsa-keypair/
slug: enable-ssh-authentication-without-password-using-rsa-keypair
topic: linux
topics:
- linux
tags:
- server
- ssh
- cryptography
- security
---

Se devi gestire più server, se vuoi rendere più sicuri i tuoi server, se vuoi eseguire script remoti via SSH in crontab, o semplicemente se non vuoi ricordarti la password SSH ogni volta, questa è la guida che fa per te!

Per prima cosa devi generare una coppia di chiavi RSA sul tuo PC/Mac:

```
ssh-keygen -t rsa -b 2048 -C "your-email@example.com" -f ~/.ssh/id_rsa
```

 - **-t** è il tipo di algoritmo da usare (RSA)
 - **-b** è la lunghezza della chiave da generare (2048 è sufficiente)
 - **-C** è il commento/identificativo della chiave (puoi usare il tuo indirizzo email)
 - **-f** è il percorso della chiave privata da generare (quella pubblica verrà salvata nella stessa cartella con il suffisso *.pub*)

Quando ti viene chiesta una passphrase premi semplicemente *Invio* per lasciarla vuota.
Alla fine una coppia di chiavi verrà salvata nella cartella *~/.ssh* con i permessi corretti e si chiameranno rispettivamente **id_rsa** (la chiave privata) e **id_rsa.pub** (la chiave pubblica).

Se stai copiando le chiavi da qualche altra parte nella tua cartella *~/.ssh*, assicurati che i permessi siano corretti:

```
-rw-------  1 matteo matteo  1679 Aug 15  2015 id_rsa
-rw-r--r--  1 matteo matteo   398 Aug 15  2015 id_rsa.pub
```

Ora, dal tuo PC/Mac, copia la chiave privata sul server remoto:

```
ssh-copy-id remoteuser@remoteserver-ip
```

Questa volta ti verrà chiesta la password perché il server remoto non conosce ancora la tua chiave. Anche se questo è l'approccio migliore, la stessa operazione si può fare anche manualmente con *scp*:

```
scp ~/.ssh/id_rsa.pub remoteuser@remoteserver-ip:/tmp/
[ENTER IN THE REMOTE SERVER]
ssh remoteuser@remoteserver-ip
mkdir ~/.ssh
cat /tmp/id_rsa.pub >> ~/.ssh/authorized_keys
rm /tmp/id_rsa.pub
exit
```

Ora prova a connetterti al server remoto via SSH:

```
ssh remoteuser@remoteserver-ip
```

Se tutto va bene, non ti verrà chiesta la password e potrai accedere direttamente al server.
Ma non è finita... ora vogliamo bloccare l'autenticazione con password per tutti gli utenti e permettere comunque il login di root, quindi collegati al server come root e modifica */etc/ssh/sshd_config* in questo modo:

```
PermitRootLogin without-password
RSAAuthentication yes
PubkeyAuthentication yes
PasswordAuthentication no
ChallengeResponseAuthentication no
UsePAM no
```

Riavvia il demone ssh (**/etc/init.d/ssh restart**) e da un'altra shell prova a connetterti di nuovo.
Dovresti riuscire ad accedere al server senza inserire alcuna password. Ti consiglio di usare un'altra shell perché, se qualcosa va storto, puoi sempre risolvere il problema usando la prima shell.

Ricordati di copiare la chiave pubblica nel file *authorized_keys* di ogni utente remoto che può accettare connessioni remote via ssh.