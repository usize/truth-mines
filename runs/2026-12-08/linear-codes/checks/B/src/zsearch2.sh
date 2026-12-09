#!/bin/bash
cd /Users/Shared/eight-hours/c1208-dd708d/check
i=0
while IFS= read -r qy; do
  i=$((i+1))
  for pg in 1 2 3 4 5 6 7 8; do
    f=web/zsearch2/t${i}_p$pg.json
    curl -sS -m 60 -A "curl/8.5.0" -G "https://zenodo.org/api/records" --data-urlencode "q=$qy" --data-urlencode "sort=newest" --data-urlencode "size=25" --data-urlencode "page=$pg" -o $f
    echo "$(date -u +%H:%M:%S)|$i|$pg|$qy" >> web/zsearch2/queries.log
    n=$(python3 -I -c "
import json
try: print(len(json.load(open('$f'))['hits']['hits']))
except Exception: print(-1)")
    sleep 4
    [ "$n" = 25 ] || break
  done
done <<'QQ'
("linear code" OR "linear codes") AND created:[2026-08-01 TO 2026-12-31]
(codetables OR Grassl) AND created:[2026-06-01 TO 2026-12-31]
("minimum distance") AND (ternary OR quaternary OR "GF(3)" OR "GF(4)" OR "GF(5)") AND created:[2026-06-01 TO 2026-12-31]
(punctured OR puncturing) AND (cyclic OR BCH) AND created:[2026-01-01 TO 2026-12-31]
("best known" OR "best-known" OR record) AND ("linear code" OR "linear codes") AND created:[2025-01-01 TO 2026-12-31]
QQ
