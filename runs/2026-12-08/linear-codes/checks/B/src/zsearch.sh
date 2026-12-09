#!/bin/bash
# Zenodo searches, newest first, 2 pages of 25
cd /Users/Shared/eight-hours/c1208-dd708d/check
i=0
while IFS= read -r qy; do
  i=$((i+1))
  for pg in 1 2; do
    curl -sS -m 60 -A "curl/8.5.0" -G "https://zenodo.org/api/records" --data-urlencode "q=$qy" --data-urlencode "sort=newest" --data-urlencode "size=25" --data-urlencode "page=$pg" -o web/zsearch/s${i}_p$pg.json
    echo "$(date -u +%H:%M:%S)|$i|$pg|$qy" >> web/zsearch/queries.log
    sleep 4
  done
done <<'QQ'
codetables
"linear codes" "GF(3)"
"linear codes" "GF(4)"
"linear code" "GF(5)"
"best known linear codes"
Grassl linear code minimum distance lower bound
punctured cyclic code linear codes minimum distance
ternary linear code minimum distance record
quaternary linear code minimum distance record
"new linear codes"
BKLC linear code
punctured BCH code
"linear code" "over GF(3)"
"linear code" "over GF(4)"
"minimum distance" "lower bound" "linear codes" 2026
codetables.de GF(4)
codetables.de GF(3)
quasi-cyclic code "GF(4)" minimum distance
"[242,"
"[255," GF(4) code
QQ
