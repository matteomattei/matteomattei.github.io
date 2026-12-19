---
title: "jPolygon"
url: /it/projects/jpolygon/
---

jPolygon è una libreria javascript che permette di disegnare un poligono su un canvas HTML5 sopra un'immagine.
Supporta le funzioni undo e clear. Per chiudere il poligono premi **CTRL + click del mouse**.

Tecnologie usate
------------------

 - javascript puro (niente jQuery, ecc...)
 - HTML5 canvas

Requisiti
-------------

 - Qualsiasi browser che supporti HTML5 canvas

Funzionalità principali
--------------

 - Segna i punti con un quadratino.
 - Implementazione della funzione undo.
 - Implementazione della funzione clear.
 - Quando un poligono è creato, ne riempie l'interno con un colore trasparente.

Licenza
--------

 - Licenza MIT

URL
----

 - I sorgenti del progetto sono su [Github](https://github.com/matteomattei/jPolygon)
 - Una demo dal vivo è disponibile [qui](/projects/jpolygon/example.html)

USO
------

Includi lo script jPolygon.js subito prima del ```</body>```:

```
        <script type="text/javascript" src="jPolygon.js"></script>
    </body>
```

Poi nel tuo body metti almeno i seguenti elementi:

 - un tag canvas con i seguenti attributi:
   - *id="jPolygon"*.
   - specifica width e height.
   - aggiungi *data-imgsrc="image.jpg"*. L'immagine può essere anche un URL remoto o locale.
   - callback onclick: *onclick="point_it(event)"*.
 - una textarea con *id="coordinates"*.
 - un pulsante per undo con la callback *undo()*.
 - un pulsante per clear con la callback *clear_canvas()*.

```
<canvas id="jPolygon" width="640" height="480" data-imgsrc="image.jpg" onclick="point_it(event)">
    Your browser does not support the HTML5 canvas tag.
</canvas>
<button onclick="undo()">Undo</button>
<button onclick="clear_canvas()">Clear</button>
<textarea id="coordinates" disabled="disabled" style="width:300px; height:200px;"></textarea>
```

Poi carica l'immagine sopra il canvas usando la callback onload nel tag body di apertura:

```
<body onload="clear_canvas()">
```
