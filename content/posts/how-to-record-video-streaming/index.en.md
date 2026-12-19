---
title: How to record video streaming
description: "Record an mms:// video stream to a file on Linux from the command line with mplayer -dumpstream: a single command that saves it as an AVI file."
date: '2008-04-07'
url: /how-to-record-video-streaming/
slug: how-to-record-video-streaming
topic: linux
topics:
- linux
tags:
- linux
- multimedia
- mplayer
- streaming
---
I often see beautiful streaming videos in a variety of formats, and some people trying to grab those videos without any concrete result. I want to share with you how to capture those streams and convert them to a more **usable** AVI format.

Well... the only thing to do is open a shell on Linux, check that mplayer is installed and run this simple command:

    $ mplayer "mms://url" -dumpstream -dumpfile video_out.avi

Where:

 - **mms://url** is the URL of the video stream.
 - **video_out.avi** is the output file of the recorded video.

That's all.

**Note:**  
This trick only works for streams playable with mplayer. For sites like YouTube or similar that encode video in Flash format, you can't do it.

**Disclaimer:**
*The licenses of some sites may not allow grabbing videos. So, please read the site's license carefully before recording any stream.*
