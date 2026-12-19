---
title: Autenticazione SSL reciproca tra client e server con NodeJs
seoTitle: Autenticazione SSL reciproca client-server con NodeJs
description: "Autenticazione SSL/TLS reciproca tra client e server Node.js: crea la CA e i certificati con OpenSSL perché i due endpoint si fidino l'uno dell'altro."
date: '2020-12-26'
url: /it/client-and-server-ssl-mutual-authentication-with-nodejs/
slug: client-and-server-ssl-mutual-authentication-with-nodejs
topic: programming
topics:
- programming
tags:
- security
- nodejs
- server
- tcp
- certificates
- openssl
---

Per comunicare in modo sicuro tra server e client è importante non solo cifrare il canale ma anche fidarsi di entrambi gli endpoint. Per farlo, una pratica comune è usare l'autenticazione reciproca tra client e server.

In questo post ti mostro come implementare l'autenticazione reciproca in Nodejs.

Supponiamo di voler creare un canale con autenticazione reciproca tra un server in esecuzione su **server.aaa.com** e un client in esecuzione su **client.bbb.com**.
Tieni a mente i nomi di dominio, perché sono importanti per la creazione dei certificati.

Prima di tutto dobbiamo generare i certificati. Ovviamente puoi usare certificati emessi da una qualsiasi certification authority, ma per lo scopo dell'articolo creerò dei certificati self-signed e la relativa CA.

## Passo 1: crea una cartella di lavoro e configura il file hosts

```
// AS USER
$ mkdir ~/mutual_authentication_example
$ cd ~/mutual_authentication_example

// AS ROOT
# echo '127.0.0.1 server.aaa.com' >> /etc/hosts
# echo '127.0.0.1 client.bbb.com' >> /etc/hosts
```

## Passo 2: genera i certificati del server

Creiamo il certificato della Certification Authority (CA) per il server, con validità di 1 anno, e la relativa chiave.

```
$ openssl req -new -x509 -days 365 -keyout server-ca-key.pem -out server-ca-crt.pem
Generating a RSA private key
...........................................................................................+++++
.......................................+++++
writing new private key to 'ca-key.pem'
Enter PEM pass phrase:
Verifying - Enter PEM pass phrase:
-----
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:IT
State or Province Name (full name) [Some-State]:Florence
Locality Name (eg, city) []:Campi Bisenzio
Organization Name (eg, company) [Internet Widgits Pty Ltd]:AAA Ltd
Organizational Unit Name (eg, section) []:DevOps
Common Name (e.g. server FQDN or YOUR name) []:aaa.com
Email Address []:info@aaa.com
```

La PEM pass phrase è facoltativa.
Le altre domande non sono obbligatorie, ma è meglio rispondere a tutte.
La domanda più importante è il **Common Name**, che dovrebbe essere il dominio principale del server (**aaa.com**).

Ora generiamo il vero certificato del server, che verrà usato nell'handshake ssl.
Prima di tutto dobbiamo generare una chiave casuale (di 4096 bit nel nostro esempio):

```
$ openssl genrsa -out server-key.pem 4096
Generating RSA private key, 4096 bit long modulus (2 primes)
.........++++
...................++++
e is 65537 (0x010001)
```

Poi generiamo una Certificate Signing Request (CSR) con la chiave che abbiamo generato:

```
$ openssl req -new -sha256 -key server-key.pem -out server-csr.pem
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:IT
State or Province Name (full name) [Some-State]:Florence
Locality Name (eg, city) []:Campi Bisenzio
Organization Name (eg, company) [Internet Widgits Pty Ltd]:AAA Ltd
Organizational Unit Name (eg, section) []:DevOps
Common Name (e.g. server FQDN or YOUR name) []:server.aaa.com
Email Address []:info@aaa.com

Please enter the following 'extra' attributes
to be sent with your certificate request
A challenge password []:
An optional company name []:
```

Fai attenzione al **Common Name**, che deve essere uguale al nome dell'host che servirà l'applicazione (**server.aaa.com**).
Come ultimo passo, generiamo il certificato del server (validità 1 anno) a partire dalla CSR creata prima e firmiamolo con la chiave della CA:

```
$ openssl x509 -req -days 365 -in server-csr.pem -CA server-ca-crt.pem -CAkey server-ca-key.pem -CAcreateserial -out server-crt.pem
Signature ok
subject=C = IT, ST = Florence, L = Campi Bisenzio, O = AAA Ltd, OU = DevOps, CN = server.aaa.com, emailAddress = info@aaa.com
Getting CA Private Key
Enter pass phrase for server-ca-key.pem:
```

