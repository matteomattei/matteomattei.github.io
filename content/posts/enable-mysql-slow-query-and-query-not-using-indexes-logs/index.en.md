---
title: Enable MySQL slow query and query not using indexes logs
seoTitle: Enable MySQL slow query and no-index query logs
description: "Find slow MySQL queries: enable the slow query log and the log of queries not using indexes in my.cnf, on Debian or Red Hat, then restart MySQL."
date: '2016-08-09'
url: /enable-mysql-slow-query-and-query-not-using-indexes-logs/
slug: enable-mysql-slow-query-and-query-not-using-indexes-logs
topic: linux
topics:
- linux
tags:
- mysql
- server
- debug
---

Sometimes, especially in production, it is important to monitor how your database is performing. In general, when you see that websites are loading slowly and/or there are high peaks of CPU/RAM on MySQL, a good idea is to enable the slow query log and the log of queries not using indexes. To do it, edit */etc/mysql/my.cnf* on Debian (and derivates) or */etc/my.cnf* on RedHat (and derivates) and add the following lines:

```
slow_query_log_file = /var/log/mysql/mysql-slow.log
slow_query_log = 1
long_query_time = 2
log_queries_not_using_indexes
```

Before restarting MySQL server, create the log file and set the correct permissions on it:

```
touch /var/log/mysql/mysql-slow.log
chown mysql.mysql /var/log/mysql/mysql-slow.log
```

Now you can restart MySQL server and check that the new log file (*/var/log/mysql/mysql-slow.log*) is correctly populated:

```
/etc/init.d/mysql restart
```

**NOTE**: I suggest keeping the slow query log enabled only while debugging because it consumes a lot of resources and, depending on your application code, the log file might become huge in just a few days.
