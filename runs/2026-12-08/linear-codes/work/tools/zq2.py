import json,subprocess,sys,time
queries=['"codes over GF(4)"','"codes over GF(3)"','"linear code" AND "GF(4)"','"linear code" AND "GF(3)"','ternary linear code minimum distance','quaternary linear code minimum distance','punctured cyclic code lower bound','"new linear codes"','codetables','"best known linear codes"','"linear codes" AND "minimum distance" AND table','BCH code puncturing new record']
seen={}
for qi,q in enumerate(queries):
    for page in (1,2):
        fn=f'zq_{qi}_{page}.json'
        subprocess.run(['curl','-sS','-m','60','-G','-o',fn,'https://zenodo.org/api/records','--data-urlencode','q='+q,'--data-urlencode','sort=mostrecent','--data-urlencode','size=25','--data-urlencode',f'page={page}'])
        try: d=json.load(open(fn))
        except Exception as e: print('ERR',q,page); break
        hits=d.get('hits',{}).get('hits',[])
        for h in hits:
            m=h['metadata']
            if m.get('publication_date','')>='2026-06-01':
                seen[h['id']]=(m.get('publication_date'),m.get('title'),','.join(c.get('name','') for c in m.get('creators',[]))[:40],h.get('doi'))
        time.sleep(1.5)
        if len(hits)<25: break
for k,v in sorted(seen.items(),key=lambda kv:kv[1][0],reverse=True): print(k,'|',' | '.join(str(x) for x in v))
