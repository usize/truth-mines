# Zenodo search helper: python3 -I zsearch.py "query" [pages] [allversions]
import sys, json, subprocess, urllib.parse, time, re, os
q = sys.argv[1]; pages = int(sys.argv[2]) if len(sys.argv) > 2 else 1
allv = len(sys.argv) > 3
os.makedirs('web/zenodo/search', exist_ok=True)
tot = None
for p in range(1, pages+1):
    par = {'q': q, 'sort': 'newest', 'size': 25, 'page': p}
    if allv: par['all_versions'] = 'true'
    url = 'https://zenodo.org/api/records?' + urllib.parse.urlencode(par)
    fn = 'web/zenodo/search/' + re.sub(r'[^A-Za-z0-9]+', '_', q)[:80] + f'_p{p}.json'
    subprocess.run(['curl', '-sS', '-m', '60', url, '-o', fn], check=False)
    try:
        d = json.load(open(fn))
        tot = d['hits']['total']
    except Exception as e:
        print('ERR', e, open(fn, errors='replace').read()[:200]); break
    for h in d['hits']['hits']:
        m = h['metadata']
        print(h['id'], h['created'][:16], '|', '; '.join(c['name'] for c in m.get('creators', []))[:40], '|', m['title'][:150])
    if p*25 >= tot: break
    time.sleep(1.5)
print('TOTAL', tot, 'for', q)
