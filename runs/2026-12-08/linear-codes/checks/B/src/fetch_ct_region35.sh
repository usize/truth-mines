#!/bin/bash
# codetables.de cell pages around the claimed GF(3) and GF(5) cells (modification dates and credits)
out=/Users/Shared/eight-hours/c1208-dd708d/check/web/codetables/region35
mkdir -p $out
for k in 11 20 12 21; do for n in $(seq 190 243); do o=$out/q3_n${n}_k${k}.html; [ -s "$o" ] || { curl -sS -m 60 -A "Mozilla/5.0" "https://www.codetables.de/BKLC/BKLC.php?q=3&n=$n&k=$k" -o "$o"; sleep 0.4; }; done; done
for k in 8 12 9 13; do for n in $(seq 85 130); do o=$out/q5_n${n}_k${k}.html; [ -s "$o" ] || { curl -sS -m 60 -A "Mozilla/5.0" "https://www.codetables.de/BKLC/BKLC.php?q=5&n=$n&k=$k" -o "$o"; sleep 0.4; }; done; done
echo done > $out/DONE