La password richiesta è quella inserita durante la generazione della chiave della CA.
Per verificare la firma del certificato rispetto alla CA puoi eseguire il seguente comando:

```
$ openssl verify -CAfile server-ca-crt.pem server-crt.pem
server-crt.pem: OK
```

Ora abbiamo tutti i certificati del server che ci servono!

```
-rw-rw-r--  1 matteo matteo 1440 dic 26 12:52 server-ca-crt.pem
-rw-rw-r--  1 matteo matteo   41 dic 26 17:48 server-ca-crt.srl
-rw-------  1 matteo matteo 1854 dic 26 12:51 server-ca-key.pem
-rw-rw-r--  1 matteo matteo 1671 dic 26 17:48 server-crt.pem
-rw-rw-r--  1 matteo matteo 1785 dic 26 17:34 server-csr.pem
-rw-------  1 matteo matteo 3243 dic 26 17:30 server-key.pem
```

## Passo 3: genera i certificati del client

Ora è il momento di ripetere gli stessi passi per il client.
Prima di tutto creiamo il certificato della Certification Authority (CA) per il client, con validità di 1 anno, e la relativa chiave.

```
$ openssl req -new -x509 -days 365 -keyout client-ca-key.pem -out client-ca-crt.pem
Generating a RSA private key
..........................................................+++++
.............................................+++++
writing new private key to 'client-ca-key.pem'
Enter PEM pass phrase:
Verifying - Enter PEM pass phrase:
-----
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:IT
State or Province Name (full name) [Some-State]:Rome
Locality Name (eg, city) []:Rome
Organization Name (eg, company) [Internet Widgits Pty Ltd]:BBB Ltd
Organizational Unit Name (eg, section) []:
Common Name (e.g. server FQDN or YOUR name) []:bbb.com
Email Address []:info@bbb.com
```

La PEM pass phrase è facoltativa.
Le altre domande non sono obbligatorie, ma è meglio rispondere a tutte.
La domanda più importante è il **Common Name**, che dovrebbe essere il dominio principale del client (**bbb.com**).

Ora generiamo il vero certificato del client, che verrà usato nell'handshake ssl.
Prima di tutto dobbiamo generare una chiave casuale (di 4096 bit nel nostro esempio):

```
$ openssl genrsa -out client-key.pem 4096
Generating RSA private key, 4096 bit long modulus (2 primes)
..............++++
........................................................................................++++
e is 65537 (0x010001)
```

Poi generiamo una Certificate Signing Request (CSR) con la chiave che abbiamo generato:

```
$ openssl req -new -sha256 -key client-key.pem -out client-csr.pem
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:IT
State or Province Name (full name) [Some-State]:Rome
Locality Name (eg, city) []:Rome
Organization Name (eg, company) [Internet Widgits Pty Ltd]:BBB Ltd
Organizational Unit Name (eg, section) []:
Common Name (e.g. server FQDN or YOUR name) []:client.bbb.com
Email Address []:info@bbb.com

Please enter the following 'extra' attributes
to be sent with your certificate request
A challenge password []:
An optional company name []:
```

Fai attenzione al **Common Name**, che deve essere uguale al nome dell'host che servirà l'applicazione (**client.bbb.com**).
Come ultimo passo, generiamo il certificato del client (validità 1 anno) a partire dalla CSR creata prima e firmiamolo con la chiave della CA:

```
$ openssl x509 -req -days 365 -in client-csr.pem -CA client-ca-crt.pem -CAkey client-ca-key.pem -CAcreateserial -out client-crt.pem
Signature ok
subject=C = IT, ST = Rome, L = Rome, O = BBB Ltd, CN = client.bbb.com, emailAddress = info@bbb.com
Getting CA Private Key
Enter pass phrase for client-ca-key.pem:
```

La password richiesta è quella inserita durante la generazione della chiave della CA.
Per verificare la firma del certificato rispetto alla CA puoi eseguire il seguente comando:

```
$ openssl verify -CAfile client-ca-crt.pem client-crt.pem
client-crt.pem: OK
```

Ora abbiamo tutti i certificati del client che ci servono!

```
-rw-rw-r--  1 matteo matteo 1350 dic 26 17:59 client-ca-crt.pem
-rw-rw-r--  1 matteo matteo   41 dic 26 18:06 client-ca-crt.srl
-rw-------  1 matteo matteo 1854 dic 26 17:58 client-ca-key.pem
-rw-rw-r--  1 matteo matteo 1586 dic 26 18:06 client-crt.pem
-rw-rw-r--  1 matteo matteo 1712 dic 26 18:04 client-csr.pem
-rw-------  1 matteo matteo 3243 dic 26 18:03 client-key.pem
```

