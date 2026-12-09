#!/usr/bin/env python3
"""Run mycheck on every item of PACK.md (hard-coded from PACK.md) and on the 11 non-item files."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mycheck
R = sys.argv[1]
items = [(1,10,20,102),(2,11,18,101),(3,11,19,106),(4,11,23,123),(5,12,23,134),(6,13,19,120),(7,13,20,125),
(8,13,21,131),(9,13,23,140),(10,14,19,128),(11,14,20,131),(12,14,21,136),(13,14,22,142),(14,14,23,146),
(15,15,19,136),(16,15,20,139),(17,15,21,144),(18,15,22,148),(19,15,23,152),(20,16,18,137),(21,16,19,142),
(22,16,20,147),(23,16,21,152),(24,16,22,156),(25,16,23,161)]
extra = [(9,23,103),(10,21,106),(10,22,110),(10,23,112),(11,20,111),(12,17,103),(12,19,114),(12,20,120),
(12,21,126),(13,22,137),(16,17,132)]
allok = True
for it,m,n,v in items:
    p = os.path.join(R,'z33_%dx%d_%d.txt'%(m,n,v))
    ok,msg = mycheck.check(m,n,v,p)
    allok &= ok
    print('item %2d  %2dx%2d >= %3d  %s  %s'%(it,m,n,v,'PASS' if ok else 'FAIL',msg))
for m,n,v in extra:
    p = os.path.join(R,'z33_%dx%d_%d.txt'%(m,n,v))
    ok,msg = mycheck.check(m,n,v,p)
    print('non-item %2dx%2d >= %3d  %s  %s'%(m,n,v,'PASS' if ok else 'FAIL',msg))
print('ALL 25 ITEMS PASS' if allok else 'SOME ITEM FAILED')
