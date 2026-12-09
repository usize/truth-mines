#!/bin/bash
cd /Users/Shared/eight-hours/c1208-dd708d/check
i=0
while IFS= read -r qy; do
  i=$((i+1))
  curl -sS -m 90 -A "curl/8.5.0" -G "https://export.arxiv.org/api/query" --data-urlencode "search_query=$qy" --data-urlencode "sortBy=submittedDate" --data-urlencode "sortOrder=descending" --data-urlencode "max_results=60" -o web/arxiv/search/a$i.xml
  echo "$(date -u +%H:%M:%S)|$i|$qy" >> web/arxiv/search/queries.log
  sleep 4
done <<'QQ'
all:"new linear codes"
all:"best known linear codes"
all:codetables
all:"record-breaking" AND all:"linear codes"
abs:punctured AND abs:cyclic AND abs:"new codes"
all:"Grassl" AND abs:"linear codes" AND abs:new
abs:"quasi-twisted" AND abs:"new" AND abs:codes
abs:constacyclic AND abs:"new linear codes"
abs:"ternary" AND abs:"linear codes" AND abs:"best known"
abs:"quaternary" AND abs:"linear codes" AND abs:"best known"
abs:"minimum distance" AND abs:"lower bound" AND abs:"Grassl"
abs:"better parameters" AND abs:"linear codes" AND abs:"tables"
abs:"BKLC"
abs:"new codes" AND abs:"GF(4)"
abs:"new codes" AND abs:"GF(3)"
abs:"new codes" AND abs:"GF(5)"
abs:"puncturing" AND abs:"BCH" AND abs:"best known"
abs:"linear codes" AND abs:"improve" AND abs:"best-known" AND cat:cs.IT
QQ
