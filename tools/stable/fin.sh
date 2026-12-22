#!/bin/bash
# fin.sh "note" : finish the merge with a Conflicts list and a note
S=/tmp/claude-0/s/726407945954/scratchpad; cd $S/st/wt
export GIT_AUTHOR_NAME="Marcelo Alencar" GIT_AUTHOR_EMAIL="marceloalencar@users.noreply.github.com" GIT_COMMITTER_NAME="Marcelo Alencar" GIT_COMMITTER_EMAIL="marceloalencar@users.noreply.github.com"
files=$(git diff --name-only --diff-filter=U); [ -z "$files" ] && files=$(cat .git 2>/dev/null >/dev/null; git status --porcelain | awk '/^(UU|AA|DU|UD) /{print $2}')
if grep -q '^<<<<<<<\|^>>>>>>>' $(git diff --name-only --cached) 2>/dev/null; then echo "markers left"; exit 1; fi
t=$(git rev-parse --abbrev-ref MERGE_HEAD 2>/dev/null); msg=$(cat "$(git rev-parse --git-dir)/MERGE_MSG" | grep -v '^#' | sed '/^$/,$d')
{ echo "$msg"; echo; echo "Conflicts:"; for f in $CONF; do echo "	$f"; done; echo; echo "$1"; } > $S/st/msg.txt
git add $CONF && git commit -q -F $S/st/msg.txt && git log --oneline -1 | cat
