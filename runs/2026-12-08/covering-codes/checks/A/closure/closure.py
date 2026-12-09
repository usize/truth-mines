#!/usr/bin/env python3
"""Does any claimed bound follow from bounds public before 2026-12-08 by standard rules?

Base table: best upper bounds in Patzdorf's ledger/cells.json (commit 2026-10-07: Keri 2011 + Marosi v3 +
Gijswijt-Polak + Patzdorf's own), overlaid with later public records:
  nondoli11/covering-code-records (2026-12-08 13:12 UTC), ramuza0113-sketch/covering-codes-lean4 (2026-12-05),
  AlexOnGidhup/improved-code-bounds (2026-11-25), Maharaj arXiv:2610.03760 (2026-09-27),
  Mitchell Zenodo 24908140 (2026-12-06), Mapika/coldcore docs (2026-10-15, sizes only),
  Quantavane announcements (2026-11-15/19, no certificates).
Rules iterated to a fixed point:
  (R)  K_q(n,R+1) <= K_q(n,R)
  (a)  K_q(n+1,R) <= q K_q(n,R)
  (b)  K_q(n+1,R+1) <= K_q(n,R)
  (c)  direct sum  K_q(n1+n2,R1+R2) <= K_q(n1,R1) K_q(n2,R2)   (R_i=0 allowed: K_q(n,0)=q^n; R_i>=n_i: 1)
  (d)  alphabet projection K_q(n,R) <= K_{q+1}(n,R)
  (f)  K_{q1 q2}(n,R1+R2) <= K_{q1}(n,R1) K_{q2}(n,R2)
  (j)  K_{tq}(n,R) <= CAN(n-R,n,t) K_q(n,R)  (Keri-Ostergard 2005), CAN from Colbourn's tables (2019/2022 snapshots)
"""
import json, sys, itertools
ledger = sys.argv[1]
d = json.load(open(ledger))
UB = {}
for c in d['cells']:
    UB[(c['q'], c['n'], c['R'])] = c['best']['ub']
overlay = {
 # nondoli11 (IMPROVEMENTS.csv)
 (2,18,4):176,(2,20,6):60,(2,22,7):60,(2,24,8):56,(2,26,7):320,(2,28,6):3072,(2,28,8):320,(2,30,9):320,(2,32,10):320,
 (4,10,5):52,(5,9,4):248,(5,10,5):150,(5,10,6):42,(5,11,4):2500,(5,11,5):500,(5,11,6):124,
 (7,8,4):285,(7,9,5):233,(7,10,5):901,(8,7,4):64,(8,8,3):4094,(8,8,4):448,(8,8,5):64,(8,9,4):2048,(8,9,5):320,(8,10,5):1536,(8,10,6):320,
 # ramuza
 (9,8,5):81,(9,9,4):4982,(9,10,5):3382,
 # AlexOnGidhup
 (5,7,3):85,(5,9,3):1250,(5,9,4):250,(5,9,5):50,(6,6,2):216,(6,7,3):216,(6,9,3):3888,(6,10,3):15552,(7,5,1):766,(7,9,4):1372,
 # Maharaj
 (4,8,2):256,(4,6,2):48,(8,8,2):21760,(12,8,2):290304,(16,8,2):1441792,(20,8,2):6400000,
 # Mitchell, Zenodo 10.5281/zenodo.24908140 (2026-12-06)
 (7,7,3):337,(7,8,3):1715,(7,9,2):77518,(8,8,3):2560,(8,9,4):2560,(9,8,3):4689,(9,9,4):4374,
 # Mapika/coldcore docs/cosets.md benchmark table (2026-10-15; sizes reported, no code files)
 (6,8,3):950,(8,9,4):2304,(10,9,5):1000,
 # Quantavane announcements (2026-11-15/19; "certificate not yet public")
 (7,5,1):764,(14,7,2):76832,
}
for k, v in overlay.items():
    if k in UB and v < UB[k]: UB[k] = v
    elif k not in UB: UB[k] = v
base = dict(UB)
CAN = {  # (strength s, k columns, v symbols) -> N, Colbourn tables (upper bounds on sigma_v(k,s))
 (4,8,2):24,(4,9,2):24,(4,6,2):21,(4,7,2):24,(4,10,2):24,
 (4,6,3):111,(4,7,3):123,(4,8,3):135,(4,9,3):135,(4,10,3):159,
 (4,6,5):625,(4,7,5):910,(4,8,5):1125,
 (5,7,2):42,(5,8,2):52,(5,9,2):54,(5,10,2):56,(5,6,2):32,
 (5,6,3):243,(5,7,3):351,(5,8,3):405,(5,9,3):405,(5,10,3):405,
 (5,6,5):3125,(5,7,5):4375,(5,8,5):5000,(5,7,7):16807,(5,8,7):16807,
 (6,7,2):64,(6,8,2):85,(6,9,2):108,(6,10,2):116,(6,7,3):729,(6,8,3):1134,(6,9,3):1377,(6,10,3):1431,
}
def get(q, n, R):
    if n == 0: return 1
    if R >= n: return 1
    if R == 0: return q**n
    if R == n-1 and (q,n,R) not in UB: return q
    return UB.get((q, n, R))
