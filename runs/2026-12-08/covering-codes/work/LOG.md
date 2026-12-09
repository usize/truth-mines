# Work log (8-hour session, 2026-12-08)

## Problem selection (first ~45 min)
Surveyed: (n,r)-arcs (Braun ILP, strong), identifying/local-identifying codes in hypercubes (already
being mined by an agent swarm "FlareZ123/sniper" + Zenodo preprint), rectilinear crossing number
(Aichholzer page unreachable; ongoing project with permanent compute), girth-5 extremal graphs
(Goedgebeur et al 2025 covers n<=203), covering designs (GitHub shows several 2026 agent repos with
hundreds of La Jolla records), snake-in-the-box, Grassmannian packings, Erdős problems (all swarmed).

Chosen: q-ary covering codes K_q(n,R), Kéri's tables (frozen 2011). The only later upper-bound work
for q>=5 is M. Marosi, arXiv:2608.19872 (v3 Sep 2026; repo github.com/Mapika/coldcase), which
improved 26 cells. Their repo's results/ folder lists the cells they produced codes for; K7(8,3),
K6(9,3), K7(9,3) etc. are not among them.

## Engines
- work/covls.c, covlw*.c : focused local search (Marosi/WalkSAT style), exact incremental counts,
  optional word weights. Good at descending from redundant direct-sum seeds; poor on tight cells.
- work/matcov.c, matcov2.c : "matrix method": C = H^{-1}(D), H random r x n over Z_q, D subset of
  Z_q^r covering Z_q^r by translates of S = {He : wt(e)<=R}. SA on D.
- work/lincov.py: random linear code with given covering radius (prime q).
- work/dsum.py: direct sums / extensions of code files.

## Results so far
- K7(8,3): direct sum seed K7(4,1)[123] (+) K7(4,2)[19] = 2337 -> local search descent to 2167 in 21 s.
  Verified by submission/check_covering.py.
- R=2 direct sums (K6(7,2), K6(8,2)) did not descend at all (tight factors).
- Local search from scratch fails on small tight cells (e.g. K6(5,2)=66 not reached).

## 16:00-16:50
- Local search (covlw*) from direct-sum seed K7(4,1)+K7(4,2): 2337 -> 2167, then stuck.
- Matrix method (matcov2/3): K7(8,3) <= 2058 (r=5, |D|=6, unit 343). K6(7,3) <= 216 (r=5,|D|=6).
  K5(9,3) <= 1250 (r=5, |D|=2).
- R=2 cells: matrix method far from records (hundreds uncovered) -> dropped.
- Local search descent from the 2058 coset code: no improvement (locally tight).
- Weighted focused local search on quotient (matcov4) no better than SA (matcov3).
- HCLIMB (hill-climb H to maximise |S|) raises |S| ~5%; K7(8,3) with |D|=5 still ~18 uncovered.

## 16:50-18:10
- matcov5 (uniform Z_q^r, HBEST/HCLIMB) sweeps (jobsB*, C*, D*) found further cells:
  K6(8,3)<=864, K6(8,4)<=144, K6(9,4)<=648, K6(10,4)<=2592, K6(10,5)<=432, K5(9,4)<=250,
  K5(9,5)<=50, K7(9,4)<=1372. All verified with submission/check_covering.py.
- matcov6 (mixed moduli Z_2^a x Z_3^b for q=6): works (validated), but K=2 mixed jobs far off (hundreds unc).
- NOVELTY CHECK vs repos (17:45-18:00): GitHub search found
  * thiagopatzdorf/Matematica ledger/cells.json (Lean ledger): K7(8,3)<=1887, K7(9,4)<=1134, K5(9,3)=1250,
    K5(9,5)<=50 (their own), K5(9,4) ...
  * nondoli11/covering-code-records (pushed today 13:12 UTC): K5(9,4)<=248 etc. (q in 2,4,5,7,8)
  * ramuza0113-sketch/covering-codes-lean4: prime-power q; q=6 only a lower bound.
  * chrispbsmolen/covering-codes: q<=3 only.
  => WITHDREW K7(8,3), K7(9,4), K5(9,3), K5(9,4), K5(9,5) (codes moved to work/dropped/).
  q=6 cells all still list Marosi values as best -> 6 claims remain.
- work/others.py builds work/others_best.json (best ub per cell from those repos); collect.py, plan7.py,
  plan8.py use it.
- Discovered planner had capped G<=1.1e6 and never reached high-slack R=3 cells:
  K6(9,3) r=7 K<=131, K6(10,3) r=7 K<=89, K10(8,3) r=6, K9(8,3) r=6, K11(7,3) r=6 ... queued (j8a, j8b).
