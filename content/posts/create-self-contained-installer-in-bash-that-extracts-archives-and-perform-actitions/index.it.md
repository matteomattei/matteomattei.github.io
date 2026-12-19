---
title: Creare un installer autoestraente in Bash
description: In questo articolo ti mostro come creare un semplice installer autoestraente in Bash che estrae un archivio ed esegue alcune azioni.
date: '2015-02-12'
url: /it/create-self-contained-installer-in-bash-that-extracts-archives-and-perform-actitions/
slug: create-self-contained-installer-in-bash-that-extracts-archives-and-perform-actitions
topic: linux
topics:
- linux
tags:
- linux
- bash
- installer
---
In questo post ti mostro come sviluppare un installer autoestraente da riga di comando per Linux, scritto in Bash, che decomprime un archivio ed esegue alcune operazioni.

Contenuto dell'installer
--------------------
Il nostro installer, che è sostanzialmente un archivio autoestraente con un po' di logica attorno, è composto da tre parti:

 - Uno script bash che estrae l'archivio e applica un po' di logica.
 - Un marcatore che separa lo script bash dall'archivio.
 - Un archivio che contiene i dati veri e propri da installare.

Cominciamo!
------------

Crea un nuovo script bash chiamato ```installer.sh``` con il seguente contenuto:

```
#!/bin/bash

echo ""
echo "My Command Line Installer"
echo ""

# Create destination folder
DESTINATION="/opt/my_application"
mkdir -p ${DESTINATION}

# Find __ARCHIVE__ maker, read archive content and decompress it
ARCHIVE=$(awk '/^__ARCHIVE__/ {print NR + 1; exit 0; }' "${0}")
tail -n+${ARCHIVE} "${0}" | tar xpJv -C ${DESTINATION}

# Put your logic here (if you need)

echo ""
echo "Installation complete."
echo ""

# Exit from the script with success (0)
exit 0

__ARCHIVE__
```

Lo script è abbastanza autoesplicativo, ma provo a descrivere i passaggi:

 1. Crea una cartella di destinazione **${DESTINATION}**.
 2. Trova il marcatore **__ARCHIVE__** e mette il contenuto del tarball nella variabile **${ARCHIVE}**.
 3. Decomprime il tarball nella cartella di destinazione.
 4. Eventualmente applica la tua logica di installazione (copiare dei file, modificarne altri, ecc.).
 5. Esce dallo script (questo passaggio è obbligatorio, altrimenti bash proverà a interpretare il tarball e terminerà con un errore).
 6. Aggiunge il marcatore **__ARCHIVE__** in fondo allo script. Questo marcatore serve a separare lo script bash vero e proprio dal contenuto del tarball.

Ora genera un tarball compresso della tua applicazione (nell'esempio qui sopra ho usato **.tar.xz**):

```
tar cJf myarchive.tar.xz /folder/to/archive
```

OK, ora aggiungilo in coda allo script bash dell'installer e rendilo eseguibile:

```
cat myarchive.tar.xz >> installer.sh
chmod +x installer.sh
```

Fatto! Ora puoi distribuire il tuo installer.

Esegui l'installer
--------------------------

Gli utenti eseguiranno il tuo installer semplicemente lanciando:

```
./installer.sh
```
