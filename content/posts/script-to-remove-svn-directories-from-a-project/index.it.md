---
title: Script per rimuovere le directory .svn da un progetto
description: Un piccolo script bash che cancella ricorsivamente tutte le directory .svn da una working copy di Subversion, per quando non puoi usare svn export.
date: '2008-06-29'
url: /it/script-to-remove-svn-directories-from-a-project/
slug: script-to-remove-svn-directories-from-a-project
topic: linux
topics:
- linux
tags:
- bash
- linux
- svn
- tricks
---
Quando vuoi distribuire i tuoi sorgenti senza directory .svn, è sufficiente creare un export del progetto con questo comando:  

```
svn export svn://path_to_repository projectname
```

Ma spesso non ho accesso al repository, quindi rimuovo a mano ogni directory **.svn**.

Per un paio di directory non è un problema, ma oggi ho un grosso progetto con centinaia di directory, quindi ho creato un piccolo script per aiutarmi:

```
find . -type d -name .svn -exec rm -r '{}' \;
```

Sostituisci "." con la tua cartella radice.
