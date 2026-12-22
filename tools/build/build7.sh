#!/bin/bash
set -e
S=/tmp/claude-0/s/726407945954/scratchpad; P=$S/prep
cd $S/build-wt
git checkout -q --detach 68ec8a326409
git status --porcelain | head -3
ml() { c=$(git rev-parse $1); git show --format= $c > $S/ml.patch; git apply --index -C1 $S/ml.patch 2>/dev/null
  GIT_AUTHOR_NAME="$(git log -1 --format=%an $c)" GIT_AUTHOR_EMAIL="$(git log -1 --format=%ae $c)" GIT_AUTHOR_DATE="$(git log -1 --format=%ad --date=raw $c)" \
  GIT_COMMITTER_NAME="$(git log -1 --format=%cn $c)" GIT_COMMITTER_EMAIL="$(git log -1 --format=%ce $c)" GIT_COMMITTER_DATE="$(git log -1 --format=%cd --date=raw $c)" \
  git commit -q --no-verify -F <(printf '%s\n(cherry picked from commit %s)\n' "$(git log -1 --format=%B $c)" $c)
  git log -1 --format='%h %an <%ae> %ad | %cn %cd | %s'; }
eml() { d=$P/$1; git apply --index -C3 $d/patch 2>/dev/null
  an=$(sed -n 's/^Author: //p' $d/info); ae=$(sed -n 's/^Email: //p' $d/info); ad=$(sed -n 's/^Date: //p' $d/info); sj=$(sed -n 's/^Subject: //p' $d/info)
  GIT_AUTHOR_NAME="$an" GIT_AUTHOR_EMAIL="$ae" GIT_AUTHOR_DATE="$ad" GIT_COMMITTER_NAME="Marcelo Alencar" GIT_COMMITTER_EMAIL="marceloalencar@users.noreply.github.com" \
  git commit -q --no-verify -F <(printf '%s\n\n%s\n\nLink: https://lore.kernel.org/r/%s\n' "$sj" "$(cat $d/msg)" "$(cat $d/mid)")
  git log -1 --format='%h %an <%ae> %ad | %cn %cd | %s'; }
ml b650352dd3df; eml 2-mmp_camera; eml 3-gpiowake; ml 8f63795c60ef; eml 6-lcdclk; eml 7-sdclk; eml 8-dmaspin
