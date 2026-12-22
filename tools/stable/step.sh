#!/bin/bash
# merge stable tags one by one until a conflict
S=/tmp/claude-0/s/726407945954/scratchpad; cd $S/st/wt
export GIT_AUTHOR_NAME="Marcelo Alencar" GIT_AUTHOR_EMAIL="marceloalencar@users.noreply.github.com" GIT_COMMITTER_NAME="Marcelo Alencar" GIT_COMMITTER_EMAIL="marceloalencar@users.noreply.github.com"
for n in $(seq 68 113); do
  t=v3.4.$n
  git merge-base --is-ancestor $t HEAD && continue
  if git -c rerere.enabled=false merge -q --no-ff --no-edit -m "Merge tag '$t' into sm-t110-stable" $t >/dev/null 2>&1; then
    echo -n "ok $t "
    if ! PATH=$S/pbin:$PATH make O=$S/st/out ARCH=arm CROSS_COMPILE=$S/tc/bin/arm-eabi- -j4 > $S/st/b_$n.log 2>&1 </dev/null; then
      echo "BUILD FAILED $t"; grep -E 'error:' $S/st/b_$n.log | head; exit 2
    fi
    echo built
  else
    echo "CONFLICT $t"; git diff --name-only --diff-filter=U; exit 1
  fi
done
echo DONE
