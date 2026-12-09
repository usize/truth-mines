# REPORT — claim-0a00, item 1: R(C4, K_{2,19}) = 29

Checked on 2026-12-09, 20:02 – 20:22 UTC. The claim was made by a session that began 2026-12-08 15:34 UTC.
`PACK.md` asks for item 1 only, to settle a disagreement between two earlier checkers.

## Summary

| Question | valid | not valid | couldn't tell |
|---|---|---|---|
| 1. Is it valid? | **1** | 0 | 0 |

| Question | already known | nothing found | couldn't tell |
|---|---|---|---|
| 2. Is it new? | **1** | 0 | 0 |

- **Item 1 is valid.** My own checker accepts `graphs/q5_n19_N28.txt` (28 vertices, no C4, complement has no
  K_{2,19}), so R ≥ 29. The upper bound R ≤ 29 is Harborth–Mengersen 1996, Theorem 1; I read it at the source
  and re-derived the n = 19 case by hand.
- **Item 1 was already known when the claim was made.** A 2-colouring of K_28 for exactly this cell, with the
  conclusion "≥ 29, which rules out 28 and would settle the cell at 29", was public in
  `github.com/alejandrozarco/ramsey-cells` (directory `k2x2-k2x19-lb29/`) and archived on Zenodo
  (doi 10.5281/zenodo.23234619) from 8 October 2026 at the latest, two months before the claim.
  I downloaded both copies. The witness passes my checker and is isomorphic to the claim's graph.
- **On the disagreement: I agree with checker Y.** Everything Y relied on checks out. Checker X's
  "nothing found" does not argue against that deposit; X did not find it. X's searches by exact number and
  by problem name miss it because the deposit's title and abstract never name K_{2,19} (I saw the same in my
  own searches).

What "already known" means here: the earlier deposit is AI-produced, unreviewed, and calls itself
"computation records … nothing here is a claim". It gives the witness and draws the conclusion, but it has
no general family and does not mention polarity graphs. If only peer-reviewed or human-authored sources
count as prior work, the verdict would fall back to "nothing found", since I found no such source.

## 1. Validity

### 1.1 What the claim needs

R(C4, K_{2,19}) = 29 needs two things:

1. **Lower bound R ≥ 29:** a graph on 28 vertices with no C4 whose complement has no K_{2,19}. This is the
   claim's own contribution (the file).
2. **Upper bound R ≤ 29:** borrowed from Harborth–Mengersen 1996, Theorem 1. Not re-proved in the claim.

### 1.2 Lower bound: my checker

`checker/mycheck.py` was written from the definition in DS1 Sec. 1 before I opened the claim's `check.py`.
It runs two different tests for each property and requires them to agree:

- C4: a literal search for four vertices a–b–c–d–a, and "no pair has two common neighbours".
- K_{2,19} in the complement: for every pair {x, y}, list the other vertices adjacent to neither, and
  separately a matrix product on the complement.

Tests (`out/selftest.txt`), all as expected:

