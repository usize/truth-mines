#!/bin/sh
# fetch codetables.de entries for every claimed cell (q n k parsed from file names)
for f in ../claim/codes/*.txt; do
  b=$(basename "$f" .txt)
  q=$(echo "$b" | sed -E 's/gf([0-9]+)_n([0-9]+)_k([0-9]+)_d([0-9]+)/\1/')
  n=$(echo "$b" | sed -E 's/gf([0-9]+)_n([0-9]+)_k([0-9]+)_d([0-9]+)/\2/')
  k=$(echo "$b" | sed -E 's/gf([0-9]+)_n([0-9]+)_k([0-9]+)_d([0-9]+)/\3/')
  o="web/bklc_${q}_${n}_${k}.html"
  [ -s "$o" ] || { curl -sS -m 40 -A "Mozilla/5.0" "https://www.codetables.de/BKLC/BKLC.php?q=$q&n=$n&k=$k" -o "$o"; sleep 1; }
done
date -u
