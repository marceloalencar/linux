#!/bin/bash
# show.sh <commit> : diff3 conflict hunks of replaying commit onto current head
R=/tmp/claude-0/s/726407945954/scratchpad/rb; c=$1
head=$(python3 -c "import json;print(json.load(open('$R/state.json'))['head'])")
p=$(git rev-parse $c^)
out=$(git merge-tree --write-tree --merge-base=$p $head $c)
echo "$out" | sed -n '2,/^$/p' | awk -F'\t' '{print $2}' | sort -u | while read f; do [ -z "$f" ] && continue
  mkdir -p $R/w/$(dirname $f); git show $head:$f > $R/w/$f; git show $p:$f > $R/w/$f.base 2>/dev/null; git show $c:$f > $R/w/$f.theirs
  git merge-file --diff3 -L ours -L base -L theirs $R/w/$f $R/w/$f.base $R/w/$f.theirs; echo "== $f (conflitos: $?)"; grep -n -A${2:-30} '^<<<<<<<' $R/w/$f | head -${3:-80}
done
