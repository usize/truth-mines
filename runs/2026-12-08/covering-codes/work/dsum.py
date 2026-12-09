#!/usr/bin/env python3
# direct sum of code files: dsum.py out A B [C ...]; 'e:q' appends all q symbols, 'c' appends '0'
import sys, itertools
out = sys.argv[1]; parts = []
for a in sys.argv[2:]:
    if a.startswith('e:'):
        q = int(a[2:]); parts.append(['0123456789abcdefghijklmnopqrstuvwxyz'[i] for i in range(q)])
    elif a == 'c':
        parts.append(['0'])
    else:
        parts.append([l.strip() for l in open(a) if l.strip()])
with open(out, 'w') as f:
    n = 0
    for t in itertools.product(*parts):
        f.write(''.join(t) + '\n'); n += 1
print(out, n)