- r=8 for q=6 (G=1.68M): K6(9,5) K=19 -> ~120 unc; K6(9,3) K=791 -> 214 unc; K6(10,3) K=537 -> 814 unc. Dropped.
- K6(9,5) r=7 K=3 (would be 108 < 119): best 4 uncovered so far.

## 18:10-19:10
- K6(9,3) r=7 K=131: 3M-iteration SA tries plateau at 16-25 unc; ICAND=12 worse per time.
  12M iterations/try with T0=1 (runK.sh tag long12): 17,12,9,8,0 -> FOUND K6(9,3) <= 4716 (prev 4752 Keri, key f;
  Patzdorf ledger lists 4752 as published best). Verified, added to submission.
- matk3.c: exact K=3 (D={0,d1,d2}) for fixed H: scan all d1 for |T∩(T+d1)|, keep top N1, exact best d2 by counting.
  K6(9,5) r=7: HCLIMB converges to a few H classes (|S|=249628/250514/249924); best 1 uncovered. SA (matcov5) best 2.
- q=9,10,11 R=3 r=6 cells (K10(8,3) K=119, K11(7,3) K=212, K9(8,3) K=80) and K10(8,4) r=6 K=11: hundreds unc. Dropped.
- Running: K6(10,3) r=7 K=89 24M its; K6(9,5) r=8 K=19 300k its; matk3 on K6(9,5).

## 19:10-20:15
- matk3x (matk3.c with FULL=1): exhaustive over all d1 (sorted by |T∩(T+d1)|) with early-exit union marking for d2.
  K6(9,5) r=7: on the |S|=249628 H class, FOUND D={0,d1,d2} -> K6(9,5) <= 108 (Marosi 119). Verified.
  K6(8,4) r=6 K=3: exhaustive no for 6 H (|T| 26% of G).
- K6(9,3) r=5 K=3 (G=7776!) exhaustive: FOUND -> K6(9,3) <= 3888 (Kéri 4752). Replaces 4716. (Planner had listed it
  at cost 0 but it was never run with K=3 at r=5 -- lesson: try tiny-K exact first.)
- matk2 (exact K=2) on R=2 cells: FOUND K14(7,2) <= 76832 = 2*14^4 (Kéri 78934, key q). Verified by checker,
  by random-point brute force (max dist 2 over 3000 points) and a broken file (drop 1 word -> radius 3, FAIL).
- Mixed group K6(9,5) 2^8 3^7 K=5: ~600 unc. K6(10,3) r=6 K=14 long SA: 20-36 unc. q>=12 R=3 r=5 SA: hundreds.
- Exhaustive K=3 no: K7(9,3) r=5, K14/15/16(6,3) r=4.
- plan_k23.py -> k23list.txt (217 cells x r with K in {2,3}); running k23q.sh on two cores.

## 20:15-20:45
- matk3m.c: matk3x generalised to mixed groups Z_m1 x ... x Z_mr (m_j | q), KK=2 exact or K=3 exhaustive.
  Validated: rebuilds K6(9,3)<=3888 (uniform), K5(9,3)<=1250 (K=2).
- plan_mix.py + leftover k23 list -> runs/mq.txt (385 jobs, V/G filters), run by mq.sh on two cores.
- FOUND K15(6,2) <= 10125 (3 cosets, Z_15^3; Kéri 10625 key j). FOUND K10(8,3) <= 10000 (2 cosets, Z_2^5 x Z_5^4;
  Kéri 11968 key f). Both verified with checker; Kéri values confirmed in downloads/keri621/6-21_tables.txt
  (lines 97, 186, 170 for K14(7,2)).
- Downloaded Kéri 6-21_tables.pdf to confirm key legend: j = K_tq(n,R) <= sigma_t(n,n-R) K_q(n,R); q = Rivas Soriano.

## 20:45-22:40 (final)
- mq.txt (385 tests) and mq3.txt (278 tests, from plan_mix2.py's mq2.txt, filtered: no q=8/16, K=2 V/G>=1, K=3 V/G>=0.8,
  G<=3e5) and k2q (16 large-G K=2 tests) finished. No further hits beyond K15(6,2) and K10(8,3).
- Final submission: 11 cells (8 for q=6, plus K10(8,3), K14(7,2), K15(6,2)); verify_all.sh: all PASS in ~5 s.
- MORE-TIME.md written (remaining candidate list, K=4 hybrid idea).
