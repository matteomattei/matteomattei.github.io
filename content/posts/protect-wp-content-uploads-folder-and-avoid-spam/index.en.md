---
title: How to protect wp-content/uploads folder in WordPress and avoid spam
seoTitle: Protect wp-content/uploads in WordPress and avoid spam
description: "Stop attackers from using your WordPress uploads folder to send spam: tighten permissions and block scripts in wp-content/uploads with .htaccess."
date: '2014-08-19'
url: /protect-wp-content-uploads-folder-and-avoid-spam/
slug: protect-wp-content-uploads-folder-and-avoid-spam
topic: linux
topics:
- linux
tags:
- linux
- wordpress
- email
- postfix
- security
- server
- spam
- apache
---
Usually the problem is not WordPress itself, but sometimes we install lots of plugins that come from little-known sources or are buggy, and they can compromise the entire server. So, after dozens of server maintenance sessions, I am going to summarize all the best practices I found.

 - If you have direct control of the admin area of WP you can restrict the filesystem permissions of the *uploads* folder to user and group only:

```
chmod o-w wp-content/uploads
```

 Remember that this way you will not be able to upload files from the admin area if the web server runs with *other* privileges.
 
 - Check the origin of all plugins and make sure to keep your WP installation up to date. In fact, attackers often use the latest vulnerabilities to attack your server!
 - Use a different user for each domain. This is a general best practice because if an attacker hacks your website, he will not be able to access all the other websites on the same server with the same credentials.
 - Deny the execution of scripts in the *uploads* folder using a special .htaccess file placed in *wp-content/uploads/*

```
<FilesMatch "\.(php|php5|php4|php3|pl|py|sh|cgi)$">
  order deny,allow
  deny from all
</FilesMatch>
```

This third rule is very important and saved me from bad headaches.
