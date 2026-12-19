---
title: Keep your websites protected with Maldet
description: "Protect your websites from malware with Linux Malware Detect (maldet): install it, configure it and scan the web server every day from cron."
date: '2016-08-09'
url: /keep-your-websites-protected-with-maldet/
slug: keep-your-websites-protected-with-maldet
topic: linux
topics:
- linux
tags:
- maldet
- server
- web
- security
---

The LMD (Linux Malware Detect) also called *maldet* is a malware scanner developed by [rfxn.com](https://www.rfxn.com) for Linux, released under the GNU GPLv2 license, that is designed around the threats faced in shared hosted environments.

This guide shows you how to install, configure and run maldet once a day in a cronjob.

First of all download the latest version of maldetect, decompress and install it:

```
cd /usr/local/src
wget http://www.rfxn.com/downloads/maldetect-current.tar.gz
tar -zxvf maldetect-current.tar.gz
cd maldetect-*
./install.sh
```

Now edit the configuration file */usr/local/maldetect/conf.maldet* and set the following values:

```
email_alert="1"
email_addr="your-email@example.com"
quarantine_hits="1"
quarantine_clean="1"
default_monitor_mode="/path/to/monitor"
```

The default monitor_mode is used by **inotify** in case you want real-time protection, otherwise you can rely only on the cronjob that is already configured in */etc/cron.daily*.

For real-time protection start the maldet inotify monitor: ```/etc/init.d/maldet start```

Now update malware definitions and run your first scan:

```
maldet -d                  # update the program
maldet -u                  # update malware definitions
maldet -a /path/to/scan    # scan all files in the path
```

The last command might take a lot of time depending on the number of files to analyze.
