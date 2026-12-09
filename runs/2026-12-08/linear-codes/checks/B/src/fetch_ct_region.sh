#!/bin/bash
# fetch codetables.de GF(4) cell pages for k=7..16, n=176..256 (to see which cells cite which constructions / dates)
out=/Users/Shared/eight-hours/c1208-dd708d/check/web/codetables/region4
mkdir -p $out
for k in 7 10 11 14 15 8 9 12 13 16; do
  for n in $(seq 176 256); do
    o=$out/q4_n${n}_k${k}.html
    [ -s "$o" ] || { curl -sS -m 60 -A "Mozilla/5.0" "https://www.codetables.de/BKLC/BKLC.php?q=4&n=$n&k=$k" -o "$o"; sleep 0.4; }
  done
done
echo done > $out/DONE
