---
title: Esportare una tabella MySQL in formato CSV con PHP
description: Un breve script PHP che esporta una tabella MySQL in un file CSV da aprire con Microsoft Excel, scritto con le vecchie funzioni mysql_*.
date: '2011-07-30'
url: /it/export-mysql-table-in-csv-format-using-php/
slug: export-mysql-table-in-csv-format-using-php
topic: programming
topics:
- programming
tags:
- linux
- mysql
- php
- backup
- dump
---
Il codice PHP seguente serve a esportare una tabella MySQL in formato CSV, in modo da poterla usare con MS Excel.

```php
<?php
$link = mysql_connect($mysql_host,$mysql_user,$mysql_pass) or die('Could not connect: '.mysql_error());
mysql_select_db($mysql_db,$link) or die('Could not select database: '.$mysql_db);

$query = "SELECT * FROM $tablename ORDER BY id";
$result = mysql_query($query) or die("Error executing query: ".mysql_error());
$row = mysql_fetch_assoc($result);
$line = "";
$comma = "";
foreach($row as $name => $value)
{
  $line .= $comma . '"' . str_replace('"', '""', $name) . '"';
  $comma = ";";
}
$line .= "\n";
$out = $line;

mysql_data_seek($result, 0);

while($row = mysql_fetch_assoc($result))
{
  $line = "";
  $comma = "";
  foreach($row as $value)
  {
    $line .= $comma . '"' . str_replace('"', '""', $value) . '"';
    $comma = ";";
  }
  $line .= "\n";
  $out.=$line;
}
header("Content-type: text/csv");
header("Content-Disposition: attachment; filename=listino.csv");
echo $out;
exit;
?>
```
