---
title: How to create self-contained executables in Python
description: "Turn a Python 3 script into a self-contained executable with PyInstaller and UPX compression: one file that runs without Python installed."
date: '2015-12-09'
url: /create-self-contained-executables-in-python/
slug: create-self-contained-executables-in-python
topic: programming
topics:
- programming
tags:
- python
---
This is a very quick guide on how to create self-contained Python executables (for all platforms). First of all install [PyInstaller](http://www.pyinstaller.org) (I am using **pip3** because I work with Python 3.x):

```
sudo pip3 install pyinstaller
```

Now install **upx** for better compression:

```
sudo apt-get install upx
```

Now you are ready to create your self-contained executable:

```
pyinstaller \
    --onefile \
    --noconfirm \
    --noconsole \
    --clean \
    --log-level=WARN \
    --key=MySuperSecretPassword \
    --strip \
    myscript.py
```

The resulting executable will be placed inside the *dist* folder and will be called *myscript*.
This is what each parameter does:

 - ``--onefile`` allows you to create a single self-contained binary.
 - ``--noconfirm`` replaces output directory without asking for confirmation.
 -  ``--noconsole`` should be used in GUI applications with no console. ``--console`` should be used otherwise.
 - ``--clean`` cleans the PyInstaller cache and removes temporary files.
 - ``--log-level=WARN`` shows only warnings and errors during build.
 - ``--key=yourkey`` uses the given key to encrypt the Python bytecode (yes, it's secure!).
 - ``--strip`` removes debug information from the executable and shared libraries.

For Windows, if you also want to add the icon to the resulting exe file, you can add this additional parameter:

```
--icon-file=myapplication.ico
```

The application only has to be recompiled on every platform you want to release it for. I know the resulting binary will be a little heavy (~24MB for a PySide GUI application on Linux) but we have to consider that it contains the interpreter itself and all the needed libraries!!!

