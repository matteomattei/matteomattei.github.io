---
title: Script to remove trailing tilde (~) from temporary files
seoTitle: Bash script to remove tilde (~) temporary files
description: A tiny bash script that deletes the backup files with a trailing tilde (~) left by Kate and other editors from a folder and its subfolders.
date: '2008-05-05'
url: /script-to-remove-trailing-tilde-from-temporary-files/
slug: script-to-remove-trailing-tilde-from-temporary-files
topic: linux
topics:
- linux
tags:
- bash
- linux
- tricks
---
Using kate or similar text editors, the temporary files that get saved have an annoying trailing tilde that I personally consider useless. I am used to being careful when I edit a file, so I don't need the *backups*. For this reason I developed this mini bash script to remove temporary files from a folder.

    #!/bin/bash
    rm `find $1 | grep "~$"`

I called the above file **rmm** and I put it in the /usr/bin/ folder.
To use it, just go to the folder where you have files with a trailing tilde and execute it:  

    $ rmm .

Or directly pass the folder as the first argument:

    $ rmm /home/matteo/src

This script is trivial and can obviously be improved. If you want to contribute, I will be happy to add your improvements.
