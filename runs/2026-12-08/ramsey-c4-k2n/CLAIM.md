RESULT

**Claim.** For R(C4, K_{2,n}) (= R(K_{2,2},K_{2,n}), two-colour Ramsey number of the 4-cycle versus K_{2,n}) the
published lower bound n+2q−1 can be raised to the published upper bound n+2q (so the value is settled) for
n = q²−q−1 with q = 5, 7, 9, 11, 13, 17, 19, 23, 25, 27, 29, 31, i.e. for
**(files for) n = 19, 41, 71, 109, 155, 271, 341, 505, 599, 701, 811, 929, and by PROOF.md for all n=q²−q−1, q odd prime power: R(C4,K_{2,n}) = n+2q = q²+q−1**
(29, 55, 89, 131, 181, 305, 379, 551, 649, 755, 869, 991).
The smallest case, **R(C4, K_{2,19}) = 29**, is the one that was listed as open ("28/29") in the standard table.

**Published record / question it settles.**
* Radziszowski, *Small Ramsey Numbers*, Electron. J. Combin. DS1 (rev. #18, 24 Apr 2026), Sec. 3.3.1(f)
  (https://www.combinatorics.org/ojs/index.php/eljc/article/download/DS1/pdf): the values for R(K_{2,2},K_{2,n}), 12≤n≤21, are
  20, 22, 22, 24, 25, 26, 27, **28/29**, 30, 32 — for n=19 only 28 ≤ R ≤ 29 is known (same "28/29" already in revision #12, 2009).
* Harborth & Mengersen, *Some Ramsey numbers for complete bipartite graphs*, Australas. J. Combin. 13 (1996) 119–128
  (https://ajc.maths.uq.edu.au/pdf/13/ocr-ajc-v13-p119.pdf): Theorem 1 gives R(C4,K_{2,n}) ≤ n+2q for q=⌈√n⌉, 2≤s=n−(q−1)²≤q−1;
  Theorem 2, (14), gives for prime-power q and s ≤ q−2 only n+2q−1 ≤ R ≤ n+2q. n=q²−q−1 has s=q−2, so every n listed above lies in that undecided range.
  (Dybizbański, JCMCC 87 (2013) 137–145, and his thesis settled other n, e.g. 14, 15, 18, 38; for 14, 18, 38 the value is the lower one, n+2q−1, so those do not conflict with the above.)
The upper bound is the published one (not re-proved here); what is new is the lower bound R ≥ n+2q.

**What the files are.** `graphs/*.txt`: N×N 0/1 adjacency matrices, N = q²+q−2. Each is the Erdős–Rényi polarity graph ER_q
(points of PG(2,q), x~y iff x·y=0, loops removed) with one triangle of mutually adjacent vertices deleted. Each graph has no C4 and
its complement has no K_{2,n}; colouring K_N red = graph, blue = complement shows R(C4,K_{2,n}) ≥ N+1 = n+2q.
`graphs/sa_n19_N28.txt` is a second, unrelated (simulated-annealing) graph for n=19. `MANIFEST.txt` lists file/n pairs.

**How to check** (python3 only, ≈3 s total): `python3 check.py` (all files) or `python3 check.py graphs/q5_n19_N28.txt 19`.
The checker reads only the matrices: symmetry/zero diagonal; every pair of vertices has ≤1 common neighbour (⇔ no C4);
every pair has ≤ n−1 common non-neighbours (⇔ complement has no K_{2,n}). It prints the Harborth–Mengersen upper bound for comparison.
Sanity: it rejects a one-edge-tampered file and rejects the q=5 graph for n=18 (indeed R(C4,K_{2,18})=27 by Dybizbański).

**How it was found.** C simulated annealing (`search_code/k2sa.c`) reproduced every published R(K_{2,2},K_{2,n}) lower bound for n=12..21 and
found a 28-vertex graph for n=19 in <1 s. Noticing it was a subgraph of ER_5, I searched vertex deletions of ER_q (`search_code/er_gf.py`),
found that deleting a suitable triangle works for odd q (for q ≤ 9 all triangles were tried: 15/20, 14/56, 90/120 work for q=5,7,9; for larger q random triangles were tried and one worked immediately for every odd prime power q=11..31),
and fails for q=4, 8 (consistent with the known R(C4,K_{2,11})=18). The checked files cover q ≤ 31; `PROOF.md` gives a short argument that the construction works for every odd prime power q (my own derivation — worth a second look, the computer check covers only q ≤ 31).
(SAT/SA attempts on other open cells of the same tables — e.g. R(K_{2,8},K_{2,5}), R(K_{2,10},K_{2,6}), R(K_{2,10},K_{2,7}), R(K_{2,2},K_{3,11}) — found nothing; see work/.)

**Novelty check.** Read the April 2026 survey (Secs 3–4), the 2009 revision (same 28/29), Harborth–Mengersen's text, Dybizbański's thesis summary;
web/arXiv searches for R(C4,K_{2,19}), R(C4,K_{2,q²−q−1}), recent C4-vs-K_{2,n}/star/book papers found nothing giving these values.
Caveats: I could not read Dybizbański (2013) in full or other paywalled/Chinese-language papers; the values n=41,… are outside the survey's table (n≤21), so for them
the baseline is the Harborth–Mengersen range, and a paper I did not find could contain them.
