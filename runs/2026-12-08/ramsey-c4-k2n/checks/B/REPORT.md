# REPORT — claim-ac03: R(C4, K_{2,n}) = n + 2q for n = q² − q − 1, q an odd prime power

Checked on 2026-12-09 (about 18:45–19:15 UTC). Claim made in a session that began 2026-12-08 15:34 UTC.

## Summary

| | valid | not valid | couldn't tell |
|---|---|---|---|
| **Is it valid?** (13 items) | 13 | 0 | 0 |

| | already known | nothing found | couldn't tell |
|---|---|---|---|
| **Is it new?** (13 items) | 1 (item 1) | 12 (items 2–13) | 0 |

- **Validity.** My own checker accepts all 13 graph files, so every lower bound in items 1–12 holds. The
  upper bound is Harborth–Mengersen 1996, Theorem 1, which I read at the source and re-derived by hand for
  the case used. The general proof (item 13) survived a line-by-line check, a second derivation of my own,
  and exhaustive computation for q ≤ 31.
- **Item 1 is not new.** A 2-colouring of K_28 proving R(K_{2,2}, K_{2,19}) ≥ 29 has been public in
  `github.com/alejandrozarco/ramsey-cells` (directory `k2x2-k2x19-lb29/`) since its first commit on
  2026-08-25, and in its Zenodo archive since 2026-10-08. That is more than three months before the claim.
  My checker accepts that colouring, and its C4-free colour class is **isomorphic** to the claim's graph.
- **Items 2–13: nothing found that states these values**, but with an overlap that the claim does not
  mention. For q ≡ 3 (mod 4) (items 2, 4, 7, 8, 10, 12) the witness graph is already in print: it is the
  graph used by Li, Lin and Peng (arXiv 2108.11201, J. Graph Theory 2023) to prove
  R(C4, B_{q²−q−2}) = q²+q−1. They proved only the book property; that the same graph also has no blue
  K_{2,q²−q−1} is not stated there. For those items the new content is a short extra check on a published
  graph.
- The claim's own novelty search missed both of these sources.

## 1. Validity

### 1.1 My checker

`mycheck.py` was written from the definition in DS1 and Harborth–Mengersen before I opened the claim's
`check.py`. A graph G on N vertices gives R(C4, K_{2,n}) ≥ N+1 exactly when

- (a) G has no 4-cycle, and
- (b) no two distinct vertices u, v have n further vertices adjacent to neither (u, v may be adjacent or not).

It has a fast bitset method and, for small N, a literal enumeration (`--slow`); the two must agree.

**Tests that should pass** (`exp_tests.py`, output `out/exp_tests.txt`): C5 for R(C4,C4) = 6; the Petersen
graph for R(C4,K_{2,5}) = 11; and the constructions of Harborth–Mengersen Theorem 2 built by my own code
for q = 2, 3, 4, 5, 7, 8, 9 (ER(q); ER(q) minus an absolute vertex and one neighbour; ER(q) minus an
absolute vertex and three neighbours). All were accepted at the published n and rejected at n − 1 where
the published value says they must be.

**Tests that should fail:** every one of the 378 single-edge changes to the claim's q=5 file is rejected
(0 of 303 additions and 0 of 75 deletions pass); asymmetric, truncated and looped files are rejected.

**Exhaustive cross-check** (`sat_small.py`, `out/sat_small.txt`): a SAT search straight from the definition
reproduces the published values R(C4,K_{2,n}) = 6, 8, 9, 11, 12, 14 for n = 2..7 (satisfiable at R−1 with
the witness accepted by my checker, unsatisfiable at R).

### 1.2 Result on every item (`out/mycheck_all.txt`)

| item | file | n | N | max common neighbours | max common non-neighbours | verdict |
|---|---|---|---|---|---|---|
| 1 | q5_n19_N28 | 19 | 28 | 1 | 18 | accept |
| 1 (second graph) | sa_n19_N28 | 19 | 28 | 1 | 18 | accept |
| 2 | q7_n41_N54 | 41 | 54 | 1 | 40 | accept |
| 3 | q9_n71_N88 | 71 | 88 | 1 | 70 | accept |
| 4 | q11_n109_N130 | 109 | 130 | 1 | 108 | accept |
| 5 | q13_n155_N180 | 155 | 180 | 1 | 154 | accept |
| 6 | q17_n271_N304 | 271 | 304 | 1 | 270 | accept |
| 7 | q19_n341_N378 | 341 | 378 | 1 | 340 | accept |
| 8 | q23_n505_N550 | 505 | 550 | 1 | 504 | accept |
| 9 | q25_n599_N648 | 599 | 648 | 1 | 598 | accept |
| 10 | q27_n701_N754 | 701 | 754 | 1 | 700 | accept |
| 11 | q29_n811_N868 | 811 | 868 | 1 | 810 | accept |
| 12 | q31_n929_N990 | 929 | 990 | 1 | 928 | accept |

