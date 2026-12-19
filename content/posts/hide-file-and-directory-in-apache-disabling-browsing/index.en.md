---
title: Hide files and directories in Apache by disabling browsing
seoTitle: "Hide files and directories in Apache: disable browsing"
description: "Stop Apache from listing the files of a directory that has no index page: disable browsing with Options -Indexes in httpd.conf or in .htaccess."
date: '2008-05-14'
url: /hide-file-and-directory-in-apache-disabling-browsing/
slug: hide-file-and-directory-in-apache-disabling-browsing
topic: linux
topics:
- linux
tags:
- apache
- linux
- tricks
---
If you want to disable file and directory browsing on your Apache web server in order to prevent users from viewing the content of a directory (if no index.php/index.html is present), you need to modify the Apache configuration a little or add a new statement in the *.htaccess* file.

I will show you how to do it in both cases:

 1.  **Apache configuration: httpd.conf/virtual-hosts**  
Edit your virtualhost by adding these lines:

```
<Directory "/home/httpd/html/mydomain/files">
    Options -Indexes
</Directory>
```

 2.  **.htaccess**  
Add this line to the .htaccess file:

```
Options -Indexes
```

In the first case you need to restart the Apache server.
