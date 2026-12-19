---
title: Use Python to print labels with Dymo LabelWriter 450 Turbo
seoTitle: Print labels with Python and a Dymo LabelWriter 450 Turbo
description: Dymo is a leading company in label printing. I show you how to use Python to print labels created with Dymo software on Windows.
date: '2015-03-02'
url: /use-python-to-print-labels-with-dymo-labelwriter-450/
slug: use-python-to-print-labels-with-dymo-labelwriter-450
topic: programming
topics:
- programming
tags:
- python
- dymo
- labels
---
[**Dymo**](http://www.dymo.com) is a leading company in label printing. Although several things can be done using their **DYMO Label v.8 Software**, I found that there was no way to set a specific date in a label layout so that every time I need to print a label I have the current date plus 30 days. I read the manual and found that to do it we have to use a *variable field*, but this is something that has to be handled by an external program.

So I wrote a little Python tool that runs on Windows 7 and does exactly what I need.
Make sure to install **pywin32** since we are going to use COM APIs.

This is my example label (*my.label*) and the related Python code:

`my.label`

```
<?xml version="1.0" encoding="utf-8"?>
<DieCutLabel Version="8.0" Units="twips">
	<PaperOrientation>Portrait</PaperOrientation>
	<Id>Small30332</Id>
	<PaperName>30332 1 in x 1 in</PaperName>
	<DrawCommands>
		<RoundRectangle X="0" Y="0" Width="1440" Height="1440" Rx="180" Ry="180" />
	</DrawCommands>
	<ObjectInfo>
		<TextObject>
			<Name>TEXT1</Name>
			<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
			<BackColor Alpha="0" Red="255" Green="255" Blue="255" />
			<LinkedObjectName></LinkedObjectName>
			<Rotation>Rotation0</Rotation>
			<IsMirrored>False</IsMirrored>
			<IsVariable>True</IsVariable>
			<HorizontalAlignment>Center</HorizontalAlignment>
			<VerticalAlignment>Top</VerticalAlignment>
			<TextFitMode>ShrinkToFit</TextFitMode>
			<UseFullFontHeight>True</UseFullFontHeight>
			<Verticalized>False</Verticalized>
			<StyledText>
				<Element>
					<String>Today</String>
					<Attributes>
						<Font Family="Arial" Size="16" Bold="False" Italic="False" Underline="False" Strikeout="False" />
						<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
					</Attributes>
				</Element>
			</StyledText>
		</TextObject>
		<Bounds X="82" Y="150" Width="1301" Height="195" />
	</ObjectInfo>
	<ObjectInfo>
		<TextObject>
			<Name>TEXT2</Name>
			<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
			<BackColor Alpha="0" Red="255" Green="255" Blue="255" />
			<LinkedObjectName></LinkedObjectName>
			<Rotation>Rotation0</Rotation>
			<IsMirrored>False</IsMirrored>
			<IsVariable>True</IsVariable>
			<HorizontalAlignment>Center</HorizontalAlignment>
			<VerticalAlignment>Top</VerticalAlignment>
			<TextFitMode>ShrinkToFit</TextFitMode>
			<UseFullFontHeight>True</UseFullFontHeight>
			<Verticalized>False</Verticalized>
			<StyledText>
				<Element>
					<String>START_DATE</String>
					<Attributes>
						<Font Family="Arial" Size="18" Bold="False" Italic="False" Underline="False" Strikeout="False" />
						<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
					</Attributes>
				</Element>
			</StyledText>
		</TextObject>
		<Bounds X="82" Y="375" Width="1301" Height="360" />
	</ObjectInfo>
	<ObjectInfo>
		<TextObject>
			<Name>TEXT3</Name>
			<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
			<BackColor Alpha="0" Red="255" Green="255" Blue="255" />
			<LinkedObjectName></LinkedObjectName>
			<Rotation>Rotation0</Rotation>
			<IsMirrored>False</IsMirrored>
			<IsVariable>False</IsVariable>
			<HorizontalAlignment>Left</HorizontalAlignment>
			<VerticalAlignment>Top</VerticalAlignment>
			<TextFitMode>ShrinkToFit</TextFitMode>
			<UseFullFontHeight>True</UseFullFontHeight>
			<Verticalized>False</Verticalized>
			<StyledText>
				<Element>
					<String>Next month</String>
					<Attributes>
						<Font Family="Arial" Size="16" Bold="False" Italic="False" Underline="False" Strikeout="False" />
						<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
					</Attributes>
				</Element>
			</StyledText>
		</TextObject>
		<Bounds X="82" Y="757.5" Width="1301" Height="172.5" />
	</ObjectInfo>
	<ObjectInfo>
		<TextObject>
			<Name>TEXT4</Name>
			<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
			<BackColor Alpha="0" Red="255" Green="255" Blue="255" />
			<LinkedObjectName></LinkedObjectName>
			<Rotation>Rotation0</Rotation>
			<IsMirrored>False</IsMirrored>
			<IsVariable>False</IsVariable>
			<HorizontalAlignment>Left</HorizontalAlignment>
			<VerticalAlignment>Top</VerticalAlignment>
			<TextFitMode>ShrinkToFit</TextFitMode>
			<UseFullFontHeight>True</UseFullFontHeight>
			<Verticalized>False</Verticalized>
			<StyledText>
				<Element>
					<String>END_DATE</String>
					<Attributes>
						<Font Family="Arial" Size="18" Bold="False" Italic="False" Underline="False" Strikeout="False" />
						<ForeColor Alpha="255" Red="0" Green="0" Blue="0" />
					</Attributes>
				</Element>
			</StyledText>
		</TextObject>
		<Bounds X="82" Y="1009" Width="1301" Height="345" />
	</ObjectInfo>
</DieCutLabel>
```

`print.py`

```python
#!/usr/bin/env python

import sys
from os import path
from datetime import datetime, timedelta
from win32com.client import Dispatch
from tkinter import Tk
import tkinter.messagebox as mbox

curdir = None
if getattr(sys, 'frozen', False):
	# frozen
	curdir = path.dirname(sys.executable)
else:
	# unfrozen
	curdir = path.dirname(path.abspath(__file__))

mylabel = path.join(curdir,'my.label')
window = Tk()
window.wm_withdraw()

if not path.isfile(mylabel):
	mbox.showinfo('PyDymoLabel','Template file my.label does not exist')
	sys.exit(1)

try:
	now = datetime.now()
	next = now + timedelta(30)

	labelCom = Dispatch('Dymo.DymoAddIn')
	labelText = Dispatch('Dymo.DymoLabels')
	isOpen = labelCom.Open(mylabel)
	selectPrinter = 'DYMO LabelWriter 450'
	labelCom.SelectPrinter(selectPrinter)

	labelText.SetField('TEXT1', now.strftime('%Y/%m/%d'))
	labelText.SetField('TEXT2', next.strftime('%Y/%m/%d'))

	labelCom.StartPrintJob()
	labelCom.Print(1,False)
	labelCom.EndPrintJob()
except:
	mbox.showinfo('PyDymoLabel','An error occurred during printing.')
	sys.exit(1)

mbox.showinfo('PyDymoLabel','Label printed!')
sys.exit(0)
```

As you can see I have two fields in the XML with **IsVariable** set to **True** and I have assigned to them the name **TEXT1** and **TEXT2**.
Now, all the logic happens between line 30 and line 41 of the Python script.

 * I initialize the Dispatch for the printer, configure the label I want to use (*mylabel*) and then I select the printer [lines 30-34].
 * Then I apply my rules to the variables **TEXT1** and **TEXT2** [lines 36-37].
 * And finally I launch the print job [lines 39-41].

That's all! With only a few lines of Python code we are able to print a label using our Dymo LabelWriter 450 Turbo printer.

Note: the full code is available on [GitHub](https://github.com/matteomattei/PyDymoLabel) including the scripts to build a self-contained executable.
