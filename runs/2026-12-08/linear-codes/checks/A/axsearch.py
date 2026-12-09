# arXiv API search helper: python3 -I axsearch.py "search_query" [max]
import sys, subprocess, urllib.parse, re, os, time
q = sys.argv[1]; mx = sys.argv[2] if len(sys.argv) > 2 else '40'
url = 'http://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'sortBy': 'submittedDate', 'sortOrder': 'descending', 'max_results': mx})
fn = 'web/arxiv/search_' + re.sub(r'[^A-Za-z0-9]+', '_', q)[:80] + '.xml'
subprocess.run(['curl', '-sS', '-L', '-m', '60', url, '-o', fn])
t = open(fn, errors='replace').read()
tot = re.search(r'<opensearch:totalResults[^>]*>(\d+)', t)
print('TOTAL', tot.group(1) if tot else '?', 'for', q)
for e in re.findall(r'<entry>(.*?)</entry>', t, flags=re.S):
    i = re.search(r'<id>http://arxiv.org/abs/([^<]+)</id>', e).group(1)
    ti = re.sub(r'\s+', ' ', re.search(r'<title>(.*?)</title>', e, flags=re.S).group(1))
    pub = re.search(r'<published>([^<]+)', e).group(1)[:10]
    au = re.findall(r'<name>([^<]+)</name>', e)
    print(' ', i, pub, '|', ', '.join(au)[:50], '|', ti[:150])
