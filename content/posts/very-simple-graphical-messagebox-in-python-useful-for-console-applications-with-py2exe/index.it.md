---
title: Una semplicissima messagebox grafica in Python, utile per applicazioni console con py2exe
seoTitle: Message box grafica in Python per app console con py2exe
description: Mostra gli errori di un'applicazione console Python impacchettata con py2exe in una semplice message box grafica, usando solo la libreria Tk di Python.
date: '2013-01-05'
url: /it/very-simple-graphical-messagebox-in-python-useful-for-console-applications-with-py2exe/
slug: very-simple-graphical-messagebox-in-python-useful-for-console-applications-with-py2exe
topic: programming
topics:
- programming
tags:
- python
- py2exe
- tk
---
Quando devo sviluppare applicazioni console in background in Python da eseguire su Windows, di solito uso py2exe e Inno Setup per creare l'installer. Il problema grosso però è sempre come segnalare e mostrare gli errori agli utenti. La mia soluzione preferita è mantenere l'applicazione una pura applicazione console (senza GUI), impostare l'applicazione py2exe come applicazione a finestra e gestire gli errori con una message box grafica.

E dato che la libreria Tk è inclusa nella libreria standard di Python, conviene usarla.

```python
import sys

if sys.version_info < (3,0):
        import Tkinter as tkinter
        import tkMessageBox as mbox
else:
        import tkinter
        import tkinter.messagebox as mbox

window = tkinter.Tk()
window.wm_withdraw()
mbox.showinfo('my app','my message')
```

Le righe 10 e 11 servono a non mostrare la finestra principale di Tk in background.
Aggiornato con il supporto sia per Python 2.7 sia per Python 3.x.
