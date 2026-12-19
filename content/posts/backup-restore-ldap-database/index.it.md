---
title: Backup e restore di un database LDAP
description: Backup a caldo di un database LDAP con ldapsearch in un file LDIF e restore con ldapadd su Linux, con la spiegazione di ogni opzione usata.
date: '2010-12-28'
url: /it/backup-restore-ldap-database/
slug: backup-restore-ldap-database
topic: linux
topics:
- linux
tags:
- linux
- backup
- ldap
---
La domanda di oggi è: *ti è mai capitato di dover fare un backup a caldo di un database LDAP?* Ti mostro come farlo creando un file **LDIF** e poi come eseguire il restore (nella speranza che tu non ne abbia davvero bisogno). In fondo è piuttosto semplice...

BACKUP:
-------

```
ldapsearch -x -b "dc=example,dc=com" -h 192.168.0.1 -D "cn=manager,dc=example,dc=com" -w secret_password "(objectclass=*)" &gt; backup_file.ldif
```

RESTORE:
--------
Il nuovo database deve essere vuoto!

```
ldapadd -D "cn=manager,dc=example,dc=com" -x -w secret_password -h 192.168.0.1 -f backup_file.ldif
```

Ecco il significato dei parametri usati:

 - **-x** specifica che vuoi usare l'"autenticazione semplice" (invece di SASL)
 - **-b "dc=example,dc=com"** indica il BaseDN del server, cioè la posizione da cui vogliamo copiare tutti i nodi e le entry.
 - **-h 192.168.0.1** è l'indirizzo del server LDAP remoto.
 - **-D &#8220;cn=manager,dc=example,dc=com&#8221;** specifica l'utente LDAP che farà il bind al server remoto.
 - **-w secret** ti permette di specificare la password dell'utente scelto in precedenza.
 - **"(objectclass=*)"** corrisponde a tutte le entry del database.
 - **backup_file.ldif** è il file, in formato LDIF, in cui verrà salvato il backup.
