---
title: Very simple graphical messagebox in Python useful for console applications with py2exe
seoTitle: Graphical message box in Python for py2exe console apps
description: Show errors from a Python console application packaged with py2exe in a simple graphical message box, using only the Tk library bundled with Python.
date: '2013-01-05'
url: /very-simple-graphical-messagebox-in-python-useful-for-console-applications-with-py2exe/
slug: very-simple-graphical-messagebox-in-python-useful-for-console-applications-with-py2exe
topic: programming
topics:
- programming
tags:
- python
- py2exe
- tk
---
When I have to develop background console applications in Python that have to be executed in Windows, I usually use py2exe and Inno Setup for creating the installer. However the big issue is always how to report and show errors to the users. My preferred solution is to keep the application as a pure console application (no GUI), set the py2exe application as a window application and handle the errors with a graphical message box.

And since the Tk library is included in the Python standard library, it is worth using it.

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

Lines 10 and 11 are needed to avoid showing the main Tk window in the background.
Updated with support for both Python 2.7 and Python 3.x.
