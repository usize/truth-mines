# build work/others_best.json: best upper bound per cell from Patzdorf ledger, nondoli repo, ramuza repo (downloaded 2026-12-08)
import json,csv
base='/Users/Shared/eight-hours/1208-7bd306/'
d=json.load(open(base+'downloads/others/patz_cells.json'))
oth={}
for c in d['cells']:
  k=(c['q'],c['n'],c['R']); ub=c['best']['ub']
  if ub is not None: oth[k]=('patzdorf:'+str(c['best'].get('holder')),ub)
for r in csv.DictReader(open(base+'downloads/others/nondoli_IMPROVEMENTS.csv',encoding='utf-8-sig')):
  k=(int(r['q']),int(r['n']),int(r['R'])); M=int(r['M_new'])
  if k not in oth or M<oth[k][1]: oth[k]=('nondoli',M)
m=json.load(open(base+'downloads/others2/ramuza_master.json'))
for r in m['covering_upper_records']:
  k=(r['q'],r['n'],r['R']); M=r['new_ub']
  if k not in oth or M<oth[k][1]: oth[k]=('ramuza',M)
json.dump({'%d,%d,%d'%k:v for k,v in oth.items()},open(base+'work/others_best.json','w'))
print(len(oth)); print(sorted((k,v) for k,v in oth.items() if k[0]==6 and k[1]>=6))