## Passo 4: esegui il codice!

Sposta tutti i certificati in una cartella chiamata **certs**:

```
$ mkdir ~/mutual_authentication_example/certs
$ mv ~/mutual_authentication_example/*.pem ~/mutual_authentication_example/certs/
$ mv ~/mutual_authentication_example/*.srl ~/mutual_authentication_example/certs/
```

Ora crea un'applicazione **server.js**:

```
const fs = require("fs");
const https = require("https");
const options = {
  key: fs.readFileSync(`${__dirname}/certs/server-key.pem`),
  cert: fs.readFileSync(`${__dirname}/certs/server-crt.pem`),
  ca: [
    fs.readFileSync(`${__dirname}/certs/client-ca-crt.pem`)
  ],
  // Requesting the client to provide a certificate, to authenticate.
  requestCert: true,
  // As specified as "true", so no unauthenticated traffic
  // will make it to the specified route specified
  rejectUnauthorized: true
};
https
  .createServer(options, function(req, res) {
    console.log(
      new Date() +
        " " +
        req.connection.remoteAddress +
        " " +
        req.method +
        " " +
        req.url
    );
    res.writeHead(200);
    res.end("OK!\n");
  })
  .listen(8888);
```

Ora crea un'applicazione **client.js**:

```
const fs = require("fs");
const https = require("https");
const message = { msg: "Hello!" };

const req = https.request(
  {
    host: "server.aaa.com",
    port: 8888,
    secureProtocol: "TLSv1_2_method",
    key: fs.readFileSync(`${__dirname}/certs/client-key.pem`),
    cert: fs.readFileSync(`${__dirname}/certs/client-crt.pem`),
    ca: [
      fs.readFileSync(`${__dirname}/certs/server-ca-crt.pem`)
    ],
    path: "/",
    method: "GET",
    headers: {
      "Content-Type": "application/json",
      "Content-Length": Buffer.byteLength(JSON.stringify(message))
    }
  },
  function(response) {
    console.log("Response statusCode: ", response.statusCode);
    console.log("Response headers: ", response.headers);
    console.log(
      "Server Host Name: " + response.connection.getPeerCertificate().subject.CN
    );
    if (response.statusCode !== 200) {
      console.log(`Wrong status code`);
      return;
    }
    let rawData = "";
    response.on("data", function(data) {
      rawData += data;
    });
    response.on("end", function() {
      if (rawData.length > 0) {
        console.log(`Received message: ${rawData}`);
      }
      console.log(`TLS Connection closed!`);
      req.end();
      return;
    });
  }
);
req.on("socket", function(socket) {
  socket.on("secureConnect", function() {
    if (socket.authorized === false) {
      console.log(`SOCKET AUTH FAILED ${socket.authorizationError}`);
    }
    console.log("TLS Connection established successfully!");
  });
  socket.setTimeout(10000);
  socket.on("timeout", function() {
    console.log("TLS Socket Timeout!");
    req.end();
    return;
  });
});
req.on("error", function(err) {
  console.log(`TLS Socket ERROR (${err})`);
  req.end();
  return;
});
req.write(JSON.stringify(message));
```

È il momento di provare. Apri un terminale e avvia il server:

```
$ node server.js
```

Apri un altro terminale ed esegui il client:

```
$ node client.js
TLS Connection established successfully!
Response statusCode:  200
Response headers:  {
  date: 'Sat, 26 Dec 2020 17:26:13 GMT',
  connection: 'close',
  'transfer-encoding': 'chunked'
}
Server Host Name: server.aaa.com
Received message: OK!

TLS Connection closed!
```

Nel primo terminale (quello del server) verrà registrata una nuova connessione:

```
$ node server.js
Sat Dec 26 2020 18:26:13 GMT+0100 (Central European Standard Time) ::ffff:127.0.0.1 GET /
```

## Conclusioni

In pratica devi includere esplicitamente la CA del server nell'oggetto di connessione del client e viceversa.
In questo modo il server potrà verificare il certificato del client e il client potrà verificare il certificato del server.

Spero che questo esempio ti aiuti a implementare l'autenticazione reciproca tra gli endpoint delle tue applicazioni.
Puoi scaricare i file di demo da questo [repository GitHub](https://github.com/matteomattei/nodejs-ssl-mutual-authentication).
