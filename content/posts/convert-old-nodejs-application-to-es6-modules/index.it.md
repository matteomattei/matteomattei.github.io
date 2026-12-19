---
title: Convertire le vecchie applicazioni NodeJs in moduli ES6
description: "Converti una vecchia applicazione Node.js da require() ai moduli ES6: aggiungi type module al package.json e passa a import ed export default."
date: '2021-12-23'
url: /it/convert-old-nodejs-application-to-es6-modules/
slug: convert-old-nodejs-application-to-es6-modules
topic: programming
topics:
- programming
tags:
- nodejs
---

Oggi ogni applicazione Nodejs dovrebbe essere convertita in moduli ES6, perché porta diversi vantaggi:

- I moduli possono essere eseguiti un numero qualsiasi di volte, ma vengono caricati una sola volta, migliorando così le prestazioni.
- Gli script dei moduli possono essere condivisi da più applicazioni.
- I moduli aiutano a individuare e rimuovere i conflitti di nomi.

La differenza principale tra una libreria JavaScript standard e un modulo ES6 è il modo in cui includiamo una libreria (che può essere interna al tuo progetto oppure esterna).
Il modo classico è usare **const library = require('library-name')**, ma con i moduli ES6 dobbiamo usare **import library from 'library-name'**.

Per supportare la parola chiave **import** devi aggiungere la seguente riga al _package.json_ della tua applicazione:

```
"type": "module"
```

In questo modo dici a npm che la tua applicazione è un modulo ES6 puro.

Poi devi sostituire tutte le istruzioni _require(xxx)_ con _import xxx from 'yyy'_.
Se vuoi usare una libreria esterna che non è un modulo ES6 puro, puoi sempre includerla con questa sintassi:

```
import theNameYouWant from 'official-library-name'
```

Se vuoi usare una libreria che si trova dentro la tua applicazione puoi usare questa sintassi:

```
import theNameYouWant from './path/to/mylibrary.js'
```

E `mylibrary.js` può esportare un oggetto di default con tutte le funzioni, così:

```
import axios from 'axios';

export default {
	run: function(){
		console.log('run');
	},
	sum: function(x, y){
		console.log(`Sum is ${x+y}`);
	},
	get: async function(){
		return await axios.get('https://github.com/matteomattei/matteomattei.github.io/raw/master/public/logo_professtional.jpg');
	}
}
```

E può essere usato in questo modo:

```
import mylib from './path/to/mylibrary.js'

mylib.run(); // prints 'run'
mylib.sum(2,3); // prints 'Sum is 5';
let getResult = await mylib.get();
console.log(Buffer.from(getResult.data).length); // prints the size of the image
```

Puoi anche esportare le singole funzioni della tua libreria così:

```
import axios from 'axios';

export function run() {
  console.log("run");
}
export function sum(x, y) {
  console.log(`Sum is ${x + y}`);
}
export async function get() {
  return await axios.get(
    "https://github.com/matteomattei/matteomattei.github.io/raw/master/public/logo_professtional.jpg"
  );
}
```

In questo caso devi usarla in questo modo:

```
import * as mylib from './path/to/mylibrary.js'

mylib.run(); // prints 'run'
mylib.sum(2,3); // prints 'Sum is 5';
let getResult = await mylib.get();
console.log(Buffer.from(getResult.data).length); // prints the size of the image
```

Oppure puoi importare selettivamente solo le funzioni che ti servono:

```
import {run, sum, get} from './path/to/mylibrary.js'

run(); // prints 'run'
sum(2,3); // prints 'Sum is 5';
let getResult = await get();
console.log(Buffer.from(getResult.data).length); // prints the size of the image
```

Ricorda:

- Devi aggiungere **type: "module"** al tuo file package.json.
- Puoi usare **await** direttamente nel tuo modulo principale, senza dover incapsulare il codice in una funzione async.
- Il tuo codice è implicitamente _strict_.
