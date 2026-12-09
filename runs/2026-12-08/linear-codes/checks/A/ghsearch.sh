#!/bin/sh
# GitHub repository search helper: ./ghsearch.sh "query"   (sorted by last update)
q=$(python3 -I -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))" "$1")
f="web/github/search_$(echo "$1" | tr -c 'A-Za-z0-9' '_' | cut -c1-70).json"
curl -sS -m 40 -H "Accept: application/vnd.github+json" "https://api.github.com/search/repositories?q=$q&sort=updated&order=desc&per_page=100" -o "$f"
python3 -I - "$f" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
if 'items' not in d: print('ERR',str(d)[:200]); sys.exit()
print('TOTAL',d['total_count'])
for r in d['items']:
    if r['full_name'].lower().startswith('usize/truth-mines'): continue
    print(r['full_name'],'| created',r['created_at'][:16],'| pushed',r['pushed_at'][:16],'|',(r['description'] or '')[:140])
PY
