---
title: PySide e Qt-designer
description: Un semplice snippet di codice Python e le istruzioni per unire la GUI generata da QtDesigner al tuo codice PySide.
date: '2012-12-08'
url: /it/pyside-and-qtdesigner/
slug: pyside-and-qtdesigner
topic: programming
topics:
- programming
tags:
- python
- pyside
---
Lo strumento per trasformare *myapplication.ui*, generato con qt-designer, in *myapplication_ui.py* si chiama **pyside-uic** (se usi **PySide**, oppure **pyuic** se usi **PyQt**).
L'uso è molto semplice:

Linux:
------

```
pyside-uic myapplication.ui > myapplication_ui.py
```

Windows:
--------

```
C:\python27\scripts\pyside-uic.exe myapplication.ui > myapplication_ui.py
```

Ma può capitare questo errore:

```
Traceback (most recent call last):
  File "C:\Python27\Scripts\pyside-uic-script.py", line 5, in <module>
    from pkg_resources import load_entry_point
ImportError: No module named pkg_resources
```

Per risolvere il problema devi installare **setuptools** da http://pypi.python.org/pypi/setuptools
Ora, per usare il file generato, devi aggiungere il codice seguente alla tua applicazione:

```python
#!/usr/bin/python

# -*- coding: utf-8 -*-

from PySide.QtGui import *
from PySide.QtCore import *
from myapplication_ui import *

class MyApplication(QtGui.QMainWindow, Ui_MainWindow):
        def __init__(self, parent=None):
                super(MyApplication, self).__init__(parent)
                self.setupUi(self)

if __name__ == "__main__":
        app = QtGui.QApplication(sys.argv)
        window = MyApplication()
        window.show()
        sys.exit(app.exec_())
```
