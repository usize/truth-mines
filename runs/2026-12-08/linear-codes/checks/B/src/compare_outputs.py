# Compare the full weight distributions printed by mycheck.c with those of naive_check.py (and, if present, the min weights printed by the claim's checker)
import re,sys,glob
base='/Users/Shared/eight-hours/c1208-dd708d/check/out/'
def parse(fn,minkey):
    out={}
    try: s=open(fn).read()
    except FileNotFoundError: return out
    for m in re.finditer(r'(?:\S*/)?(gf\d_n\d+_k\d+_d\d+\.txt): .*?'+minkey+r'=(\d+)[^\n]*\n(?:  witness message:[^\n]*\n)?  weight distribution \(projective\): ([^\n]*)',s):
        out[m.group(1)]=(int(m.group(2)),m.group(3).strip())
    return out
mine=parse(base+'mycheck_all_items.txt','min_weight')
naive={}
for f in glob.glob(base+'naive_batch*.txt'): naive.update(parse(f,'naive_min_weight'))
same=sum(1 for k in naive if naive[k]==mine.get(k)); diff=[k for k in naive if naive[k]!=mine.get(k)]
print('files checked by both my C checker and my naive checker:',len(naive),' identical min weight and full weight distribution:',same,' different:',diff)
