import json,sys
cl={(6,7,3):216,(6,8,3):864,(6,8,4):144,(6,9,3):3888,(6,9,4):648,(6,9,5):108,(6,10,4):2592,(6,10,5):432,(10,8,3):10000,(14,7,2):76832,(15,6,2):10125}
try: d=json.load(sys.stdin)
except Exception as e: print('ERR'); sys.exit()
out=[]
for c in d['cells']:
    k=(c['q'],c['n'],c['R'])
    if k in cl: out.append('%s:%s'%(c['id'],c['best']['ub']))
print(' '.join(out))
