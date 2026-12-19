---
title: How to resolve the audio distortion in Skype on Ubuntu 13.04 and previous versions
seoTitle: Fix Skype audio distortion on Ubuntu 13.04 and earlier
description: Fix crackling, distorted Skype audio on Ubuntu 13.04 and earlier by changing one line in the PulseAudio file /etc/pulse/default.pa and rebooting.
date: '2013-07-07'
url: /how-to-resolve-the-audio-distortion-in-skype-on-ubuntu-13-04-and-previous-versions/
slug: how-to-resolve-the-audio-distortion-in-skype-on-ubuntu-13-04-and-previous-versions
topic: linux
topics:
- linux
tags:
- audio
- skype
- ubuntu
---
If you have problems with Skype audio on Ubuntu (distortion, crackling, noise...) the simplest way to get it fixed is to edit the file */etc/pulse/default.pa*, change one line and restart the system.

From:
```
load-module module-udev-detect use_ucm=0
```

To:
```
load-module module-udev-detect use_ucm=0 tsched=0
```

For simplicity, you can run the following command, which does the whole job:

```
sudo sed -i "{s/^load-module module-udev-detect use_ucm=0$/load-module module-udev-detect use_ucm=0 tsched=0/g}" /etc/pulse/default.pa
```

Now restart the system and the Skype audio should work fine!
