# Notes (working log)

- Considered covering designs (LJCR) first; the up-to-date site coveringrepository.com disallows AI agents
  in robots.txt, so novelty could not be verified -> dropped.
- Chosen problem: lower bounds on minimum distance of linear codes over GF(q) (Grassl's codetables.de).
  robots.txt there only disallows /BKLC/Tables.php, so bounds are looked up one entry at a time (rate-limited),
  raw pages kept in dl/codetables/raw, summary in dl/codetables/bounds.tsv.
- Method: 1-generator quasi-twisted codes with check polynomial h (deg k) | x^m - lambda; weights of the codeword of
  a in F_q[x]/(h) is sum_j W(a f_j) -> choose l "columns" maximizing min row sum; simulated annealing with
  cost = sum of deficits to target d* = table lower bound + 1. Optional appended evaluation coordinates a(alpha)
  (Construction X with repetition code). Program: search/qtsearch.c
- Bug found by checker: root test ignored leading coefficient (fixed in qtsearch3+).
- First hit: [120,6,98]_9 (m=40, lambda=2, l=3) found by first (buggy-root, plain variant unaffected) run.
- [120,6,98]_9 turned out NOT new (Polloli, GitHub 2026-12-06). Area is extremely crowded in Nov/Dec 2026
  (Zenodo: Vivas, Crawford (1252 cells, with aggregator external_bounds_2026.json), Cannon, Gbedozin, Loop, Cochinescu;
  GitHub: nondoli11, Polloli, Quantavane, ...). Built search/master.txt = codetables snapshot (from Crawford's deposit,
  agrees with my live lookups) + all those claims + propagation (tools/build_master.py, tools/extra_claims.txt).
- qtlns.c: exact pair-completion (exhaustive for 2,3 blocks) + LNS. Sweep at k=6 (q=7,8,9), ell<=4: no hit above master.
- qtx.c: + Construction X with MDS aux codes on degree 1..3 factors of h, two factors. Validated on 102 codes vs checker.
- qt2.c + hlist.py: exhaustive 2-block search for larger k (8..13) with on-the-fly weights, factor lists by Berlekamp.

## Puncturing search (second half of the session) — this is what produced the results

Method: take a cyclic/constacyclic code C = [n0,k,d0] with good d0, list all codewords of weight
<= d0+margin, and look for a set S of s coordinates such that every low-weight word loses fewer than
(w - target) ... i.e. |S ∩ supp(c)| <= wt(c) - d*, where d* = (best known lower bound for [n0-s,k]) + 1.
Tabu search over S with swap moves (search/punct.c; search/punctg.c adds generator-matrix input and
"E mu" lines = one extension coordinate a(mu) for a root mu of the check polynomial).
Margin(s) = lb[n0-s] + s - d0 says how many "free" losses must be avoided.

Base lists:
- hlist.py: sampled divisors of x^m - lam (biased/incomplete for lengths with many factors).
- hfull.py q k m: ALL degree-k divisors up to equivalence (multipliers u = 1 mod ord(lam), scalings, Frobenius).
  For length 124 over GF(5) the number of classes is small (k=12: 1654, k=13: 4596), and only one
  class per k has top distance. Lists: f_q5k*.txt, f_q4k*_m255.txt, g_/ge_ files from gen_f3.sh,
  f2_ files from gen_f2.sh.

Hits (all verified by submission/check, all above the merged table search/master.txt and the live table):
- GF(5): [94,12,57] (base cyclic [124,12,83]), [91,8,63] (base cyclic [124,8,93]).
- GF(4): [212,14,133], [213,14,134], [224,14,143] (base cyclic [255,14,172]);
         [222,11,146], [227,11,150], [232,11,154] (base cyclic [255,11,175]).
- GF(3): [215,11,129], [223,11,135], [229,11,140] (base cyclic [242,11,152]).
Pipeline per hit: tools/process_hits.py (checker, master table, live lookup, copy to submission,
tools/results.tsv), then tools/make_claim.py regenerates submission/CLAIM.md.
tools/verify_descr.py / verify_descr4.py re-derive the construction in the file header independently.

Negative results in this phase: GF(5) k=5,6,7,9,10,11,13 at lengths 124/126 (near misses only:
[88,9,58] cost 3, [86,10,55] cost 2), GF(7) k=7..11 (lengths 75..160), GF(8)/GF(9) sampled lists with
m >= 100, GF(4) k=8,9,10,12,13 at 255, extended (E) variants of the above. A 10-minute run on
[95,12,58] over GF(5) ended at cost 6: long runs on near misses do not convert easily.

### Later in the puncturing phase
- Larger margins (up to 14) and "primitive-length" parents turned out to be the productive combination:
  GF(4) cyclic codes of length 255 (k = 7, 10, 11, 14, 15) and the GF(3) cyclic [242,11,152] code.
  Results list: tools/results.tsv (35 cells at the time of writing); every one isolated (no further
  cell follows by shortening/puncturing/lengthening/subcode).
- Programs: search/punctg.c (matrix + extension mode), punctw.c (adds only_s; the constraint-weighting
  option wmode=1 did NOT help: 3 vs 2 and 2 vs 1 in two A/B tests, so it is off), punctv.c (words written
  directly into the column arrays: half the memory, needed for 10-25 million low-weight words),
  punctL.c (lengths up to 358). Job queue: search/jobs.txt + jq.sh; runk.sh builds complete lists per
  (q,k,length range) with hfull.py and runs the search.
- Step-starved cases (millions of words) benefit from long runs: 300 s runs converted
  [205,14,128], [214,14,135], [219,14,139] over GF(4); others ([201,14,125], [197,14,122], [181,14,110],
  [185,14,113], [208,15,129], [191,15,116]) stayed at cost 1-2.
- No hits: GF(5) lengths 131..200 (k=8..12), GF(7) deep pass, GF(8) deep pass (k=6,7), GF(3) k=15,16,17
  at length 242, GF(4) k=8,9,12,13,16 at 255, GF(4) lengths 160..253 for k=10,11.
- Binary codes deliberately not attempted: Duplichan (Zenodo 24792742) published a database of 39,010
  binary cyclic codes and 666 improved cells; that list is not in my merged table.

- Chen DB check (q=4,k=10): entry "4-ary [224,10,153]" (QC, m=56, 4 defining polynomials with coefficients
  0..4) is a GF(5) code: built over GF(5) it has rank 10 and minimum distance exactly 153
  (tools/chenchk/chen_224_10_gf5.txt, checked with submission/check). Not a conflict for GF(4).
- GF(3) k=20: the cyclic [242,20,132] code (check polynomial 1 1 2 0 0 2 0 1 0 0 1 0 0 0 1 2 2 2 2 1 1)
  gives new codes at 25 lengths between 195 and 223 (most found in under 10 search steps).
  The checker was sped up 4x for this (vectorisable addition; outputs identical to the first version
  on the 35 smaller files; first version kept as tools/check_v1.c).

### Final state
- 61 cells (tools/results.tsv): GF(3) k=11 (6), GF(3) k=20 (26), GF(4) k=7 (3), k=10 (5), k=11 (4),
  k=14 (10), k=15 (5), GF(5) k=8 (1), k=12 (1). All from cyclic parents of length 242, 255, 124.
- Cross-checks: submission/check (exhaustive), tools/pycheck.py (pure Python, 4 small files),
  tools/verify_all.sh (re-derives every file from its header description: 61/61 agree).
- Last negative results: binary cyclic codes of length 255, k=12..25 (no cell above the merged table);
  GF(3) lengths 160..241 and 244..330 for k=10..12, GF(4) lengths 160..253 and 257..345 for k=9..12;
  GF(3) k=20 beyond 47 deletions (27 million words; cost 7-20 after ~800 steps, not pursued).
- Not attempted for lack of time: GF(3) k=21,22 and GF(4) k>=17 at the primitive lengths (the exhaustive
  check gets slow: 3^21, 4^17 codewords), the two other cyclic [242,20,132] codes at higher margins,
  GF(5) k=14,15 at length 124.

## arXiv check (late)
16 arXiv API queries (dl/arxiv2). Recent relevant items: 2608.18664 (abelian codes; F_3 lengths
169-179 with k=18..24, F_4 lengths 75-78; already in external_bounds, no overlap with my cells, and
lengthening its k>=20 codes stays far below my k=20 values), 2611.14433 (GF(7),8,9), 2612.07889 and
2612.07669 and 2609.37056 (binary). Nothing over GF(3)/GF(4)/GF(5) at my cells.

## Close-out
- Final timed check on idle machine: 61/61 PASS, ALL PASS, 1107 s (tools/final_all.txt, final_time.txt).
- 25 of the 61 cells follow from neighbours in the list by one-coordinate puncture/lengthening;
  36 codes carry the result (stated in CLAIM.md).
- All 61 live codetables entries re-read at 22:20 UTC (dl/codetables/recheck): unchanged.
- No searches running. MORE-TIME.md not written (not needed).