def sigma(t, n, s):
    if s <= 0: return 1
    if s == 1: return t
    if s == n: return t**n
    return CAN.get((s, n, t))
why = {}
changed = True
rounds = 0
while changed:
    changed = False; rounds += 1
    for (q, n, R) in sorted(UB):
        cur = UB[(q, n, R)]
        cands = []
        if R >= 2 or (R-1 >= 1):
            v = get(q, n, R-1)
            if v: cands.append((v, f"R-monotone from K_{q}({n},{R-1})<={v}"))
        v = get(q, n-1, R)
        if v and n-1 >= 1: cands.append((q*v, f"(a) q*K_{q}({n-1},{R})={q}*{v}"))
        v = get(q, n-1, R-1)
        if v and n-1 >= 1: cands.append((v, f"(b) K_{q}({n-1},{R-1})<={v}"))
        for n1 in range(1, n):
            n2 = n - n1
            for R1 in range(0, R+1):
                R2 = R - R1
                a, b = get(q, n1, R1), get(q, n2, R2)
                if a and b: cands.append((a*b, f"(c) K_{q}({n1},{R1})*K_{q}({n2},{R2})={a}*{b}"))
        v = UB.get((q+1, n, R))
        if v: cands.append((v, f"(d) projection from K_{q+1}({n},{R})<={v}"))
        for q1 in range(2, q):
            if q % q1: continue
            q2 = q // q1
            if q2 < 2: continue
            for R1 in range(0, R+1):
                a, b = get(q1, n, R1), get(q2, n, R-R1)
                if a and b: cands.append((a*b, f"(f) K_{q1}({n},{R1})*K_{q2}({n},{R-R1})={a}*{b}"))
            s = sigma(q1, n, n-R); b = get(q2, n, R)
            if s and b: cands.append((s*b, f"(j) CAN({n-R},{n},{q1})*K_{q2}({n},{R})={s}*{b}"))
        if cands:
            v, w = min(cands)
            if v < cur:
                UB[(q, n, R)] = v; why[(q, n, R)] = w; changed = True
print("rounds:", rounds)
print("cells where the closure of public bounds beats the base table:")
for k in sorted(why):
    print(f"  K_{k[0]}({k[1]},{k[2]}): base {base[k]} -> {UB[k]}   via {why[k]}")
claims = {(6,7,3):216,(6,8,3):864,(6,8,4):144,(6,9,3):3888,(6,9,4):648,(6,9,5):108,(6,10,4):2592,(6,10,5):432,(10,8,3):10000,(14,7,2):76832,(15,6,2):10125}
print("\nclaimed cells:  claim | best public before claim (base) | closure of public bounds | verdict")
for k, v in claims.items():
    b, c = base[k], UB[k]
    verdict = "FOLLOWS/KNOWN (<= claim)" if c <= v else "not implied"
    print(f"  K_{k[0]}({k[1]},{k[2]}): {v} | {b} | {c} ({why.get(k,'-')}) | {verdict}")
# second experiment: what do the claims imply for each other? (internal redundancy among the items)
UB2 = dict(UB)
print("\nIs any claimed item implied by the other claimed items plus public bounds (rules a,b,c only)?")
for k, v in claims.items():
    T = dict(UB)
    for k2, v2 in claims.items():
        if k2 != k and v2 < T[k2]: T[k2] = v2
    def g(q,n,R):
        if n == 0 or R >= n: return 1
        if R == 0: return q**n
        return T.get((q,n,R))
    q,n,R = k
    c = []
    x = g(q,n-1,R);  c.append((q*x, f"(a) {q}*K_{q}({n-1},{R})={x}")) if x else None
    x = g(q,n-1,R-1); c.append((x, f"(b) K_{q}({n-1},{R-1})={x}")) if x else None
    for n1 in range(1,n):
        for R1 in range(0,R+1):
            a,b2 = g(q,n1,R1), g(q,n-n1,R-R1)
            if a and b2: c.append((a*b2, f"(c) K_{q}({n1},{R1})*K_{q}({n-n1},{R-R1})={a}*{b2}"))
    m = min(c)
    print(f"  K_{q}({n},{R}) claim {v}: best from others {m[0]} via {m[1]}  -> {'IMPLIED' if m[0] <= v else 'independent'}")
