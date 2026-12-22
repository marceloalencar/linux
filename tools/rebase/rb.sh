#!/bin/bash
# usage: rb.sh [--commit-current]   ; runs in worktree $S/rb
S=/tmp/claude-0/s/726407945954/scratchpad; W=$S/rb; cd $W || exit 1
mkcommit() { # $1 = original commit; index must hold the new tree
  local C=$1 T P
  T=$(git write-tree) || return 1
  P="-p HEAD"; for p in $(git rev-list --parents -n1 $C | cut -d' ' -f3-); do P="$P -p $p"; done
  git cat-file commit $C | sed '1,/^$/d' > $S/rb_msg
  N=$(GIT_AUTHOR_NAME="$(git log -1 --format=%an $C)" GIT_AUTHOR_EMAIL="$(git log -1 --format=%ae $C)" GIT_AUTHOR_DATE="$(git log -1 --format=%ad --date=raw $C)" \
      GIT_COMMITTER_NAME="$(git log -1 --format=%cn $C)" GIT_COMMITTER_EMAIL="$(git log -1 --format=%ce $C)" GIT_COMMITTER_DATE="$(git log -1 --format=%cd --date=raw $C)" \
      git commit-tree $T $P -F $S/rb_msg) || return 1
  git reset -q --soft $N && git reset -q && echo "$C $N" >> $S/rb_map.txt
  sed -i 1d $S/rb_todo.txt
}
if [ "$1" = "--commit-current" ]; then mkcommit $(head -1 $S/rb_todo.txt) || exit 1; fi
while C=$(head -1 $S/rb_todo.txt); [ -n "$C" ]; do
  s=${C:0:12}
  if grep -qx $s $S/rb_skip.txt; then echo "$C SKIP" >> $S/rb_map.txt; sed -i 1d $S/rb_todo.txt; continue; fi
  M=""; [ $(git rev-list --parents -n1 $C | wc -w) -gt 2 ] && M="-m 1"
  if ! git cherry-pick --no-commit $M $C >/dev/null 2>$S/rb_err; then echo "CONFLITO em $s: $(git log -1 --format=%s $C)"; cat $S/rb_err | tail -5; git status --short | grep -v '^[MADR] ' | head; exit 2; fi
  if grep -qx $s $S/rb_fix.txt; then echo "CORRIGIR $s: $(git log -1 --format=%s $C)"; exit 3; fi
  mkcommit $C || exit 1
done
echo FIM
