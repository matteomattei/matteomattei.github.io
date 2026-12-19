---
title: Elenco di alcuni comandi openssl utili
description: "Comandi openssl utili per il lavoro di tutti i giorni: verifica un certificato con la sua CA, abbina certificato e chiave, controlla CSR, chiavi e PKCS12."
date: '2022-04-05'
url: /it/list-of-some-useful-openssl-commands/
slug: list-of-some-useful-openssl-commands
topic: linux
topics:
- linux
tags:
- security
- openssl
- ssl
- encryption
- certificates
---

Questo è un elenco di alcuni comandi openssl utili che uso. Solo una breve descrizione di cosa devi fare e il comando vero e proprio, niente di più!


- Verificare se un certificato appartiene a una CA:

```
openssl verify -CAfile ca.pem certificate.pem
```

- Verificare se un certificato e una chiave corrispondono (gli hash devono essere uguali):

```
openssl x509 -noout -modulus -in certificate.pem | openssl md5
openssl rsa -noout -modulus -in key.pem | openssl md5
```

- Stampare le informazioni di un certificato:

```
openssl x509 -in certificate.pem -noout -text
```

- Controllare una CSR:

```
openssl req -text -noout -verify -in csr.pem
```

- Controllare una chiave privata:

```
openssl rsa -in key.pem -check
```

- Controllare un PKCS12:

```
openssl pkcs12 -info -in key.p12
```

- Generare chiave e certificato (CA):

```
openssl req -new -x509 -days 365 -keyout ca-key.pem -out ca-cert.pem
```

- Generare una chiave privata casuale di 4096 bit:

```
openssl genrsa -out privkey.pem 4096
```

- Generare una CSR (certificate signing request):

```
openssl req -new -sha256 -key privkey.pem -out csr.pem
```

- Generare un certificato a partire da una CSR e firmarlo con la CA:

```
openssl x509 -req -days 365 -in csr.pem -CA ca-cert.pem -CAkey ca-key.pem -CAcreateserial -out certificate.pem
```

- Convertire un certificato pkcs7 in pem:

```
openssl pkcs7 -inform der -in certificate.p7c -print_certs -out certificate.pem
```

- Convertire un file pfx in pem (certificato + chiave privata):

```
openssl pkcs12 -in file.pfx -nocerts -out privkey.pem
openssl pkcs12 -in file.pfx -clcerts -nokeys -out cert.pem

// remove password from the private key
openssl rsa -in privkey.pem -out key.pem
```