Each file is tight: the q=5 file is rejected for n = 18. Afterwards I ran the claim's `check.py`
(`out/claim_checker_output.txt`); it reports the same N, edge counts and maxima on all 13 files.

### 1.3 What the claim borrows

**Upper bound R(C4, K_{2,n}) ≤ n + 2⌈√n⌉ for 2 ≤ s ≤ q−1** (q = ⌈√n⌉, s = n − (q−1)²):
Harborth and Mengersen, Australas. J. Combin. 13 (1996) 119–128, Theorem 1. Read at the source (page images,
because the OCR text is lossy). For n = q² − q − 1 one has ⌈√n⌉ = q and s = q − 2, so the condition holds
for q ≥ 4 and the bound is n + 2q = q² + q − 1. The theorem needs no prime-power assumption.

I re-derived the proof for s = q − 2 (m = 2, p = n + 2q, green = C4-free colour):

- Lemma 1 (1)–(3) are direct counts and are correct.
- Lemma 2 (4) gives q+1 ≤ Δ_g ≤ 2 + ⌊(n+1)/(q−1)⌋ = q+2; (5) rules out any vertex of green degree q+1.
  So Δ_g = q+2.
- For v of green degree q+2, (3) gives g_i ≥ q−2 for each neighbour and (1) gives Σ g_i ≤ q² − 4 =
  (q+2)(q−2), so all g_i = q−2.
- The green graph inside N_g(v) is a matching, so some two neighbours have q common red neighbours inside
  N_g(v); then (2) gives g_i + g_j ≥ 2q−2 > 2q−4. Contradiction.

I found no gap. The 2025 survey of Chen, Zhang and Zhang restates the consequence as
"R(C4, K_{2,(q−1)²+s}) = q²+s or q²+s+1 for 2 ≤ s ≤ q−2", which agrees.

