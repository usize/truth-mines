# Check of claim-ac03: R(C4, K_{2,n}) = n + 2q for n = q² − q − 1, q an odd prime power

## Summary

**Validity (13 items): 13 valid, 0 not valid, 0 couldn't tell.**

- Items 1–12 ("these cases"): every graph file passes my own checker, so R(C4, K_{2,n}) ≥ n + 2q. The matching upper bound is Theorem 1 of Harborth–Mengersen (1996), which I read at the source and re-derived by hand for this case.
- Item 13 ("all cases"): I went through `PROOF.md` line by line and found no gap. I also tested its explicit recipe with my own code for all 38 odd prime powers q ≤ 131. This is my reading of an unrefereed proof, not a guarantee.

**Novelty (13 items): 0 already known, 13 nothing found, 0 couldn't tell.**

- I found no statement of any of these values, nor of the general family, in anything public before 8 Dec 2026.
- The record is quoted correctly: the survey (revision #18, 24 Apr 2026, the latest) still lists R(K_{2,2}, K_{2,19}) as 28/29.
- **Important caveat for items 2, 4, 7, 8, 10, 12 (q ≡ 3 mod 4) and that half of item 13:** the witness graph is not new. It is the graph Li–Lin–Peng published in 2021 to prove r(C4, B_{q²−q−2}) = q² + q − 1. They do not state the K_{2,n} consequence, but it follows from their graph by a three-line argument. For these items "nothing found" means "not stated anywhere I could find", not "a new construction".
- For items 1, 3, 5, 6, 9, 11 (q ≡ 1 mod 4, including the headline R(C4, K_{2,19}) = 29) the graph differs from the published one, and the published one fails.

## 1. Validity

### My checker

`checker/mycheck.py` was written from the survey's definition of R(G,H) before I opened `claim/check.py`. A graph F on N vertices with no C4 subgraph, whose complement has no K_{2,n} subgraph, gives R(C4, K_{2,n}) ≥ N + 1. It has three routes:

- **A:** bitset counts of common neighbours and common non-neighbours for every pair.
- **B:** a literal search on the 0/1 strings.
- **C:** brute force over all 4-tuples and all (pair, n-subset) choices, for tiny graphs only.

Tests (`checker/test_mycheck.py`, output in `out/test_mycheck_output.txt`):

- Routes A, B and C agree on 6000 random (graph, n) instances.
- Exhaustive over all labelled graphs: witnesses for (C4, K_{2,2}) exist on 5 vertices and none on 6, matching the published R = 6.
- Published examples that should pass, and do:
  - C5 for n = 2;
  - the Petersen graph for n = 5 (R = 11);
  - the polarity graph ER(q) for n = q² − q + 1, q = 2, 3, 5, 7, 11 (Harborth–Mengersen Theorem 2), each also failing for n − 1;
  - ER(q) minus an absolute vertex and a neighbour for n = q² − q, q = 3, 5, 7; this reproduces the published R(C4, K_{2,20}) = 30.
- Damaged files that should fail, and do: one edge added (a C4 appears), one edge removed (a K_{2,n} appears), asymmetric matrix, loop, truncated file, non-0/1 character.

### Results on the claim's files

Output is in `out/run_all_output.txt` (route A) and `out/run_all_with_routeB_output.txt` (routes A and B, which agree on every file).

| Item | q | n | File | N | Edges | Max common nbrs | Max common non-nbrs | Bound shown | H–M upper | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 19 | q5_n19_N28 | 28 | 75 | 1 | 18 | ≥ 29 | 29 | pass |
| 1 | 5 | 19 | sa_n19_N28 | 28 | 75 | 1 | 18 | ≥ 29 | 29 | pass |
| 2 | 7 | 41 | q7_n41_N54 | 54 | 203 | 1 | 40 | ≥ 55 | 55 | pass |
| 3 | 9 | 71 | q9_n71_N88 | 88 | 423 | 1 | 70 | ≥ 89 | 89 | pass |
| 4 | 11 | 109 | q11_n109_N130 | 130 | 759 | 1 | 108 | ≥ 131 | 131 | pass |
| 5 | 13 | 155 | q13_n155_N180 | 180 | 1235 | 1 | 154 | ≥ 181 | 181 | pass |
| 6 | 17 | 271 | q17_n271_N304 | 304 | 2703 | 1 | 270 | ≥ 305 | 305 | pass |
| 7 | 19 | 341 | q19_n341_N378 | 378 | 3743 | 1 | 340 | ≥ 379 | 379 | pass |
| 8 | 23 | 505 | q23_n505_N550 | 550 | 6555 | 1 | 504 | ≥ 551 | 551 | pass |
| 9 | 25 | 599 | q25_n599_N648 | 648 | 8375 | 1 | 598 | ≥ 649 | 649 | pass |
| 10 | 27 | 701 | q27_n701_N754 | 754 | 10503 | 1 | 700 | ≥ 755 | 755 | pass |
| 11 | 29 | 811 | q29_n811_N868 | 868 | 12963 | 1 | 810 | ≥ 869 | 869 | pass |
| 12 | 31 | 929 | q31_n929_N990 | 990 | 15779 | 1 | 928 | ≥ 991 | 991 | pass |

- Every file is rejected for n − 1, and one-edge-damaged copies of every file are rejected.
- The claim's `check.py`, run only after mine, gives the same N, edge counts and maxima for every file (`out/their_check_output.txt`).
- Every file is isomorphic to my own ER_q minus a self-polar triangle (`out/iso_test.txt`, `out/iso_test2.txt`), so the files are what the claim says they are.

### What the claim borrows

| Borrowed | Source | Says so? | Conditions hold? |
|---|---|---|---|
| R(C4, K_{2,n}) ≤ n + 2⌈√n⌉ when 2 ≤ s ≤ q − 1, with q = ⌈√n⌉, s = n − (q−1)² | Harborth & Mengersen, Australas. J. Combin. 13 (1996) 119–128, Theorem 1, formula (12) | Yes, read from the page image | Yes: for n = q² − q − 1, ⌈√n⌉ = q and s = q − 2, so 2 ≤ s ≤ q − 1 for every q ≥ 4. No prime-power condition is needed. |
| Previous lower bound n + 2q − 1 for prime-power q and s ≤ q − 2 | Same paper, Theorem 2, formula (14) | Yes | Yes |
| "28/29" for n = 19 | Survey DS1 rev #18, Sec. 3.3.1(f); also Harborth–Mengersen Table 1 and Dybizbański's thesis Table 3.1 | Yes, in all three | – |

I did not take the upper bound on trust. From the page images I re-derived Lemma 1, Lemma 2 (for m = 2) and the s = q − 2 part of the proof of Theorem 1, with p = n + 2q = q² + q − 1:

1. Inequality (4) gives q + 1 ≤ Δ ≤ q + 2.
2. Inequality (5) excludes any vertex of degree q + 1: it would need (q+1)(q−1) ≤ q² − 3.
3. So some vertex v has degree q + 2. Then (3) and (1) force every neighbour of v to send exactly q − 2 edges into the non-neighbourhood of v.
4. Two neighbours of v with q common non-neighbours inside N(v) always exist, and for them (2) demands 2q − 2 ≤ 2q − 4. Contradiction.

The argument is correct, and works for every integer q ≥ 3.

### Item 13: the proof

Line-by-line check of `PROOF.md`:

- **Reduction.** With N = q² + q − 2 and n = q² − q − 1, the complement has a K_{2,n} exactly when some pair x, y has |(N(x) ∪ N(y)) ∖ {x,y}| ≤ 2q − 3. Correct.
- **Sizes in ER_q.** |L_x ∪ L_y| = 2q + 1, and the four cases (2q − 1, 2q + 1, 2q, 2q − 1) are correct.
- **"No point outside T is adjacent to two points of T."** Correct: a common neighbour of a and b is the pole of ab, which is c.
- **x ~ y.** A violation gives the 4-cycle a–x–y–b in ER_q. Correct.
- **One absolute point.** Each of x, y meets T at most once. Correct.
- **Two absolute points.** A violation needs two vertices of T with secant polars, which the hypothesis excludes. Correct. For odd q an absolute point's polar is its tangent, so two absolute points are never adjacent.
- **Existence of T.**
  - q ≡ 3 (mod 4): e1, e2, e3 work because −1 is a non-square.
  - q ≡ 1 (mod 4): a and b of non-square norm ν with b ⊥ a, and c = a × b of norm ν². The facts used are standard and hold for all odd prime powers: a⊥ is anisotropic iff −(a·a) is a non-square, and binary forms are universal on non-zero values.

Independent numerical support, using my own GF(p^k) arithmetic and ER_q construction:

- **All triangles, q = 3, 5, 7, 9, 11, 13** (`out/er_theorem_small_q_all_triangles.txt`): ER_q − T is a witness exactly when T has at most one secant polar. The counts 15/20, 14/56 and 90/120 for q = 5, 7, 9 reproduce the claim's.
- **The recipe triangle, all 38 odd prime powers 3 ≤ q ≤ 131** including 9, 25, 27, 49, 81, 121, 125 (`out/recipe_test_all_odd_prime_powers_to_131.txt`): a witness every time.
- **Even q = 4, 8** (`out/er_theorem_even_q.txt`): no triangle works, consistent with the published R(C4, K_{2,11}) = 18.
- **q = 3:** the construction gives 10 vertices and R(C4, K_{2,5}) ≥ 11, the known value.

Small slips, none affecting the result:

- `PROOF.md` justifies the upper bound by "s = q − 2 ≤ q − 1", but Theorem 1 needs s ≥ 2. For q = 3 the bound holds instead through the n ∈ M clause (n = 5). The claimed items start at q = 5.
- `CLAIM.md` says the value for n = 14 is "the lower one, n + 2q − 1". In fact n = 14 has q = 4, s = 5, and R = 22 = n + 2q, one below the upper bound of 23. This is irrelevant to the claim.
- `CLAIM.md` calls `sa_n19_N28.txt` a "second, unrelated" graph. It is isomorphic to `q5_n19_N28.txt`, so it is not independent evidence. Item 1 does not need it.

## 2. Novelty

### The record

- **Survey:** DS1 revision #18 (24 Apr 2026), Sec. 3.3.1(f), gives "28/29" for n = 19. Radziszowski's page confirms #18 is the latest revision.
- **Baseline for n = 41, 71, …:** these lie outside the survey's table (n ≤ 21). The baseline is Harborth–Mengersen (14), n + 2q − 1 ≤ R ≤ n + 2q, quoted correctly.
- **Dybizbański (2013):** his improvement applies only to even n with s ≤ q/2. Here n = q² − q − 1 is odd, so there is no conflict. His thesis (Univ. of Warsaw, Nov 2013), whose Chapter 3 is the journal paper, still has 28–29 for n = 19 and no result on this family.

### The closest prior work

Li, Lin, Peng, "Ramsey numbers of quadrilateral versus books", arXiv:2108.11201 (2021), J. Graph Theory 103 (2023) 309–322. I read the arXiv version in full.

- Corollary 1: r(C4, B_{q²−q−2}) = q² + q − 1 for all prime powers q ≥ 4.
- Their lower-bound graph for odd q (Theorem 3 with t = q − 1) is ER_q ∖ {⟨0,0,1⟩, w_q, w_{q+1}}, built from a graph of Zhang–Chen–Cheng (2017). It has q² + q − 2 vertices, no C4 and minimum degree ≥ q.

How it relates to the claim (`checker/llp_graph_test.py`, `out/llp_graph_test.txt`):

- **q ≡ 3 (mod 4).** The three deleted vertices form a triangle whose polars are all external. This is the claim's graph: the claim's files are isomorphic to my ER_q minus such a triangle for q = 7, 11, 19, 23, 27, 31. Their paper only uses "non-adjacent pairs have few common non-neighbours". The K_{2,n} bound also needs "two adjacent vertices of degree q have no common neighbour", which is true for this graph by the 4-cycle argument in `PROOF.md`. So the value is a short, unstated corollary of a published graph.
- **q ≡ 1 (mod 4).** They delete ⟨0,0,1⟩ and its two absolute neighbours, a path and not a triangle. That graph is not a witness: for q = 5, 9, 13, 17 some adjacent pair has exactly n common non-neighbours. The claim's triangle has one secant polar and minimum degree q − 1, so it is a different graph.
- **No general theorem gives the claim.** K_{2,n} ⊂ B_n gives R(C4, K_{2,n}) ≤ R(C4, B_n), the wrong direction. "C4-free with minimum degree ≥ q on q² + q − 2 vertices" alone gives only R(C4, K_{2,q²−q}) ≥ q² + q − 1, which is weaker than the known value.

The survey's Sec. 4 item on R(C4, B_n) even says "compare to R(C4, K_{2,n}) in Section 3.3", yet keeps 28/29, which suggests the link had not been exploited in print.

### Sources read

Times are in `LOG.md`; files are in `sources/`.

- **DS1 rev #18:** Sec. 3.3.1, 3.3.2, Tables IVa–c, the C4-versus-books items and the reference list entries. Revision list at cs.rit.edu/~spr/ElJC/eline.html.
- **Harborth–Mengersen 1996:** all of pp. 119–126.
- **Dybizbański, PhD thesis "Liczby Ramseya z cyklem C4" (2013):** abstracts, Sec. 1.3.4, Chapter 3.
- **Li–Lin–Peng, arXiv:2108.11201v1:** in full. Crossref metadata of the journal version.
- **Dou–Li–Lin–Peng, arXiv:2506.10477 (2025):** abstract and introduction. It concerns generalised books.
- **Dewan–Gupta–Mishra, arXiv:2604.02086 and 2605.06253 (2026):** K_{2,n} versus long cycles only.
- **Boza–Radziszowski, arXiv:2311.13582, and Boza, arXiv:2409.12770:** scanned. Stars, books and multicolour only.
- **Lortz–Mengersen, JGT 2003:** abstract only.
- **OEIS A123938:** stops at n = 13, last edited 2018.
- **Abstracts of 2026 Zenodo records, read through DataCite:**
  - Boza, "On Quadrilateral–Book Ramsey Numbers" (24 Aug 2026): books only.
  - D'Ambrosio–Vergeres, "Five exact Ramsey numbers for pairs of complete bipartite graphs" (Aug 2026): R(K_{2,n}, K_{2,m}) only.
  - Murakami (Nov 2026), Kawane (7 Dec 2026), Yu (Dec 2026, two records): fans, stars, K_{3,·}.

### Searches

All are logged in `LOG.md`; raw results are in `sources/`.

- **Web search:** about 20 queries by problem name (C4 / quadrilateral / 4-cycle / K_{2,2} versus K_{2,n}), exact numbers (K_{2,19}, 28/29), method (polarity graph, self-polar triangle), authors, and one in Chinese.
- **arXiv API:** 17 title and abstract queries.
- **OpenAlex:** citing lists of Harborth–Mengersen (11 works), Li–Lin–Peng, both Zhang–Chen–Cheng 2017 papers, plus keyword searches.
- **DataCite (covers Zenodo, arXiv, figshare):** about 55 title, description and author queries, including all 2026 Ramsey records about bipartite graphs, C4 or quadrilaterals.
- **Crossref:** 5 bibliographic queries for journal papers since 2013; nothing on C4 versus K_{2,n}.
- **GitHub repository search:** 6 queries, no hits.
- **Zenodo's own search:** 8 queries before it blocked me; its full-text matching was too loose to be useful.

### What I could not read

- **Dybizbański, JCMCC 87 (2013) 137–145.** Paywalled. Covered by the thesis chapter, which states it contains that paper's results, and by the survey's description.
- **Journal version of Li–Lin–Peng.** Paywalled. The abstract matches arXiv v1; it has 17 references against 16.
- **Chen–Zhang–Zhang, "Star-quadrilateral Ramsey number and beyond", Adv. Math. (China) 54(2) (2025).** A survey in Chinese; abstract only. The April 2026 survey cites it and still has 28/29.
- **Boza's Zenodo paper of Aug 2026, full text.** Zenodo returned 403 after my first queries. The abstract is about books only.
- **Zhang–Chen–Cheng 2017 (Discrete Math. and Finite Fields Appl.), Wu–Sun–Zhang–Radziszowski 2015, Lortz–Mengersen 2002/2006, Lortz 2006.** Paywalled. They concern stars, wheels, K_{2,m} versus K_{2,n} with m ≥ 2 on both sides, and K_{3,n}.
- **zbMATH and MathSciNet reviews, Google Scholar and Semantic Scholar citing lists, ResearchGate, academia.edu.** Blocked (403 or 429).

None of these is an obvious home for the result: the two that deal with R(C4, K_{2,n}) directly are covered by the thesis and the 2026 survey. So I keep "nothing found" rather than "couldn't tell".

### Later than the claim (not counted)

- Mahmud, "Three exact book and K2,n Ramsey numbers from recent strongly regular graphs", Zenodo, 9 Dec 2026. It concerns R(K_{2,22}, K_{2,22}) and books, and is unrelated to C4.

## 3. What worried me

1. **The q ≡ 3 (mod 4) half is thin as a novelty.** Items 2, 4, 7, 8, 10, 12 and that half of item 13 reuse a published graph and add a three-line observation. A referee would call it a remark on Li–Lin–Peng. I scored these "nothing found" because no source states the values, but a stricter reading of "follows easily from something known" could score them as known. The q ≡ 1 (mod 4) half, including n = 19, does not have this problem.
2. **The field is crowded right now.** DataCite shows dozens of Zenodo notes from Aug–Dec 2026 settling open cells of the survey, several on C4 Ramsey numbers. I searched titles and abstracts thoroughly, but a note posted days before 8 Dec with an unusual title, or one not registered with DataCite, could have escaped.
3. **Item 13 rests on my own reading** of a short, unrefereed proof plus computation up to q = 131. I found no gap.
4. **The upper bound comes from a single 1996 paper.** I re-derived the case needed, and it is consistent with every known value in the survey's table.
5. **The three small slips in the claim text** listed under item 13. None changes a verdict.

## Files

- `verdicts.csv`: one line per item.
- `LOG.md`: timed log of actions, searches and pages.
- `checker/`:
  - `mycheck.py`: my checker.
  - `test_mycheck.py`: published and damaged examples.
  - `run_all.py`: all items.
  - `er_theorem_test.py`, `recipe_test.py`: item 13.
  - `llp_graph_test.py`: comparison with the Li–Lin–Peng graph.
  - `iso_test.py`, `iso_test2.py`, `iso_test2_q31.py`: isomorphism checks.
- `out/`: all outputs, including `their_check_output.txt` from the claim's checker.
- `sources/`: downloaded papers, extracted text, and raw search results.
