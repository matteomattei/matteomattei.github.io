---
title: CodeSourcery G++ for ColdFire on openSUSE 10.3 and some problems during IDE installation
seoTitle: "CodeSourcery G++ for ColdFire on openSUSE 10.3: IDE problems"
description: If you have problems running the CodeSourcery G++ compiler for ColdFire on openSUSE, this article explains how to solve them
date: '2008-06-26'
url: /codesourcery-g_for-coldfire-on-opensuse-10-3-and-some-problems-during-ide-installation/
slug: codesourcery-g_for-coldfire-on-opensuse-10-3-and-some-problems-during-ide-installation
topic: linux
topics:
- linux
tags:
- embedded
- linux
- opensuse
---
These days at work we are evaluating whether to buy a ColdFire cross-compiler IDE developed by CodeSourcery G++. The development environment is substantially Eclipse optimized for that cross-compiler. During installation of the package we discovered a lot of problems running the IDE installation and the following license installation.

From the official site you must download the *.bin package that contains everything needed, but after running it we always got this error:

```
eclipse.bin: xcb_xlib.c:52: xcb_xlib_unlock: Assertion `c->xlib.lock’ failed
```

To solve this issue it is sufficient to insert this line into *~/.bashrc*:

```
export LIBXCB_ALLOW_SLOPPY_LOCK=1
```

and reload the file:

```
source ~/.bashrc
```

Well, proceed with the installation and complete it. At the end a license wizard should be prompted, but it never appeared for us, maybe because of some problem with the MAC address of our virtual machine (we work under VMware). So, we prepared a new computer with native Linux and took it off the net (probably the evaluation license file is downloaded directly from the Internet during installation), waited for the wizard to appear, downloaded the license from the CodeSourcery site by hand and imported it into the wizard itself.

Only after all these fixes and attempts were we finally able to work with the new development environment. Unfortunately, using it we discovered that sometimes Eclipse crashes for no apparent reason, and we have not yet understood why.
