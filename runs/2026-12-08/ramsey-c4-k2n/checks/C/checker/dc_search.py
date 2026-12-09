#!/usr/bin/env python3
"""DataCite + arXiv API searches; prints compact hit lists.  Usage: dc_search.py OUTDIR"""
import sys, json, urllib.request, urllib.parse, time, re, os
out = sys.argv[1]
def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research script)'})
    try:
        return urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'replace')
    except Exception as e:
        return 'ERROR %s' % e
dc_queries = [
 'titles.title:(ramsey AND "K_{2,19}")',
 'descriptions.description:("K_{2,19}")',
 'descriptions.description:("K_{2,2}" AND "K_{2,19}")',
 'titles.title:(ramsey AND quadrilateral)',
 'titles.title:(ramsey AND "C_4" AND "K_{2,n}")',
 'titles.title:(ramsey AND C4 AND bipartite)',
 'descriptions.description:(ramsey AND "28/29")',
 'descriptions.description:(ramsey AND "R(C4" AND "K_{2")',
 'descriptions.description:(ramsey AND "C_4" AND "K_{2,n}") AND publicationYear:[2025 TO 2026]',
 'descriptions.description:(ramsey AND polarity AND "K_{2") AND publicationYear:[2020 TO 2026]',
 'titles.title:(ramsey AND "complete bipartite") AND publicationYear:[2025 TO 2026]',
 'titles.title:(ramsey AND "K_{2,n}")',
 'titles.title:("ramsey numbers" AND (cells OR cell)) AND publicationYear:2026',
 'descriptions.description:("R(K_{2,2}, K_{2,19})" OR "R(C_4, K_{2,19})" OR "R(C4, K_{2,19})" OR "r(C_4,K_{2,19})")',
 'descriptions.description:(ramsey AND "K_{2,19}")',
 'descriptions.description:(ramsey AND "Harborth" AND "Mengersen") AND publicationYear:[2024 TO 2026]',
]
for i, q in enumerate(dc_queries):
    url = 'https://api.datacite.org/dois?query=' + urllib.parse.quote(q) + '&page%5Bsize%5D=25&sort=-created'
    t = get(url)
    open(os.path.join(out, 'datacite', 'q%02d.json' % i), 'w').write(t)
    print('== DataCite:', q)
    try:
        d = json.loads(t)
        print('   total', d['meta']['total'])
        for r in d['data'][:25]:
            a = r['attributes']
            print('   %s | %s | %s | %s' % (a['doi'], (a.get('registered') or '')[:10],
                  '; '.join(c.get('name', '') for c in a.get('creators', [])[:3])[:40],
                  (a['titles'][0]['title'] if a.get('titles') else '')[:130]))
    except Exception as e:
        print('   parse error', e, t[:200])
    time.sleep(1)
ax_queries = [
 'all:"K_{2,19}"',
 'abs:Ramsey AND abs:"C_4" AND abs:"K_{2,n}"',
 'abs:Ramsey AND abs:quadrilateral AND abs:bipartite',
 'ti:Ramsey AND ti:"K_{2,n}"',
 'abs:Ramsey AND abs:"polarity graph" AND abs:"K_{2',
 'abs:Ramsey AND abs:"C_4" AND abs:"complete bipartite"',
 'abs:"Ramsey number" AND abs:quadrilateral AND abs:"K_{2',
 'ti:Ramsey AND ti:quadrilateral',
 'abs:Ramsey AND abs:"4-cycle" AND abs:"K_{2,',
 'abs:"Ramsey numbers" AND abs:"Erd\\H{o}s-R\\\'enyi" AND abs:"C_4"',
]
for i, q in enumerate(ax_queries):
    url = 'http://export.arxiv.org/api/query?search_query=' + urllib.parse.quote(q) + '&start=0&max_results=30&sortBy=submittedDate&sortOrder=descending'
    t = get(url)
    open(os.path.join(out, 'arxiv', 'q%02d.xml' % i), 'w').write(t)
    print('== arXiv:', q)
    ents = re.findall(r'<entry>(.*?)</entry>', t, re.S)
    print('   hits shown', len(ents), ('' if not t.startswith('ERROR') else t[:100]))
    for e in ents:
        idm = re.search(r'<id>(.*?)</id>', e); ti = re.search(r'<title>(.*?)</title>', e, re.S); pu = re.search(r'<published>(.*?)</published>', e)
        print('   %s | %s | %s' % (idm.group(1).split('/abs/')[-1], pu.group(1)[:10], re.sub(r'\s+', ' ', ti.group(1))[:120]))
    time.sleep(3)
