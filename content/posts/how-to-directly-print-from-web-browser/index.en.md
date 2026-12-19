---
title: How to directly print from web browser
description: "Print from a web page without the print dialog: a server-side lpr call with CUPS, or Chrome and Firefox options for silent printing, pros and cons."
date: '2014-07-21'
url: /how-to-directly-print-from-web-browser/
slug: how-to-directly-print-from-web-browser
topic: linux
topics:
- linux
tags:
- print
- web
- browser
---

Fortunately, web browsers have been designed to protect the client environment from executing client processes and accessing client resources. However, sometimes this limitation is too strict and does not let us do some simple things, like printing a document directly without opening an intermediate print pop-up.

I searched Google for a long time and ran several tests before summarizing all the possibilities I found. There is no single way to achieve it and every option has some pros and cons depending on the environment and conditions you have.

Direct printing using a system call
-----------------------------------

## Requirements:

 - A web server installed (I only consider a Linux server).
 - A printer directly connected to the web server.

## Pros:

 - You have full control of the printer parameters.
 - This option allows you to use any browser.
 - You can print a file or a document without creating a web layout for it.

## Cons:

 - You can use the application only on the same PC that holds the web server (and the printer).
 - At best, you can install the web application on the company server with a network printer.

## Details:
The idea here is to have a web server running for example Apache and PHP (but any other server-side language would be OK). On the same PC a printer is connected and configured using CUPS (on Linux). When a user clicks a button or a link in the web page, a PHP script executes a system() call to **lpr** that creates one or more print jobs depending on the number of documents passed.

```php
<?php
function print_labels($files)
{
        $cmd = '/usr/bin/lpr -PDYMO_LabelWriter_450_Turbo -o PageSize=w102h252.1 -o PageRegion=w102h252.1 -o landscape -o page-left=10 -o page-top=10 -o page-right=0 -o page-bottom=0 -o Resolution=300dpi -o cupsDarkness=Normal -o scaling=100 '.$files;
        $output = system($cmd, $ret);

        if($ret!=0 || $output!='')
        {
                return 'ERR ['.$ret.']: '.$output;
        }

        $cmd = '/usr/bin/lpq -PDYMO_LabelWriter_450_Turbo | head -n1 | grep -q "is ready$"';
        $idx=0;
        while(TRUE)
        {
                $output = system($cmd, $ret);
                if($idx > 120 && $ret!=0)
                        return $output;
                if($ret==0)
                        return TRUE;
                sleep(1);
                $idx++;
        }
        return TRUE;
}
?>
```

The function above accepts a string of documents (space separated), sends a printer command and then polls the printer queue (the spooler) using the **lpd** command and waits for the printer to return *ready*. Just for reference, the above function is a snippet of code I used to print barcodes with a Dymo LabelWriter 450 Turbo and 99012 paper labels.

<div class="embed-container">
<iframe src="https://www.youtube-nocookie.com/embed/eFkj4FVTaow?rel=0" title="Video: printing directly from the web browser" loading="lazy" style="border-width:0;" allowfullscreen></iframe>
</div>


Direct printing using browser options
-------------------------------------

## Requirements:

 - A compatible web browser (Firefox or Chrome).
 - Direct access to the user's browser.

## Pros:

 - You don't need to have a web server running on the same machine.
 - The web application can be remote.
 - You can print what you see in the browser using just HTML and CSS.

## Cons:

 - You need to create a web layout for a document with HTML and CSS.
 - You don't have access to all printer options.
 - Limited number of supported browsers.
 - You must have access to the web browser to change configuration.

## Details:
In this case we have to modify the preferences of the web browser and/or execute it in a particular mode (like kiosk mode for example). As you know, every browser has a different configuration... From the web side we can use the JavaScript ```window.print()``` function. Use the following instructions based on the web browser you are using:

 1. **Chrome**
 You need to have Chrome version 18.0.1 or higher. From Chrome, open a new tab and type ```info:config``` then make sure the *Disable Print Preview* flag is NOT enabled (Print preview must be enabled for Kiosk Printing to work). Now set your application as the default page to open when Chrome launches and then close the browser. Now you have to run Chrome in kiosk mode. To do so, just append ```--kiosk --kiosk-printing``` to the Chrome executable. Chrome should now start in kiosk mode (full-screen) and from here you should be able to print directly from the browser.

 2. **Firefox**
 In Firefox open a new tab and type ```about:config``` in the address bar. Then right click on the white space and select *NEW* > *BOOLEAN* and in the text box that appears type ```print.always_print_silent```, hit OK and then select ```true```. This procedure writes a line to *prefs.js* file (on Windows) or *user.js* file on Linux and the next time you start the browser, any JavaScript print(); function will print directly to the printer using the currently configured print settings.

