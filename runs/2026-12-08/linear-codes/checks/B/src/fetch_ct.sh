#!/bin/bash
# fetch codetables.de entry for each claimed cell and its neighbours
out=/Users/Shared/eight-hours/c1208-dd708d/check/web/codetables
for f in /Users/Shared/eight-hours/c1208-dd708d/claim/codes/*.txt; do
  b=$(basename "$f" .txt)
  q=$(echo $b | sed -E 's/gf([0-9]+)_n([0-9]+)_k([0-9]+)_d([0-9]+)/\1/')
  n=$(echo $b | sed -E 's/gf([0-9]+)_n([0-9]+)_k([0-9]+)_d([0-9]+)/\2/')
  k=$(echo $b | sed -E 's/gf([0-9]+)_n([0-9]+)_k([0-9]+)_d([0-9]+)/\3/')
  o=$out/q${q}_n${n}_k${k}.html
  [ -s "$o" ] || { curl -sS -m 60 -A "Mozilla/5.0" "https://www.codetables.de/BKLC/BKLC.php?q=$q&n=$n&k=$k" -o "$o"; echo "$(date -u +%H:%M:%S) $q $n $k" >> $out/fetchlog.txt; sleep 1; }
done
