import json,sys
d=json.load(open(sys.argv[1]))
cl={(6,7,3):216,(6,8,3):864,(6,8,4):144,(6,9,3):3888,(6,9,4):648,(6,9,5):108,(6,10,4):2592,(6,10,5):432,(10,8,3):10000,(14,7,2):76832,(15,6,2):10125,(7,8,3):2058,(7,9,4):1372,(5,9,3):1250,(5,9,4):250,(5,9,5):50}
print('meta', json.dumps(d.get('meta'),ensure_ascii=False)[:600])
for c in d['cells']:
    k=(c['q'],c['n'],c['R'])
    if k in cl:
        print(k,'claim',cl[k],'| ledger best',c['best'],'| published ub',c['published']['ub'], '| ours_comp', json.dumps(c.get('ours_computational'),ensure_ascii=False)[:200])
# any cell where best beats published
n=0
for c in d['cells']:
    if c['best'].get('beats_published'):
        n+=1; print('BEATS', c['id'], c['best'], c['published']['ub'].get('value'))
print('cells',len(d['cells']),'beating',n)