You can use the following test page to try direct printing using browser options:

```html
<!DOCTYPE html>
<html lang="en">
<head>
	<title>Print this page example</title>
</head>
<body>
	<h1>Print this page example</h1>
	<p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Cras consequat pretium quam in commodo. Morbi non bibendum turpis, id sodales ipsum. Mauris fermentum eget dui ac suscipit. Vestibulum feugiat tempus neque sed accumsan. Vestibulum ante ipsum primis in faucibus orci luctus et ultrices posuere cubilia Curae; Cras lacinia ac tellus quis suscipit. Nulla facilisi. Sed dapibus nibh sapien, eu lobortis dolor imperdiet sit amet. Vestibulum ut faucibus augue. Cras placerat nisi id dui suscipit, quis vehicula erat tincidunt. Quisque et felis eget dui congue ultricies vel in nunc. Praesent sollicitudin velit mi. Mauris justo magna, vehicula bibendum viverra at, aliquet vel lectus. Mauris adipiscing in nunc in pulvinar. Nullam metus nunc, facilisis nec rutrum sit amet, vehicula eu turpis. Praesent consectetur, lorem ac suscipit rutrum, ante felis mollis tellus, a viverra ipsum urna ut sapien. Nam ipsum justo, ullamcorper id ante id, pharetra posuere leo. Ut a semper dolor. Sed venenatis arcu vel interdum accumsan. Vivamus eget tortor a quam vulputate pretium. Praesent accumsan consectetur molestie. Curabitur leo enim, adipiscing sed venenatis non, interdum sed libero. Nullam tempor eros id risus mollis, quis ornare diam varius. In rutrum at leo et auctor. Vivamus non turpis ac arcu fringilla blandit. Cras cursus tincidunt nunc sed mollis. Fusce a facilisis dolor, vitae pellentesque dui. Proin aliquam erat eu nisi lobortis commodo. Donec congue mollis magna sed cursus. Sed et ligula neque. Nunc commodo nisi ante, porttitor vestibulum eros tincidunt ut. Duis non adipiscing augue. Vestibulum dictum ut nunc iaculis hendrerit. Integer placerat sagittis est vel tempor. Pellentesque at ligula ac lectus fringilla auctor scelerisque volutpat tortor. Suspendisse non cursus est. Quisque sed nunc at lacus aliquet porta blandit sed libero. Donec pharetra nec massa id molestie. Aliquam laoreet commodo sapien non porttitor. Curabitur at porta orci. Etiam at pellentesque mi. Morbi tincidunt cursus placerat. In id neque risus. Suspendisse id euismod libero. Phasellus blandit dignissim velit, sed fermentum elit elementum a. Ut venenatis, quam quis lobortis fermentum, libero urna facilisis augue, et varius metus magna et purus. Curabitur a nunc leo. Maecenas elementum nec lacus sed luctus. Aliquam elementum tellus tortor, convallis sollicitudin diam condimentum quis. Vivamus dignissim dui eget sapien tempor, sed dictum nulla consequat. Curabitur ac ipsum vitae justo posuere varius. Aenean cursus felis quis libero tincidunt, at laoreet turpis ornare. Phasellus facilisis dignissim quam sit amet condimentum. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Donec scelerisque, mauris at viverra mollis, nisl sapien bibendum nibh, id rhoncus massa enim quis massa. Vestibulum nec quam eros. Aliquam tortor massa, ornare vitae rutrum sit amet, porta viverra neque. Class aptent taciti sociosqu ad litora torquent per conubia nostra, per inceptos himenaeos. Sed eget urna ante. Aliquam quis mauris sed tellus venenatis convallis eu sollicitudin augue. Duis lectus purus, convallis non tortor ac, malesuada lacinia magna.</p>
	<button onclick="javascript:window.print();">Print this page</button>
</body>
</html>
```

