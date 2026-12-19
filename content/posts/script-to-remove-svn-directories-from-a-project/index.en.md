---
title: Script to remove .svn directories from a project
description: A small bash script that recursively deletes every .svn directory from a Subversion working copy, for when you cannot run svn export.
date: '2008-06-29'
url: /script-to-remove-svn-directories-from-a-project/
slug: script-to-remove-svn-directories-from-a-project
topic: linux
topics:
- linux
tags:
- bash
- linux
- svn
- tricks
---
When you want to distribute your own sources without any .svn directories, it is sufficient to create an export of the project with this command:  

```
svn export svn://path_to_repository projectname
```

But often I don't have access to the repository, so I remove every **.svn** directory by hand.

For a couple of directories it is not a problem, but today I have a big project with hundreds of directories, so I created a little script to help me:

```
find . -type d -name .svn -exec rm -r '{}' \;
```

Replace "." with your root folder.
