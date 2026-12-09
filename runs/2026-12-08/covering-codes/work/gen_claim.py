#!/usr/bin/env python3
import json
base='/Users/Shared/eight-hours/1208-7bd306'
res=json.load(open(base+'/work/results.json'))
rows=sorted(res.values(), key=lambda v:(v['q'],v['n'],v['R']))
keyname={'c':'K(n+1,R+1)<=K(n,R)','e':'K(n+1,R)<=qK(n,R)','f':'direct sum','j':'K_tq(n,R) <= sigma_t(n,n-R) K_q(n,R)','k':'smaller-q bound','d':'Bhandari-Durairajan 1996','n':'Kéri-Östergård 2005','q':'Rivas Soriano','p':'linear code','m':'Östergård 1991','o':'Östergård 1999','x':'Bertolo et al.','v':'amalgamated direct sum'}
L=[]
L.append('RESULT\n')
L.append('New upper bounds on K_q(n,R), the minimum size of a q-ary code of length n with covering radius R. '
         'Each is given by an explicit code in `codes/` and checked by `check_covering.py`.\n')
L.append('| cell | new bound | previous best | source of previous | Kéri lower bound | file |')
L.append('|---|---|---|---|---|---|')
for v in rows:
    src='Kéri table 2011 (key %s: %s)'%(v['keri_key'],keyname.get(v['keri_key'],v['keri_key']))
    if v.get('marosi'): src='Marosi 2026 (Kéri 2011 had %d)'%v['keri_ub']
    L.append('| K_%d(%d,%d) | **%d** | %d | %s | %s | `%s` |'%(v['q'],v['n'],v['R'],v['M'],v['prev'],src,v['keri_lb'],v['file']))
open(base+'/work/claim_table.md','w').write('\n'.join(L)+'\n')
print('\n'.join(L))