| Input | n | Expected | Got |
|---|---|---|---|
| C5 (R(C4,C4) = 6) | 2 | accept | accept |
| Petersen graph (R(C4,K_{2,5}) = 11) | 5 | accept | accept |
| ER_5, 31 vertices (Harborth–Mengersen's graph; R(C4,K_{2,21}) = 32) | 21 | accept | accept |
| C5 | 1 | reject | reject |
| Petersen (R(C4,K_{2,4}) = 9) | 4 | reject | reject |
| ER_5 (R(C4,K_{2,20}) = 30) | 20 | reject | reject |
| claim file + one edge | 19 | reject | reject (C4 found) |
| claim file − one edge | 19 | reject | reject (pair with 19 common non-neighbours) |
| claim file, asymmetric / loop / short row | 19 | reject | reject (malformed) |

A stronger test of the convention (`checker/exh.c`, `out/exhaustive_small.txt`): over **all** C4-free graphs
on N ≤ 16 vertices (from `nauty-geng -f`; 1,318,017,549 graphs at N = 16) the same witness condition gives
R(C4, K_{2,n}) = 6, 8, 9, 11, 12, 14, 15, 16 for n = 2..9, exactly the values in DS1 Tables IVb and IVc.
So the condition my checker tests is the published problem, not a variant of it.

Result on the item (`out/item1.txt`):

```
graphs/q5_n19_N28.txt, n=19: N = 28, 75 edges, degrees 4^2 5^14 6^12
  red C4: NONE (max common neighbours of a pair = 1)
  blue K_{2,19}: NONE (max common non-neighbours of a pair = 18)
  ACCEPT: witness for R(C4,K_{2,19}) >= 29
```

The same file is rejected for n = 18, as it must be (R(C4, K_{2,18}) = 27 < 29).
The second file `sa_n19_N28.txt` is also accepted and is isomorphic to the first (`out/iso_n19.txt`).

Afterwards I ran the claim's `check.py` (`out/their_checker_output.txt`). It agrees with mine on the claim
file for n = 19 and n = 18, on my damaged file, and on the earlier GitHub witness.

**Lower bound, this case: confirmed.**

### 1.3 Upper bound: the borrowed result

Source: M. Harborth and I. Mengersen, *Some Ramsey numbers for complete bipartite graphs*, Australas. J.
Combin. 13 (1996) 119–128. I read pp. 119–124 (the OCR text drops formulas, so I read (1)–(5) and (12) from
the page images).

Theorem 1, formula (12), says r(C4, K_{2,n}) ≤ n + 2⌈√n⌉ when n ∈ {2, 5, 37, 3137} or 2 ≤ s ≤ q − 1, where
q = ⌈√n⌉ and s = n − (q − 1)². For n = 19: q = 5, s = 3, and 2 ≤ 3 ≤ 4. **The condition holds and the bound
is 19 + 10 = 29**, as the claim says.

I did not take the theorem on trust. Here is the n = 19 case in full (arithmetic recomputed in
`checker/hm_upper_n19.py`, `out/hm_upper_n19.txt`). Suppose K_29 is coloured with no green C4 and no red
K_{2,19}. For a vertex v of green degree d with green neighbours u_1..u_d, let g_i be the number of green
edges from u_i to the 28 − d red neighbours of v.

- (1) Σ g_i ≤ 28 − d: a red neighbour of v with two green neighbours among the u_i closes a green C4 through v.
- (3) g_i ≥ 10 − d: otherwise u_i and v have at least 19 common red neighbours.
- (2) g_i + g_j ≥ 10 − d + c_ij, where c_ij counts the other u_k that are red to both u_i and u_j:
  otherwise u_i and u_j have at least 19 common red neighbours.
- Each u_i has at most one green neighbour among the other u_k (else a green C4 through v).

Then:

1. Maximum green degree Δ ≥ 6: at a vertex of degree Δ, Δ − 1 ≥ g_i ≥ 10 − Δ.
2. Δ ≤ 7: c_12 ≥ d − 4, so g_1 + g_2 ≥ 6, so all but the smallest g_i are ≥ 3, so Σ g_i ≥ 3d; with (1), 3d ≤ 28 − d.
3. No vertex has degree 6: (3) and (1) give 6·4 = 24 ≤ 22, false. So Δ = 7.
4. At a vertex of degree 7: every g_i ≥ 3 and Σ g_i ≤ 21, so every g_i = 3.
5. The green edges among u_1..u_7 form a matching. Take a matched pair, or any pair if the matching is empty:
   the other five u_k are red to both, so c_ij = 5 and (2) demands g_i + g_j ≥ 8. But g_i + g_j = 6.
   Directly: the pair has at least (21 − 3 − 3) + 5 = 20 ≥ 19 common red neighbours. Contradiction.

This matches the paper's proof step for step (their case s = q − 2). I found no gap.
**Upper bound: confirmed for n = 19.**

### 1.4 Things the claim borrows

| Borrowed | Source | Says so? | Conditions hold? |
|---|---|---|---|
| R(C4, K_{2,19}) ≤ 29 | Harborth–Mengersen 1996, Thm 1 (12) | Yes, read at source | Yes (q = 5, s = 3); case re-derived |
| Previous status "28/29" | DS1 rev #18 (24 Apr 2026), Sec. 3.3.1(f) | Yes, read at source | – |
| 28 ≤ R (old lower bound) | Harborth–Mengersen 1996, Thm 2 (14) | Yes | q = 5 prime power, s = 3 ≤ q − 2 |
| R(C4, K_{2,18}) = 27 (used as a sanity check only) | Dybizbański 2013, via DS1 and his thesis summary | Both list 27 for n = 18 | Paper itself not read (paywalled) |

### 1.5 Scope

I scored only the n = 19 case. I did not check the other files, or `PROOF.md` beyond reading it; the claim's
"all odd prime powers q" statement is outside item 1.

**Verdict on validity: valid.**

## 2. Novelty

### 2.1 The record the claim says it beats

- DS1 rev #18, Sec. 3.3.1(f): "The values and bounds in larger cases of R(K_{2,2}, K_{2,n}) are 20, 22, 22,
  24, 25, 26, 27, 28/29, 30 and 32 for 12 ≤ n ≤ 21". The eighth entry is n = 19. **The claim quotes it correctly.**
- The author's page lists #18 (24 April 2026) as the latest revision, and its PDF is byte-identical to the
  journal's. **No newer edition or correction.**

So in the refereed literature and the standard table the cell was open. It was not open on the public web.

### 2.2 The earlier deposit (what checker Y relied on)

`github.com/alejandrozarco/ramsey-cells`, directory `k2x2-k2x19-lb29/`. I checked each of Y's statements myself.

| Y's statement | What I found |
|---|---|
| README table lists "R(K_{2,2}, K_{2,19}) \| 28/29 \| K_28" | Confirmed, at the first commit, at tags v1.0 and v1.1, and at HEAD. |
| Directory README says the colouring "rules out 28 and would settle the cell at 29" | Confirmed, word for word, already in the first commit. |
| Witness header: "Found 2026-08-22 by prescribed-automorphism SAT search" | Confirmed. |
| First commit 7637a04, author date 2026-08-23, commit date 2026-08-25; witness unchanged since | Confirmed. sha256 0e78cf5e… is identical at 7637a04, v1.0, v1.1 and HEAD. |
| Zenodo v1.1, doi 10.5281/zenodo.23234619, created 2026-10-08; witness byte-identical | Confirmed. I downloaded the 69 MB archive (md5 matches Zenodo's listing) and extracted the witness: same sha256. |
| The witness passes the checker for n = 19 | Confirmed with my checker, for both the GitHub and the Zenodo copy (`out/prior_witness_check.txt`, `out/zenodo_witness_check.txt`). |
| Its colour-1 graph is isomorphic to the claim's graph | Confirmed, with an explicit vertex map verified entry by entry (`out/iso_n19.txt`). |
| Cited by a third party in November 2026 | Confirmed: `arhancanli/quantavane-zarankiewicz-ramsey-cells` README, commits of 20–21 Nov 2026. |

**Are the dates trustworthy?** Git author and commit dates can be set to anything, so I did not rely on them.
These timestamps are set by servers the depositor does not control:

- GitHub API: repository created 2026-08-21; release v1.1 published 2026-10-08T09:01:44Z at commit 8f312da,
  which contains the witness.
- DataCite: DOI 10.5281/zenodo.23234619 registered 2026-10-08T09:02:00Z (v1.0 on 2026-10-06).
- Zenodo: record created 2026-10-08T09:01:59Z, open access; published files cannot be swapped afterwards.
- GitHub events: the last push was 2026-12-07T14:46:30Z, about 25 hours before the claim's session began, and
  its head commit is the one I cloned. So nothing in the repository was changed after the claim.
- Third parties opened issues on the repository on 2026-11-19 and 2026-12-01, so it was public and being read.

The firm date is therefore **8 October 2026** (Zenodo). The August date rests on git metadata alone.

**Is it a copy of `usize/truth-mines`?** No. It predates the claim by two months and does not mention that
repository.

### 2.3 Weighing the two checkers

- **Y** found the deposit; every factual statement in Y's note is confirmed above.
- **X** read the refereed literature carefully and searched widely, but lists the ramsey-cells deposit nowhere,
  neither as found nor as dismissed. X's GitHub search was "6 queries, no hits". X's analysis of Li–Lin–Peng
  (the claim's q = 5 graph is not their graph) is right (I re-verified it, §2.5), but it is beside the point
  once an identical witness is public.
- X even noted the risk: "a note posted … with an unusual title, or one not registered with DataCite, could
  have escaped". That is what happened, except that this one is registered with DataCite; its title and
  abstract simply do not mention K_{2,19}.

### 2.4 My own searches

Full list with times in `LOG.md`; raw results in `out/datacite_arxiv_searches.txt` and `sources/`.

- Web search: 6 queries by problem name, exact numbers and method. None surfaces the deposit or any other
  source for the value.
- GitHub repository search: 6 queries. `ramsey cells` returns the deposit as the first hit.
- DataCite: 16 queries. Only the ramsey-cells records are relevant.
- arXiv API: 10 queries. Nothing on R(C4, K_{2,19}).
- Three other 2026 repositories of Ramsey witnesses (cloned and grepped): nothing on this cell.
- Abstracts of four 2026 Zenodo notes on neighbouring problems: none covers it.

I found no earlier source than the ramsey-cells deposit, and no refereed source at all.

### 2.5 Does it follow easily from something known?

Not from a published theorem, as far as I found. Two checks:

- **The claim's description is accurate.** `checker/er5_triples.py` (`out/er5_triples.txt`) deletes every one of
  the 4,495 triples of vertices from ER_5 and tests the result with my checker. Exactly 15 deletions give a
  witness for n = 19. All 15 are triangles of non-absolute points (15 of the 20 such triangles, as the claim
  says), and the claim's file is isomorphic to one of them.
- **Li–Lin–Peng's graph does not do it.** I read arXiv:2108.11201 (Theorems 1–3, Corollaries 1–2, Sec. 3.2).
  Corollary 2 gives r(C4, B_18) = 29 from the 28-vertex graph ER_5 ∖ {⟨0,0,1⟩, w_5, w_6}, where w_5, w_6 are
  the two non-adjacent absolute neighbours of ⟨0,0,1⟩. That triple is a path, and no path deletion is among
  the 15 witnesses. So X's statement that the q = 5 case is not a corollary of that paper is correct.
  (r(C4, B_18) = 29 itself implies nothing here: K_{2,19} is not a subgraph of B_18.)

So the value is a short step from known material (a known graph family, a new choice of three vertices), but
I found no place that takes the step other than the deposit in §2.2, which found the same graph by SAT search.

**Verdict on novelty: already known** — `github.com/alejandrozarco/ramsey-cells`, `k2x2-k2x19-lb29/`,
archived as doi 10.5281/zenodo.23234619 (8 October 2026).

## 3. Later than the claim (not counted)

- Zenodo 10.5281/zenodo.24996192 (Mahmud, 9 Dec 2026), on R(K_{2,n}, K_{2,m}) and books. Abstract only; unrelated to C4.
- Zenodo 10.5281/zenodo.24994501 (Kawane, new version 9 Dec 2026), C4 versus stars. Unrelated.

## 4. What I could not read

- **Dybizbański, JCMCC 87 (2013) 137–145** (paywalled). It is the one refereed paper after 1996 on exactly this
  problem. I read the author's thesis summary instead (in Polish, mimuw.edu.pl, `sources/dyb/`). It states that
  paper's main theorem: for even n with q = ⌈√n⌉ odd and n − (q−1)² ≤ q/2, R(C4, K_{2,n}) ≤ n + 2q − 1. With
  that theorem and a computer search it lists exact values for n = 14, 15, 18 and 38 only. The theorem does not
  apply to n = 19 (odd), and the summary lists no value for it; checker X reports the thesis table still has
  28–29. So I do not think the paper holds the result, but I did not see the paper itself.
- **Chen–Zhang–Zhang 2025 survey on C4 Ramsey numbers** (Chinese; cited by DS1 as [ChenZZ7]). Not attempted.
  DS1 rev #18 postdates it and keeps 28/29.
- **Journal version of Li–Lin–Peng (J. Graph Theory 2023).** Paywalled; I read the arXiv version (§2.5).
- **Full texts of the four 2026 Zenodo notes** in §2.4. Abstracts only.
- **Google Scholar, MathSciNet, zbMATH.** Not attempted.
- **Wayback Machine and Software Heritage** have no snapshot of the ramsey-cells repository, so I have no
  archive-based date for it. The Zenodo/DataCite date stands in for one.

None of these could change the verdict: they could only add a second, earlier source.

## 5. What worried me

1. **The prior source is weak as scholarship, strong as evidence.** It is an unreviewed, AI-produced
   repository that disclaims making claims. But the witness is public, dated by Zenodo, checkable in a second,
   and the README states the consequence. I counted it. A reader with a stricter rule should read the
   verdict as "nothing found in the refereed literature; identical witness public since Oct 2026".
2. **The claim's novelty check missed it**, as did checker X and ordinary web search. It is findable through
   GitHub's repository search ("ramsey cells") and DataCite title search, not by the number 19.
3. **Same graph.** The earlier witness and both of the claim's n = 19 files are one graph up to isomorphism.
   That is unsurprising if the extremal graph is unique or nearly so, and I saw no sign of copying: the
   claim's file is a relabelling, and its ER_5-minus-triangle description is absent from the earlier deposit.
4. **The upper bound rests on one 1996 paper.** I re-derived the case needed, and the exhaustive small-case
   run agrees with the table that paper feeds, so I am not worried about it.
5. **Scope.** The claim's larger statement (all odd prime powers q) is not judged here. The earlier deposit
   contains only n = 19.

## 6. Files in this folder

- `verdicts.csv` — one line, item 1.
- `LOG.md` — every search and page, with times.
- `checker/mycheck.py` — my checker. `make_tests.py`, `run_tests.sh` — its tests.
- `checker/convert_edgecolor.py`, `iso.py` — for the earlier witness. `exh.c` — exhaustive small cases.
  `er5_triples.py` — all 3-vertex deletions of ER_5.
  `hm_upper_n19.py` — arithmetic of §1.3. `dc_search.py` — DataCite and arXiv queries.
- `out/` — all outputs named above.
- `sources/` — survey, Harborth–Mengersen paper, Li–Lin–Peng, Dybizbański's summary, GitHub API responses,
  Zenodo and DataCite records. `sources/github/ramsey-cells-evidence/` holds the earlier witness, the READMEs
  (at the first commit, at v1.1 and at HEAD) and `git_evidence.txt` (full log, tags, hashes). I deleted the
  full clones (600 MB) and the 69 MB Zenodo zip after use; both can be fetched again from the URLs in `LOG.md`.
- `work/` — test inputs, a copy of the claim's checker, the compiled `exh`.
- `mycheck.py` needs only Python 3. `iso.py` and `er5_triples.py` also need `networkx`
  (`pip install --target work/pylib networkx`, then `PYTHONPATH=work/pylib`); `exh.c` needs `nauty-geng`.
