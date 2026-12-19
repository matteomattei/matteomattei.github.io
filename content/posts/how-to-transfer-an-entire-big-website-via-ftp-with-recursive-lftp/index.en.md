---
title: How to transfer an entire website via FTP with recursive lftp
seoTitle: Transfer an entire website via FTP with recursive lftp
description: This article shows how to perform an FTP transfer of an entire website from server to server using the command line
date: '2009-01-12'
url: /how-to-transfer-an-entire-big-website-via-ftp-with-recursive-lftp/
slug: how-to-transfer-an-entire-big-website-via-ftp-with-recursive-lftp
topic: linux
topics:
- linux
tags:
- linux
- ftp
- tricks
---
These days I have to transfer some big websites from one server to another and the only way to do it was an FTP connection, because the destination server did not provide any other type of access. Because the number of files was big (about 12GB), I created a little script to use with **lftp** opened in a **screen session**, so as not to keep the terminal busy *for days*.

So I created a script called *sendfiles.sh* with the following content:

```
set ftp:ssl-allow no
open -u username,password example.com
mirror -c -R /source-path /destination-path
quit
```

Where the following fields are respectively:

**username**: user name for FTP access  
**password**: password for FTP access  
**example.com**: FTP destination server  
**source-path**: source path on the local server  
**destination-path**: remote path on the FTP server (where / is the FTP root dir)

To run the script it is sufficient to open a **screen session** (if you want to leave the process in the background on the source server) and issue this command:

```
lftp -f sendfiles.sh
```
