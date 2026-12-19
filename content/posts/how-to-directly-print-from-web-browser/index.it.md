---
title: Come stampare direttamente dal browser web
description: "Stampa da una pagina web senza la finestra di stampa: una chiamata lpr lato server con CUPS, o le opzioni di Chrome e Firefox, con pro e contro."
date: '2014-07-21'
url: /it/how-to-directly-print-from-web-browser/
slug: how-to-directly-print-from-web-browser
topic: linux
topics:
- linux
tags:
- print
- web
- browser
---

Per fortuna i browser web sono stati progettati per proteggere l'ambiente del client dall'esecuzione di processi e dall'accesso alle risorse del client. A volte però questa limitazione è troppo rigida e ci impedisce di fare cose semplici, come stampare direttamente un documento senza aprire un pop-up di stampa intermedio.

Ho cercato a lungo su Google e ho fatto diverse prove prima di riassumere tutte le possibilità che ho trovato. Non esiste un unico modo per ottenerlo e ogni opzione ha pro e contro a seconda dell'ambiente e delle condizioni in cui ti trovi.

Stampa diretta con una chiamata di sistema
------------------------------------------

## Requisiti:

 - Un web server installato (considero solo un server Linux).
 - Una stampante collegata direttamente al web server.

## Pro:

 - Hai il pieno controllo dei parametri della stampante.
 - Questa opzione funziona con qualsiasi browser.
 - Puoi stampare un file o un documento senza creare un layout web per esso.

## Contro:

 - Puoi usare l'applicazione solo sullo stesso PC che ospita il web server (e la stampante).
 - Al massimo puoi installare l'applicazione web sul server aziendale con una stampante di rete.

## Dettagli:
L'idea è avere un web server che esegue per esempio Apache e PHP (ma andrebbe bene qualsiasi altro linguaggio lato server). Sullo stesso PC è collegata una stampante configurata con CUPS (su Linux). Quando un utente clicca un pulsante o un link nella pagina web, uno script PHP esegue una chiamata system() a **lpr** che crea uno o più job di stampa a seconda del numero di documenti passati.

```php
<?php
function print_labels($files)
{
        $cmd = '/usr/bin/lpr -PDYMO_LabelWriter_450_Turbo -o PageSize=w102h252.1 -o PageRegion=w102h252.1 -o landscape -o page-left=10 -o page-top=10 -o page-right=0 -o page-bottom=0 -o Resolution=300dpi -o cupsDarkness=Normal -o scaling=100 '.$files;
        $output = system($cmd, $ret);

        if($ret!=0 || $output!='')
        {
                return 'ERR ['.$ret.']: '.$output;
        }

        $cmd = '/usr/bin/lpq -PDYMO_LabelWriter_450_Turbo | head -n1 | grep -q "is ready$"';
        $idx=0;
        while(TRUE)
        {
                $output = system($cmd, $ret);
                if($idx > 120 && $ret!=0)
                        return $output;
                if($ret==0)
                        return TRUE;
                sleep(1);
                $idx++;
        }
        return TRUE;
}
?>
```

La funzione qui sopra accetta una stringa di documenti (separati da spazi), invia un comando alla stampante e poi controlla la coda di stampa (lo spooler) con il comando **lpd**, aspettando che la stampante risponda *ready*. Come riferimento, la funzione qui sopra è un frammento di codice che ho usato per stampare codici a barre con una Dymo LabelWriter 450 Turbo ed etichette di carta 99012.

<div class="embed-container">
<iframe src="https://www.youtube-nocookie.com/embed/eFkj4FVTaow?rel=0" title="Video: stampa diretta dal browser web" loading="lazy" style="border-width:0;" allowfullscreen></iframe>
</div>


Stampa diretta con le opzioni del browser
-----------------------------------------

## Requisiti:

 - Un browser web compatibile (Firefox o Chrome).
 - Accesso diretto al browser dell'utente.

## Pro:

 - Non serve un web server in esecuzione sulla stessa macchina.
 - L'applicazione web può essere remota.
 - Puoi stampare ciò che vedi nel browser usando solo HTML e CSS.

## Contro:

 - Devi creare un layout web per il documento con HTML e CSS.
 - Non hai accesso a tutte le opzioni della stampante.
 - Numero limitato di browser supportati.
 - Devi avere accesso al browser per cambiarne la configurazione.

