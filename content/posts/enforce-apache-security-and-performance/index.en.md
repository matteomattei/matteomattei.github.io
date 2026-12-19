---
title: Enforce Apache security and performance
description: "Quick tips to harden and tune an Apache production server: size MaxClients for prefork with a script, set KeepAlive, Timeout and ServerTokens."
date: '2016-08-09'
url: /enforce-apache-security-and-performance/
slug: enforce-apache-security-and-performance
topic: linux
topics:
- linux
tags:
- apache
- server
- security
---

Production Apache web servers need to be well configured as regards security and performance. Here below are some quick tips to make your servers more secure and performant.

First of all you need to verify whether you are using the **prefork** module:

```
apachectl -V | grep -i mpm
```

If prefork is enabled, you should see a line like this:

```
Server MPM:     prefork
```

If so, I wrote a simple script to calculate the number of **MaxClients** your server can support:

```bash
#!/bin/bash

TOTAL_MEMORY=$(grep "^MemTotal:" /proc/meminfo | awk '{print $2}')
MYSQL_MEMORY=$(ps aux | grep mysql | grep -v "grep" | grep "^mysql" | awk '{print $6}' | sort | head -n 1)
APACHE_MEMORY_PROCESSES=$(ps aux | grep 'apache' | grep -v "grep" | awk '{print $6}' | sort)

APACHE_INSTANCES=0
APACHE_TOTAL_MEMORY=0
for i in ${APACHE_MEMORY_PROCESSES}
do
    APACHE_TOTAL_MEMORY=$(( ${APACHE_TOTAL_MEMORY} + ${i} ))
    APACHE_INSTANCES=$(( ${APACHE_INSTANCES} + 1 ))
done
APACHE_MEMORY=$(( ${APACHE_TOTAL_MEMORY} / ${APACHE_INSTANCES} ))

TOTAL_MEMORY_MB=$(( ${TOTAL_MEMORY} / 1024 ))
MYSQL_MEMORY_MB=$(( ${MYSQL_MEMORY} / 1024 ))
APACHE_MEMORY_MB=$(( ${APACHE_MEMORY} / 1024 ))

LEFT_MEMORY=$(( ${TOTAL_MEMORY_MB} - ${MYSQL_MEMORY_MB} - 50 ))
MAX_CLIENT=$(( ${LEFT_MEMORY} / ${APACHE_MEMORY_MB} ))

echo "MaxClients=${MAX_CLIENT}"
```

Basically this number is calculated with this formula:

**(TOTAL_RAM - MYSQL_RAM - 50MB) / APACHE_RAM**

So, edit */etc/apache2/apache2.conf* on Debian/Ubuntu and */etc/httpd/conf/httpd.conf* on RedHat/CentOS and set the prefork section like this:

```
<IfModule prefork.c>
    StartServer 5
    MinSpareServers 5
    MaxSpareServers 10
    MaxClients 300            # value calculated
    MaxRequestPerChild 3000   # 3000 is a good number, avoid to leave it at 0
</IfModule>
```

Now set some parameters that affect security and performance.
Depending on your distribution they may already be set in the following files:

Debian/Ubuntu:

 - */etc/apache2/apache2.conf*
 - */etc/apache2/conf.d/security*

RedHat/CentOS:

 - */etc/httpd/conf/httpd.conf*
 - */etc/httpd/conf/extra/httpd-default.conf*

```
ServerTokens Prod
ServerSignature Off
HostnameLookups Off
Timeout 45
KeepAlive On
MaxKeepAliveRequests 100
KeepAliveTimeout 15
```

Now test the Apache configuration and, if all goes well, restart the web server:

```
apachectl configtest

/etc/init.d/httpd restart    # RedHat/CentOS
/etc/init.d/apache2 restart  # Debian/Ubuntu
```