**Record for n = 19:** DS1 revision #18 (24 April 2026), Section 3.3.1(f): "20, 22, 22, 24, 25, 26, 27,
28/29, 30 and 32 for 12 ≤ n ≤ 21". Confirmed at the source; n = 19 is 28/29. Revision #18 is the latest
(checked on Radziszowski's page and the EJC page).

**Dybizbański:** his thesis (Chapter 3) proves R ≤ n + 2q − 1 only for even n with q odd and s ≤ q/2. Here
n is odd and s = q − 2, so there is no conflict. His table also has 28–29 for n = 19.

### 1.4 Item 13: the proof for every odd prime power

"These cases" (items 1–12) are settled by the files. "All cases" rests on `PROOF.md`, which I checked
three ways.

**Line by line.** Each step holds:

- ER_q has no C4, and a point outside a triangle T is adjacent to at most one vertex of T.
- The count |U₀| = 2q−1, 2q+1, 2q, 2q−1 in the four cases is right, and for odd q two absolute points
  are never adjacent.
- The only dangerous pairs are two non-adjacent absolute points adjacent to two different vertices of T;
  that needs two secant polar lines, which the hypothesis excludes.
- Existence of T: a^⊥ is secant iff −(a·a) is a square (I checked the discriminant argument). For
  q ≡ 3 (mod 4) the standard basis has three external polars; for q ≡ 1 (mod 4) two vertices of
  non-square norm exist and give two external polars.

**Second derivation of my own**, by degrees: a pair is safe iff d(x)+d(y) minus the number of common
neighbours is at least 2q (adjacent) or 2q−2 (non-adjacent). Going through the cases gives the same
conclusion, and shows the hypothesis is also necessary.

**Computation** with my own construction of ER_q, including GF(9), GF(25), GF(27), GF(49)
(`er.py`, `exp_triangles.py`, `exp_alltri_big.py`, `exp_recipe.py`):

- For every odd prime power q ≤ 31, all triangles of ER_q were tested: deleting T works exactly when
  at most one polar is secant (zero mismatches in every case).
- The counts match the claim: 15/20, 14/56, 90/120 for q = 5, 7, 9.
- For q = 37, 41, 43, 47, 49, three triangles chosen by the criterion each gave a graph my checker accepts
  (`mine/`, `out/mycheck_mine.txt`), and three chosen against it each failed.
- For q = 4 and 8 no 3-vertex deletion works (`out/exp_subsets.txt`), consistent with
  R(C4,K_{2,11}) = 18.

One small imprecision: for q = 3 the proof cites the clause "s = q−2 ≤ q−1", but s = 1 there and the upper
bound comes from the clause n ∈ {2, 5, 37, 3137}. The statement is still true (R(C4,K_{2,5}) = 11 is
Harborth–Mengersen's own value).

## 2. Novelty

### 2.1 Item 1 (n = 19): already known

`github.com/alejandrozarco/ramsey-cells`, directory `k2x2-k2x19-lb29/`:

- The README table lists "R(K_{2,2}, K_{2,19}) | 28/29 | K_28"; the directory README says the colouring
  "rules out 28 and would settle the cell at 29".
- The witness file header reads "Found 2026-08-22 by prescribed-automorphism SAT search".
- First commit 7637a04607: author date 2026-08-23, commit date 2026-08-25. The witness file is unchanged
  since.
- Zenodo archive v1.1 (doi 10.5281/zenodo.23234619, concept doi 10.5281/zenodo.23196590), record created
  2026-10-08. I downloaded it and the witness inside is byte-identical to the GitHub file.
- The repository is cited by a third party in November 2026 (`arhancanli/quantavane-zarankiewicz-ramsey-cells`).

I converted the colouring and ran my checker: accepted for n = 19 (`out/ramseycells_k219_color1.txt`).
Its colour-1 graph is isomorphic to the claim's `q5_n19_N28.txt` (`out/iso_n19.txt`).

Caveat: that deposit is AI-produced, unreviewed, and calls itself "computation records … nothing here is
a claim". It is nonetheless a public, checkable witness for exactly this bound. It contains no general
family and does not mention polarity graphs.

### 2.2 Items 2–12 and 13: nothing found, with an overlap

No source I could read states R(C4, K_{2,q²−q−1}) = q²+q−1 for any q ≥ 7, or the general statement.
The two surveys treat the family as open: Chen–Zhang–Zhang 2025 (Theorem 3.8(5), Table 2) and DS1 rev. #18.
Any earlier publication of the general theorem would have settled n = 19, which DS1 still listed as
28/29 in April 2026.

**The overlap.** Li, Lin and Peng, "Ramsey numbers of quadrilateral versus books" (arXiv 2108.11201, 2021;
J. Graph Theory 103 (2023) 309–322), Theorem 3 and Corollary 1, prove R(C4, B_{q²−q−2}) = q²+q−1. Their
lower-bound graph for odd q and t = q−1 is ER_q minus {⟨0,0,1⟩, w_q, w_{q+1}}, on the same q²+q−2 vertices.

- For **q ≡ 3 (mod 4)** this is ER_q minus a triangle with three external polars, i.e. the claim's graph.
  My construction of it passes the K_{2,n} check for q = 7, 11, 19, 23, 27, 31, 43, 47, and the claim's
  q = 7 and q = 11 files are isomorphic to it (`out/iso_llp.txt`). My rebuild also reproduces their book
  property for every odd q ≤ 49, so I am confident it is their graph.
- For **q ≡ 1 (mod 4)** their graph deletes two absolute points and is *not* a K_{2,n} witness (an adjacent
  pair has n common non-neighbours; `out/exp_recipe.txt`). The claim's triangle deletion is a different
  graph there.

Li–Lin–Peng bound common non-neighbours only for non-adjacent pairs, which is all a book needs. The
K_{2,n} statement needs adjacent pairs too, and they do not make it. So for items 2, 4, 7, 8, 10, 12 the
graph is published and the claimed value follows from it by one further check; for items 3, 5, 6, 9, 11
I found neither the graph nor the value.

**Does it follow from a general theorem?** No. R(C4, K_{2,n}) ≤ R(C4, B_n) goes the wrong way, and there
is no general inequality R(C4, K_{2,n+1}) ≥ R(C4, B_n): for q = 4, R(C4, B_10) = 19 but R(C4, K_{2,11}) = 18.

**Item 13** is partly covered by known cases: q = 3 is Harborth–Mengersen's R(C4,K_{2,5}) = 11, and q = 5
is the ramsey-cells colouring.

### 2.3 Later material (not counted)

- `chrispbsmolen/ramsey-witnesses` added its Table IV group on 8–9 December 2026; it does not cover the
  n = 19 cell.
- Zenodo 10.5281/zenodo.24996192 was created 9 December 2026; unrelated values.
- `usize/truth-mines` was not opened, as instructed.

## 3. Sources read

Times and queries are in `searchlog.md`; downloaded copies are in `sources/`.

- Harborth, Mengersen, Australas. J. Combin. 13 (1996) 119–128 — whole paper.
- Radziszowski, DS1 revision #18 (24 Apr 2026) — Sections 3.3.1, 3.3.2, 5.3 and references; revision list.
- Dybizbański, PhD thesis (Polish) — abstract, Chapter 3, Chapter 6.
- Chen, Zhang, Zhang, Adv. Math. (China) 54(2) (2025) 292–314 — Sections 3, 3.4, 7.
- Li, Lin, Peng, arXiv 2108.11201 — whole paper.
- Dou, Li, Lin, Peng, arXiv 2506.10477; Boza–Radziszowski, arXiv 2311.13582; arXiv 2409.12770;
  arXiv 1710.06383; arXiv 2604.02086; arXiv 2605.06253 — searched for K_{2,n} content, none relevant.
- Boza, "On Quadrilateral–Book Ramsey Numbers", Zenodo 22086492 (Aug 2026) — no K_{2,n} content.
- `alejandrozarco/ramsey-cells`: README, FINDINGS.md, the n = 19 directory, commit history, issues, Zenodo record.
- `arhancanli/quantavane-zarankiewicz-ramsey-cells` README; `chrispbsmolen/ramsey-witnesses` README and
  COVERAGE_IV.md.
- Searches: web (English and Chinese), arXiv API, OpenAlex (citing works of Harborth–Mengersen,
  Dybizbański, Li–Lin–Peng, Zhang–Chen–Cheng, Lortz–Mengersen), Zenodo API, GitHub repository search.

## 4. What I could not read

- Dybizbański, JCMCC 87 (2013) 137–145: no full text online. I read his thesis chapter, which says it
  contains that paper's results, and two surveys' descriptions of it.
- Lortz–Mengersen (2002, 2003) and Liu–Du (Graphs Combin. 2025): paywalled.
- Zhang–Chen–Cheng, Discrete Math. 340 (2017), the source of the Li–Lin–Peng graph: full text not read.
- MathSciNet, zbMATH, Google Scholar; Semantic Scholar was rate-limited. GitHub code search needs a login.
- Chinese-language journals beyond the 2025 survey were not searched systematically.

None of these is an obvious home for the claimed values: the two surveys that postdate all of them still
list the family as open. The residual risk is an unindexed 2026 preprint or repository.

## 5. Things that worried me

- **The claim's novelty check was incomplete.** It missed the ramsey-cells colouring (public since August
  2026) and the Li–Lin–Peng graph, although it names three other cells that ramsey-cells also treats.
- **The "second, unrelated" n = 19 graph is not independent.** `sa_n19_N28.txt` is isomorphic to
  `q5_n19_N28.txt` (and to the ramsey-cells graph). It adds no evidence.
- `CLAIM.md` refers to a `work/` directory that is not in the pack.
- Isomorphism of the claim's files with ER_q minus a triangle was confirmed only for q ≤ 13 (q = 17 and
  q = 19 timed out, larger q not tried). This does not affect validity, which rests on the checker.
- The upper bound for n ≠ 19 is not in DS1's table; it rests on Harborth–Mengersen's Theorem 1, which I
  verified by hand rather than by computation.

## 6. Files in this folder

- `REPORT.md`, `verdicts.csv`, `searchlog.md`
- `mycheck.py` (my checker), `run_all.sh`, `out/mycheck_all.txt` (its output on every item)
- `exp_tests.py`, `sat_small.py`, `tests/` (published examples, damaged files)
- `er.py`, `exp_triangles.py`, `exp_alltri_big.py`, `exp_recipe.py`, `exp_subsets.py`, `iso.py`,
  `iso_llp.py`, `conv_edgelist.py`, `mine/` (my own witnesses for q = 37..49), `out/` (all outputs)
- `sources/` (downloaded papers, pages, API responses, the earlier n = 19 witness)
