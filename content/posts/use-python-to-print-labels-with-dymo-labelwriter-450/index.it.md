---
title: Usare Python per stampare etichette con la Dymo LabelWriter 450 Turbo
seoTitle: Stampare etichette con Python e Dymo LabelWriter 450 Turbo
description: Dymo è un'azienda leader nella stampa di etichette. Ti mostro come usare Python per stampare etichette create con il software Dymo su Windows.
date: '2015-03-02'
url: /it/use-python-to-print-labels-with-dymo-labelwriter-450/
slug: use-python-to-print-labels-with-dymo-labelwriter-450
topic: programming
topics:
- programming
tags:
- python
- dymo
- labels
---
[**Dymo**](http://www.dymo.com) è un'azienda leader nella stampa di etichette. Anche se con il loro **DYMO Label v.8 Software** si possono fare molte cose, ho scoperto che non c'era modo di impostare una data specifica in un layout di etichetta, in modo che ogni volta che devo stampare un'etichetta ci sia la data corrente più 30 giorni. Ho letto il manuale e ho scoperto che per farlo bisogna usare un *campo variabile*, ma questo va gestito con un programma esterno.

Così ho scritto un piccolo strumento in Python che gira su Windows 7 e fa esattamente quello che mi serve.
Assicurati di installare **pywin32**, perché useremo le API COM.

Questa è la mia etichetta di esempio (*my.label*) con il relativo codice Python:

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

Come puoi vedere ho due campi nell'XML con **IsVariable** impostato a **True** e ho dato loro il nome **TEXT1** e **TEXT2**.
Ora tutta la logica sta tra la riga 30 e la riga 41 dello script Python.

 * Inizializzo il Dispatch per la stampante, configuro l'etichetta che voglio usare (*mylabel*) e poi seleziono la stampante [righe 30-34].
 * Poi applico le mie regole alle variabili **TEXT1** e **TEXT2** [righe 36-37].
 * E infine lancio il job di stampa [righe 39-41].

Tutto qui! Con poche righe di codice Python riusciamo a stampare un'etichetta con la nostra stampante Dymo LabelWriter 450 Turbo.

Nota: il codice completo è disponibile su [GitHub](https://github.com/matteomattei/PyDymoLabel), inclusi gli script per costruire un eseguibile autonomo.
