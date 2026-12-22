#!/bin/bash
cd /tmp/claude-0/s/726407945954/scratchpad/st/wt
export GIT_AUTHOR_NAME="Marcelo Alencar" GIT_AUTHOR_EMAIL="marceloalencar@users.noreply.github.com" GIT_COMMITTER_NAME="Marcelo Alencar" GIT_COMMITTER_EMAIL="marceloalencar@users.noreply.github.com"
git commit -q -a -F - && git log --oneline -1 | cat
