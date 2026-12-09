# Does any claimed bound follow from bounds that were public before the claim, by the standard
# propagation rules used in Keri's tables?
# Data: Patzdorf ledger cells.json (= Keri 2011 + Marosi 2026 + ledger's own records, all 1145 cells),
# plus later public improvements entered by hand below (sources in REPORT.md).
# Rules:
#  c: K_q(n,R) <= K_q(n-1,R-1)         e: K_q(n,R) <= q K_q(n-1,R)
#  f: K_q(n1+n2,R1+R2) <= K_q(n1,R1) K_q(n2,R2)   (with K_q(n,0)=q^n, K_q(n,R>=n)=1, K_q(n,n-1)=q)
#  mono: K_q(n,R) <= K_q'(n,R) for q' > q (merge symbols)
#  k: K_{q+1}(n,R) from K_q(n,R): n times x -> x + floor(x/q)  (reproduces Keri's 19347 from 3125)
#  j: K_tq(n,R) <= sigma_t(n,n-R) K_q(n,R), sigma_t(n,s)=CAN(s,n,t), best known values from
#     coveringarraytools (chrispbsmolen.github.io/ca-tools, read 2026-12-09), only for the (t,s,n) needed.
import json, sys
d = json.load(open(sys.argv[1]))
UB = {}
for c in d['cells']:
    UB[(c['q'], c['n'], c['R'])] = c['best']['ub']
extra = {
 # nondoli11/covering-code-records (2026-12-08 13:12 UTC)
 (5,9,4):248,(5,10,5):150,(5,10,6):42,(5,11,4):2500,(5,11,5):500,(5,11,6):124,(7,8,4):285,(7,9,5):233,(7,10,5):901,
 (8,7,4):64,(8,8,3):4094,(8,8,4):448,(8,8,5):64,(8,9,4):2048,(8,9,5):320,(8,10,5):1536,(8,10,6):320,(4,10,5):52,
 # Maharaj arXiv:2610.03760
 (4,8,2):256,(4,6,2):48,(8,8,2):21760,
 # AlexOnGidhup/improved-code-bounds (2026-11-25)
 (5,7,3):85,(5,9,3):1250,(5,9,5):50,(6,6,2):216,(7,5,1):766,(7,9,4):1134,
 # Mitchell, Zenodo 24908141 (2026-12-07)
 (7,7,3):337,(7,8,3):1715,(7,9,2):77518,(8,8,3):2560,(8,9,4):2048,(9,8,3):4689,(9,9,4):4374,
 # Quantavane pages (2026-11-15), announced without code
 (7,5,1):764,
 # jareth89-gif (2026-12-01)
 (11,8,4):1331,(13,8,4):2197,
 # Mapika/coldcore docs (2026-10-15), numbers without code files
 (6,8,3):950,(6,10,5):483,(10,9,5):1000,(8,9,4):2048,
}
for k, v in extra.items():
    if k in UB and v < UB[k]: UB[k] = v
CAN = {  # (strength s, columns n, symbols t): best known size
 (4,7,2):24,(4,8,2):24,(4,9,2):24,(4,10,2):24,(4,6,2):21,(5,7,2):42,(5,8,2):52,(5,9,2):54,(5,10,2):56,
 (6,8,2):85,(6,9,2):108,(6,10,2):116,(4,6,3):111,(4,7,3):123,(4,8,3):127,(4,9,3):135,(4,10,3):156,
 (5,7,3):351,(5,8,3):381,(5,9,3):381,(5,10,3):405,(6,8,3):1107,(6,9,3):1215,(6,10,3):1431,
 (4,6,5):625,(5,8,5):5000,(5,7,7):16807,(4,6,7):2401,(5,7,5):4250,(4,7,5):825,
}
claimed = {(6,7,3):216,(6,8,3):864,(6,8,4):144,(6,9,3):3888,(6,9,4):648,(6,9,5):108,(6,10,4):2592,(6,10,5):432,(10,8,3):10000,(14,7,2):76832,(15,6,2):10125}
excl = set(sys.argv[2:])  # optional: cells to drop from the known data, e.g. "6,6,2"
for e in excl:
    k = tuple(map(int, e.split(',')))
QS = range(2, 22); NMAX = 11
def get(B, q, n, R):
    if n == 0: return 1
    if R >= n: return 1
    if R == 0: return q ** n
    if R == n - 1: return q
    return B.get((q, n, R), None)
def closure(B):
    B = dict(B); why = {}
    changed = True
    while changed:
        changed = False
        for q in QS:
            for n in range(1, NMAX + 1):
                for R in range(1, n - 1):
                    cur = get(B, q, n, R)
                    cands = []
                    v = get(B, q, n - 1, R - 1)
                    if v: cands.append((v, 'c: K_%d(%d,%d)<=%d' % (q, n - 1, R - 1, v)))
                    v = get(B, q, n - 1, R)
                    if v: cands.append((q * v, 'e: %d*K_%d(%d,%d) = %d*%d' % (q, q, n - 1, R, q, v)))
                    for n1 in range(1, n):
                        for R1 in range(0, R + 1):
                            a = get(B, q, n1, R1); b = get(B, q, n - n1, R - R1)
                            if a and b: cands.append((a * b, 'f: K_%d(%d,%d)*K_%d(%d,%d) = %d*%d' % (q, n1, R1, q, n - n1, R - R1, a, b)))
                    for q2 in QS:
                        v = get(B, q2, n, R)
                        if not v: continue
                        if q2 > q: cands.append((v, 'mono: K_%d(%d,%d)<=%d' % (q2, n, R, v)))
                        if q2 == q - 1:
                            x = v
                            for _ in range(n): x = x + x // q2
                            cands.append((x, 'k: from K_%d(%d,%d)<=%d' % (q2, n, R, v)))
                        if q2 < q and q % q2 == 0:
                            t = q // q2
                            if (n - R, n, t) in CAN:
                                cands.append((CAN[(n - R, n, t)] * v, 'j: CAN(%d,%d,%d)*K_%d(%d,%d) = %d*%d' % (n - R, n, t, q2, n, R, CAN[(n - R, n, t)], v)))
                    if cands:
                        m = min(cands)
                        if cur is None or m[0] < cur:
                            B[(q, n, R)] = m[0]; why[(q, n, R)] = m[1]; changed = True
    return B, why
C, why = closure(UB)
print('cell | claimed | best explicit public value before claim (ledger+later sources) | best value after closing ALL prior public bounds under rules c,e,f,mono,k,j | derivation | claimed is implied?')
for k, v in claimed.items():
    print('K_%d(%d,%d) | %d | %d | %d | %s | %s' % (k + (v, UB[k], C[k], why.get(k, '(table value itself)'), 'YES' if C[k] <= v else 'no')))
print()
print('Consequences of prior public bounds that the tables did not yet show (closure < listed), q in claim alphabets:')
for k in sorted(why):
    if k[0] in (6, 10, 14, 15) and k[1] <= 10: print('  K_%d(%d,%d) <= %d (listed %s) via %s' % (k + (C[k], UB.get(k), why[k])))
