---
title: PySide and Qt-designer
description: Simple snippet of Python code and instructions on how to join the generated QtDesigner GUI and your PySide code.
date: '2012-12-08'
url: /pyside-and-qtdesigner/
slug: pyside-and-qtdesigner
topic: programming
topics:
- programming
tags:
- python
- pyside
---
The tool to transform *myapplication.ui*, generated with qt-designer, into *myapplication_ui.py* is called **pyside-uic** (if you use **PySide**, or **pyuic** if you use **PyQt**).
Its usage is straightforward:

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

But the following error can happen:

```
Traceback (most recent call last):
  File "C:\Python27\Scripts\pyside-uic-script.py", line 5, in <module>
    from pkg_resources import load_entry_point
ImportError: No module named pkg_resources
```

To fix the problem you need to install **setuptools** from http://pypi.python.org/pypi/setuptools
Now to use the generated file you need to add the following code to your application:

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
