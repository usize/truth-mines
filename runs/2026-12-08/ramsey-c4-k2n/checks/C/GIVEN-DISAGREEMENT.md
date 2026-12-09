# The two earlier checkers on item 1

Both found item 1 **valid**. They differ on whether it is **new**.

## Checker X: nothing found

Note on item 1:

> q=5 (1 mod 4). Both files (q5 and sa; they are isomorphic to each other) pass my checker: 28 vertices, no C4, complement has no K_{2,19}, so R>=29; R<=29 is Harborth-Mengersen 1996 Thm 1 (read; proof re-derived). DS1 rev #18 (24 Apr 2026) still lists 28/29; Dybizbanski's thesis table also 28-29. Graph differs from the Li-Lin-Peng book graph (theirs fails for K_{2,19}).

From X's report, the novelty section:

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

## Checker Y: already known

Note on item 1:

> Own checker accepts both n=19 files; upper bound 29 is Harborth-Mengersen Thm 1 (in DS1). A K_28 colouring for R(K_{2,2},K_{2,19})>=29 was public in github.com/alejandrozarco/ramsey-cells (k2x2-k2x19-lb29/) since 2026-08-25 and on Zenodo (10.5281/zenodo.23234619) since 2026-10-08; it passes my checker and is isomorphic to the claim's graph. That deposit is AI-produced and unreviewed. The claim's second graph sa_n19 is isomorphic to its first.

From Y's report:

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