## Dettagli:
In questo caso dobbiamo modificare le preferenze del browser e/o eseguirlo in una modalità particolare (come la modalità kiosk, per esempio). Come sai, ogni browser ha una configurazione diversa... Lato web possiamo usare la funzione JavaScript ```window.print()```. Segui le istruzioni seguenti in base al browser che usi:

 1. **Chrome**
 Ti serve Chrome versione 18.0.1 o superiore. Da Chrome apri una nuova scheda e digita ```info:config```, poi assicurati che il flag *Disable Print Preview* NON sia attivo (l'anteprima di stampa deve essere abilitata perché la stampa in modalità kiosk funzioni). Ora imposta la tua applicazione come pagina predefinita da aprire all'avvio di Chrome e chiudi il browser. Adesso devi eseguire Chrome in modalità kiosk. Per farlo basta aggiungere ```--kiosk --kiosk-printing``` all'eseguibile di Chrome. Chrome dovrebbe ora partire in modalità kiosk (a schermo intero) e da qui dovresti poter stampare direttamente dal browser.

 2. **Firefox**
 In Firefox apri una nuova scheda e digita ```about:config``` nella barra degli indirizzi. Poi clicca con il tasto destro sullo spazio bianco e seleziona *NEW* > *BOOLEAN*, nella casella di testo che appare digita ```print.always_print_silent```, premi OK e poi seleziona ```true```. Questa procedura scrive una riga nel file *prefs.js* (su Windows) o *user.js* su Linux e al prossimo avvio del browser qualsiasi funzione JavaScript print(); stamperà direttamente sulla stampante usando le impostazioni di stampa configurate in quel momento.

Puoi usare la pagina di test seguente per provare la stampa diretta con le opzioni del browser:

```html
<!DOCTYPE html>
<html lang="en">
<head>
	<title>Print this page example</title>
</head>
<body>
	<h1>Print this page example</h1>
	<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Cras consequat pretium quam in commodo. Morbi non bibendum turpis, id sodales ipsum. Mauris fermentum eget dui ac suscipit. Vestibulum feugiat tempus neque sed accumsan. Vestibulum ante ipsum primis in faucibus orci luctus et ultrices posuere cubilia Curae; Cras lacinia ac tellus quis suscipit. Nulla facilisi. Sed dapibus nibh sapien, eu lobortis dolor imperdiet sit amet. Vestibulum ut faucibus augue. Cras placerat nisi id dui suscipit, quis vehicula erat tincidunt. Quisque et felis eget dui congue ultricies vel in nunc. Praesent sollicitudin velit mi. Mauris justo magna, vehicula bibendum viverra at, aliquet vel lectus. Mauris adipiscing in nunc in pulvinar. Nullam metus nunc, facilisis nec rutrum sit amet, vehicula eu turpis. Praesent consectetur, lorem ac suscipit rutrum, ante felis mollis tellus, a viverra ipsum urna ut sapien. Nam ipsum justo, ullamcorper id ante id, pharetra posuere leo. Ut a semper dolor. Sed venenatis arcu vel interdum accumsan. Vivamus eget tortor a quam vulputate pretium. Praesent accumsan consectetur molestie. Curabitur leo enim, adipiscing sed venenatis non, interdum sed libero. Nullam tempor eros id risus mollis, quis ornare diam varius. In rutrum at leo et auctor. Vivamus non turpis ac arcu fringilla blandit. Cras cursus tincidunt nunc sed mollis. Fusce a facilisis dolor, vitae pellentesque dui. Proin aliquam erat eu nisi lobortis commodo. Donec congue mollis magna sed cursus. Sed et ligula neque. Nunc commodo nisi ante, porttitor vestibulum eros tincidunt ut. Duis non adipiscing augue. Vestibulum dictum ut nunc iaculis hendrerit. Integer placerat sagittis est vel tempor. Pellentesque at ligula ac lectus fringilla auctor scelerisque volutpat tortor. Suspendisse non cursus est. Quisque sed nunc at lacus aliquet porta blandit sed libero. Donec pharetra nec massa id molestie. Aliquam laoreet commodo sapien non porttitor. Curabitur at porta orci. Etiam at pellentesque mi. Morbi tincidunt cursus placerat. In id neque risus. Suspendisse id euismod libero. Phasellus blandit dignissim velit, sed fermentum elit elementum a. Ut venenatis, quam quis lobortis fermentum, libero urna facilisis augue, et varius metus magna et purus. Curabitur a nunc leo. Maecenas elementum nec lacus sed luctus. Aliquam elementum tellus tortor, convallis sollicitudin diam condimentum quis. Vivamus dignissim dui eget sapien tempor, sed dictum nulla consequat. Curabitur ac ipsum vitae justo posuere varius. Aenean cursus felis quis libero tincidunt, at laoreet turpis ornare. Phasellus facilisis dignissim quam sit amet condimentum. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Donec scelerisque, mauris at viverra mollis, nisl sapien bibendum nibh, id rhoncus massa enim quis massa. Vestibulum nec quam eros. Aliquam tortor massa, ornare vitae rutrum sit amet, porta viverra neque. Class aptent taciti sociosqu ad litora torquent per conubia nostra, per inceptos himenaeos. Sed eget urna ante. Aliquam quis mauris sed tellus venenatis convallis eu sollicitudin augue. Duis lectus purus, convallis non tortor ac, malesuada lacinia magna.</p>
	<button onclick="javascript:window.print();">Print this page</button>
</body>
</html>
```
