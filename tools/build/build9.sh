#!/bin/bash
set -e
S=/tmp/claude-0/s/726407945954/scratchpad; P=$S/prep2
cd $S/build-wt
for i in 1 2 3 4 5 6 7 8 9; do d=$P/$i
  ok=; for C in 3 2 1; do git apply --index -C$C $d/patch 2>/dev/null && { ok=1; break; }; done; [ -n "$ok" ] || { echo "FALHOU $i"; exit 1; }
  an=$(sed -n 's/^Author: //p' $d/info); ae=$(sed -n 's/^Email: //p' $d/info); ad=$(sed -n 's/^Date: //p' $d/info); sj=$(sed -n 's/^Subject: //p' $d/info)
  GIT_AUTHOR_NAME="$an" GIT_AUTHOR_EMAIL="$ae" GIT_AUTHOR_DATE="$ad" GIT_COMMITTER_NAME="Marcelo Alencar" GIT_COMMITTER_EMAIL="marceloalencar@users.noreply.github.com" \
  git commit -q --no-verify -F <(printf '%s\n\n%s\n\nLink: https://lore.kernel.org/r/%s\n' "$sj" "$(cat $d/msg)" "$(cat $d/mid)")
  git log -1 --format='%h %an | %cn | %s'
done
O=$(git rev-parse sm-t110-split); T=$(git rev-parse $O^{tree}); H=$(git rev-parse HEAD)
N=$(GIT_AUTHOR_NAME="$(git log -1 --format=%an $O)" GIT_AUTHOR_EMAIL="$(git log -1 --format=%ae $O)" GIT_AUTHOR_DATE="$(git log -1 --format=%ad --date=raw $O)" GIT_COMMITTER_NAME="$(git log -1 --format=%cn $O)" GIT_COMMITTER_EMAIL="$(git log -1 --format=%ce $O)" GIT_COMMITTER_DATE="$(git log -1 --format=%cd --date=raw $O)" git commit-tree $T -p $H < <(git cat-file commit $O | sed '1,/^$/d'))
cmp <(git cat-file commit $O | sed '1,/^$/d') <(git cat-file commit $N | sed '1,/^$/d') && echo "mensagem idêntica"
git diff --quiet $N sm-t110-android-3.4 && echo "árvore idêntica"
echo "NEW=$N"; echo "antes: $(git diff --shortstat $O~1 $O)"; echo "depois: $(git diff --shortstat $H $N)"
