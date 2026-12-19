---
title: Show Git branch name on shell prompt
description: Show the current Git branch in your Bash prompt by setting PS1 in ~/.bashrc, so you always know which branch you are on when you switch folders.
date: '2020-12-24'
url: /show-git-branch-name-on-shell-prompt/
slug: show-git-branch-name-on-shell-prompt
topic: linux
topics:
- linux
tags:
- git
- bash
- shell
- linux
---

Maintaining multiple git repositories might become a mess, especially if you often switch from one folder to another and if you are used to work on different branches. Basically you have to type `git branch` in the terminal every time to make sure you are working on the correct working copy.

If your OS is Linux (or macOS) and you have Bash installed, you can customize the Bash prompt to always show the current branch name in your working directory.

First of all, ensure your default shell is **/bin/bash**

```
matteo@barracuda ~ $ echo $SHELL
/bin/bash
```

Then edit _~/.bashrc_ file and add the following lines at the bottom:

```
parse_git_branch() {
     git branch 2> /dev/null | sed -e '/^[^*]/d' -e 's/* \(.*\)/(\1)/'
}

PS1="\u@\h \[\e[32m\]\w \[\e[91m\]\$(parse_git_branch)\[\e[00m\]$ "
```

Basically we added the **parse_git_branch()** function which prints out the current git branch (if you are in a git project) and then reset the PS1 variable (the Bash prompt) calling the previously defined function.

Now you have to enable the new configuration by typing the following or by logging in again:

```
matteo@barracuda ~ $ . ~/.bashrc
```

Let's try and see how it looks:

```
matteo@barracuda ~ $ cd src/myproject
matteo@barracuda ~/src/myproject (master)$
```

That's all! If you want to change colors or other PS1 parameters you can refer to the following resources:

- [Bash colors and formatting](https://misc.flogisoft.com/bash/tip_colors_and_formatting)
- [PS1 syntax variables](https://ss64.com/bash/syntax-prompt.html)
