---
title: Cross compilare wget staticamente per ARM
description: Uno script per cross compilare wget staticamente per ARM, con OpenSSL, zlib e una glibc compilata con --enable-static-nss per far funzionare il DNS.
date: '2016-04-15'
url: /it/cross-compile-wget-statically-for-arm/
slug: cross-compile-wget-statically-for-arm
topic: linux
topics:
- linux
tags:
- arm
- wget
- compile
---

Il seguente script può essere usato per cross compilare staticamente **wget** per ARM.

Requisiti:

- Servono *openssl* e *zlib* già presenti nella directory **$ROOTPATH** corrente, con le relative librerie e gli include rispettivamente nelle cartelle *libs* e *include*.
- Serve una *glibc* compilata con l'opzione `--enable-static-nss`, in modo che **getaddrinfo** e **gethostbyname** non diano errori in fase di link.

```bash
#!/bin/bash

VERSION="1.17"
if [ ! -f wget-${VERSION}.tar.xz ]; then
	wget http://ftp.gnu.org/gnu/wget/wget-${VERSION}.tar.xz
fi

rm -rf wget-${VERSION} build
tar xJf wget-${VERSION}.tar.xz

export ROOTDIR="${PWD}"
cd wget-${VERSION}
export CROSS_COMPILE="arm-none-linux-gnueabi"
export CPPFLAGS="-I${ROOTDIR}/openssl/include -I${ROOTDIR}/zlib/include"
export LDFLAGS="-L${ROOTDIR}/openssl/libs -L${ROOTDIR}/zlib/libs"
export AR=${CROSS_COMPILE}-ar
export AS=${CROSS_COMPILE}-as
export LD=${CROSS_COMPILE}-ld
export RANLIB=${CROSS_COMPILE}-ranlib
export CC=${CROSS_COMPILE}-gcc
export NM=${CROSS_COMPILE}-nm
export LIBS="-static -lc -lssl -lcrypto -lz -ldl"

./configure \
	--prefix=${ROOTDIR}/build \
	--target=${CROSS_COMPILE} \
	--host=${CROSS_COMPILE} \
	--build=i586-pc-linux-gnu \
	--with-ssl=openssl --with-zlib \
	--without-included-regex \
	--enable-nls \
	--enable-dependency-tracking \
	--with-metalink \
	--sysconfdir=${ROOTDIR}/build/etc \
	--localedir=${ROOTDIR}/build/usr/share/locale \
	--mandir=${ROOTDIR}/build/usr/share/man \
	--infodir=${ROOTDIR}/build/usr/share/info \
	--bindir=${ROOTDIR}/build/usr/bin

make
make install
```

Il binario risultante sarà messo nella cartella *build*.
