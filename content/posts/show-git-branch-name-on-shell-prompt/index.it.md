---
title: Mostrare il nome del branch Git nel prompt della shell
description: Mostra il branch Git corrente nel prompt di Bash impostando PS1 in ~/.bashrc, così sai sempre su quale branch sei quando cambi cartella.
date: '2020-12-24'
url: /it/show-git-branch-name-on-shell-prompt/
slug: show-git-branch-name-on-shell-prompt
topic: linux
topics:
- linux
tags:
- git
- bash
- shell
- linux
---

Lavorare con più repository git può diventare un caos, soprattutto se passi spesso da una cartella all'altra e sei abituato a lavorare su branch diversi. In pratica devi digitare ogni volta `git branch` nel terminale per essere sicuro di lavorare sulla copia di lavoro giusta.

Se il tuo sistema operativo è Linux (o macOS) e hai Bash installato, puoi personalizzare il prompt di Bash in modo che mostri sempre il nome del branch corrente nella tua directory di lavoro.

Prima di tutto, assicurati che la tua shell predefinita sia **/bin/bash**

```
matteo@barracuda ~ $ echo $SHELL
/bin/bash
```

Poi modifica il file _~/.bashrc_ e aggiungi le seguenti righe in fondo:

```
parse_git_branch() {
     git branch 2> /dev/null | sed -e '/^[^*]/d' -e 's/* \(.*\)/(\1)/'
}

PS1="\u@\h \[\e[32m\]\w \[\e[91m\]\$(parse_git_branch)\[\e[00m\]$ "
```

In pratica abbiamo aggiunto la funzione **parse_git_branch()**, che stampa il branch git corrente (se ti trovi in un progetto git), e poi abbiamo reimpostato la variabile PS1 (il prompt di Bash) richiamando la funzione appena definita.

Ora devi attivare la nuova configurazione digitando quanto segue oppure facendo di nuovo il login:

```
matteo@barracuda ~ $ . ~/.bashrc
```

Proviamo e vediamo che aspetto ha:

```
matteo@barracuda ~ $ cd src/myproject
matteo@barracuda ~/src/myproject (master)$
```

Fatto! Se vuoi cambiare i colori o altri parametri di PS1 puoi consultare le seguenti risorse:

- [Colori e formattazione di Bash](https://misc.flogisoft.com/bash/tip_colors_and_formatting)
- [Variabili di sintassi di PS1](https://ss64.com/bash/syntax-prompt.html)
