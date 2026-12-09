# Check of claim-644c: 25 lower bounds on z(m,n;3,3)

Checked on 2026-12-09, from 18:44 to 18:56 UTC (about 12 minutes of the 4 hours). The claim was made on 2026-12-08 at 15:34 UTC.

## Summary

| question | count |
|---|---|
| 1. Valid? | **25 valid**, 0 not valid, 0 couldn't tell |
| 2. New? | **25 already known**, 0 nothing found, 0 couldn't tell |

- **Every matrix is correct.** All 25 pass a checker I wrote from the definition: right shape, only 0/1,
  the stated number of ones, no all-ones 3×3 submatrix. The two borrowed upper bounds (102 for 10×20, 101 for
  11×18) are as published, so the two exact values are also right.
- **None of the 25 bounds was new when the claim was made.** Each had been public for at least six weeks.
  - **Items 1 and 2** (z(10,20)=102, z(11,18)=101) are exact values in Tan's 2022 table (arXiv:2203.02283v2,
    Table 3, both printed bold, which the paper defines as exact). Tan's code repository has had the
    102-one and 101-one matrices since early 2022. The claim says it could not parse this table.
  - **Items 3, 4 and 5** (11×19 ≥ 106, 11×23 ≥ 123, 12×23 ≥ 134) are exact values with matrices in the GitHub
    repository `dfield/finite-zarankiewicz-closures` (July 2026). They also follow in one line from
    arXiv:2605.01120, which the claim cites.
  - **All 25 items** have a matrix with at least as many ones in the GitHub repository
    `joaoamaro70/zarankiewicz`, created 2026-10-24 and last pushed 2026-10-25 (GitHub's own dates). I ran my
    checker on those 25 matrices and all pass. In 21 cells the earlier number equals the claim's.
    **In 4 cells it is higher, so those claims were already beaten:** 15×22 (150 against 148), 15×23 (156
    against 152), 16×22 (158 against 156) and 16×23 (163 against 161).
- The claim's matrices are not copies of the earlier ones (none is identical and many have different row and
  column sums), so the work looks independent. It is a rediscovery.

## 1. Validity

### My checker

`src/my_checker.py` was written from the definition in Tan (arXiv:2203.02283) and Collins et al.
(arXiv:1604.01257) before I opened the claim's checker. It tests every triple of rows with bit masks and,
separately, every triple of columns with sets.

Tests of the checker (`out/my_checker_selftest.txt`, `out/small_exhaustive.txt`):

| test | expected | got |
|---|---|---|
| published 8×23 matrix with 94 ones (arXiv:2605.01120v3, Algorithm 5) | pass | pass |
| published 13×19 (118), 14×19 (126), 16×18 (136) matrices (arXiv:2608.26603, Appendix A) | pass | pass |
| claim's 10×20 file with one 0 changed to 1 | fail | fail (block found) |
| claim's 10×20 file with a 3×3 block planted and the count kept at 102 | fail | fail (block found) |
| one 1 changed to 0, a row dropped, a character changed to `2`, a short row | fail | fail (4 of 4) |
| published 8×23 matrix with one extra one | fail | fail (block found) |
| exhaustive maximum for 3×3, 3×4, 3×5, 3×6, 4×4, 4×5 against Tan's table (8, 10, 12, 14, 13, 16) | equal | equal |

### Results on the claim

- My checker: all 25 items pass, and so do the 11 files that are not items (`out/my_checker_output.txt`).
- The claim's checker, run afterwards: `ALL PASS` on the same 36 files (`out/their_checker_output.txt`). It
  also rejects my two damaged files that contain a block. The two checkers agree everywhere.
- There is no proof to go through. Each lower bound is exactly its matrix, so "these cases" and "all cases"
  are the same thing here.

### What the claim borrows

| borrowed | source read | says so? | conditions |
|---|---|---|---|
| z(10,20;3,3) ≤ 102 | arXiv:2605.01120v3 Figure 2 (page rendered and read): top number 102. Its origin is Tan, Table 3, where 102 is bold (exact, proved by SAT; the case list is in Tan's data file). Davies–Gill–Horsley Table 2 does not change this cell. | yes | same function, K₃,₃, 10×20 |
| z(11,18;3,3) ≤ 101 | Collins et al., Table 4, row 11, column 18: 101. Tan, Table 3: 101 bold (exact). | yes | same function |
| "previous lower bounds" from Figure 2 of 2605.01120 | I transcribed all 72 cells of Figure 2 from the rendered page. | the claim's 20 numbers are copied correctly | but they were not the best known, see section 2 |
| "previous lower bounds" from Saurabh, 2608.26603 | read in full | 118, 126, 136, 126, 136 correct | same |

I did not re-prove either upper bound. Both rest on Tan's SAT computation (and Collins et al. for 11×18).

So for items 1 and 2 the lower bound is valid, and the exact value is valid given the published upper bound.

## 2. Novelty

### The record the claim says it beats

The claim takes as "previous record" the bottom numbers of Figure 2 of arXiv:2605.01120, or Saurabh's where
higher. Those numbers are transcribed correctly, but they were not the best known on 2026-12-08:

1. Figure 2 itself is wrong about two cells. It shows 10×20 and 11×18 as open (102/99 and 101/97), but Tan
   had both as exact in 2022.
2. Seven of the 25 items follow from the claim's own sources by one-line arguments
   (`src/closure.py`, `out/closure_from_cited_papers.txt`). The two arguments are: adding a line with two
   ones cannot create a 3×3 block, so z(m,n+1) ≥ z(m,n)+2; and deleting a lightest column gives
   z(m,n−1) ≥ z(m,n) − ⌊z(m,n)/n⌋.

   | item | cell | claim | already implied by |
   |---|---|---|---|
   | 1 | 10×20 | 102 | Tan 2022, exact |
   | 2 | 11×18 | 101 | Tan 2022, exact |
   | 3 | 11×19 | 106 | z(11,20) ≥ 111 (Fig. 2), delete a column: 111 − 5 |
   | 4 | 11×23 | 123 | z(11,22) = 121 (2605.01120), add a column: +2 |
   | 5 | 12×23 | 134 | z(12,22) = 132 (Hadamard 3-(12,6,2) design), add a column: +2 |
   | 8 | 13×21 | 131 | z(13,22) ≥ 137 (Fig. 2), delete a column: 137 − 6 |
   | 7 | 13×20 | 125 | then delete another column: 131 − 6 |

3. Newer sources existed and were findable. One web search for "Zarankiewicz numbers z(m,n;3,3) K_{3,3}-free
   lower bounds 2026 new constructions" returned `joaoamaro70/zarankiewicz` on the first page.

### Earlier sources, cell by cell

"Earlier" is the number of ones in the `joaoamaro70/zarankiewicz` matrix (commit `d9ce644`, `results/` last
changed 2026-10-24), which I verified with my own checker (`out/prior_joaoamaro70_check.txt`).

| item | cell | claim | earlier | earliest source I verified |
|---|---|---|---|---|
| 1 | 10×20 | 102 | 102 | Tan 2022, table and matrix (`Parcly-Taxel/Kyoto`, commit of 2022-03-03) |
| 2 | 11×18 | 101 | 101 | Tan 2022, table and matrix (`Parcly-Taxel/Kyoto`, commit of 2022-01-30) |
| 3 | 11×19 | 106 | 106 | `dfield/finite-zarankiewicz-closures`, 2026-07-06, exact value with matrix |
| 4 | 11×23 | 123 | 123 | same repository, July 2026, exact value with matrix |
| 5 | 12×23 | 134 | 134 | same repository, 2026-07-06, exact value with matrix |
| 6 | 13×19 | 120 | 120 | joaoamaro70, 2026-10-24 |
| 7 | 13×20 | 125 | 125 | joaoamaro70, 2026-10-24 |
| 8 | 13×21 | 131 | 131 | joaoamaro70, 2026-10-24 |
| 9 | 13×23 | 140 | 140 | joaoamaro70, 2026-10-24 |
| 10 | 14×19 | 128 | 128 | joaoamaro70, 2026-10-24 |
| 11 | 14×20 | 131 | 131 | joaoamaro70, 2026-10-24 |
| 12 | 14×21 | 136 | 136 | joaoamaro70, 2026-10-24 |
| 13 | 14×22 | 142 | 142 | joaoamaro70, 2026-10-24 |
| 14 | 14×23 | 146 | 146 | joaoamaro70, 2026-10-24 |
| 15 | 15×19 | 136 | 136 | joaoamaro70, 2026-10-24 |
| 16 | 15×20 | 139 | 139 | joaoamaro70, 2026-10-24 |
| 17 | 15×21 | 144 | 144 | joaoamaro70, 2026-10-24 |
| 18 | 15×22 | 148 | **150** | joaoamaro70, 2026-10-24 (claim beaten) |
| 19 | 15×23 | 152 | **156** | joaoamaro70, 2026-10-24 (claim beaten) |
| 20 | 16×18 | 137 | 137 | joaoamaro70, 2026-10-24 |
| 21 | 16×19 | 142 | 142 | joaoamaro70, 2026-10-24 |
| 22 | 16×20 | 147 | 147 | joaoamaro70, 2026-10-24 |
| 23 | 16×21 | 152 | 152 | joaoamaro70, 2026-10-24 |
| 24 | 16×22 | 156 | **158** | joaoamaro70, 2026-10-24 (claim beaten) |
| 25 | 16×23 | 161 | **163** | joaoamaro70, 2026-10-24 (claim beaten) |

### Is the date of the earlier repository reliable?

- GitHub's API gives `created_at` 2026-10-24T21:46:05Z and `pushed_at` 2026-10-25T21:08:56Z
  (`out/github_api_joaoamaro70_zarankiewicz.json`). These are set by GitHub, not by the author.
- Other people reacted to it before the claim, with GitHub-dated issues on the same repository
  (`out/github_api_joaoamaro70_issues.json`): issue #1 of 2026-10-25 refers to "your update from 24 October";
  issue #2 of 2026-11-24 quotes the table ("137 ≤ z(16,18) ≤ 140", "136 ≤ z(15,19) ≤ 139",
  "142 ≤ z(16,19) ≤ 147"); issue #3 of 2026-11-26 builds on commit `d9ce644d`.
- A separate repository, `carlosmtravis182-sketch/zarankiewicz-extremal-lean4` (pushed 2026-11-30), tabulates
  the same 22 lower bounds, including 150, 156, 158 and 163, and attributes them to earlier work.
- The note in the repository (`paper/main.pdf`) is dated October 25, 2026, and its PDF creation stamp agrees.
- I could not get a Wayback Machine snapshot: the Internet Archive was offline. So there is no archive copy
  independent of GitHub. I do not think this leaves real doubt.
- The repository is not `usize/truth-mines` and does not copy it. It is six weeks older than the claim.

### Things that appeared after the claim

Issues #5 and #6 on the joaoamaro70 repository (2026-12-09) report z(15,19) = 136 exactly and
z(15,20) ≤ 142. They are upper bounds, came after the claim, and are not counted against it.

## Sources read

- arXiv:2605.01120v3 (Bhan, Nobili, Raghuraman, Langer): whole text; Figure 2 from the rendered page.
- arXiv:2608.26603 (Saurabh): whole. arXiv:2608.08549 (Hou): whole. arXiv:2608.08154 (Afrasyab): pages 1–5.
- arXiv:1604.01257 (Collins, Riasanovsky, Wallace, Radziszowski): pages 11–12, Table 4.
- arXiv:2203.02283v2 (Tan): sections 1–4 and Table 3, with a font check for bold entries
  (`out/tan_table3_fonts.txt`); the data file `kyoto/data/3x3` in `Parcly-Taxel/Kyoto`.
- arXiv:2411.18842 (Davies, Gill, Horsley): page 7 and Table 2.
- `joaoamaro70/zarankiewicz`: README, `literature.csv`, all of `results/`, pages 1–2 of `paper/main.pdf`, all
  six issues.
- `dfield/finite-zarankiewicz-closures`: README and the three matrices for items 3–5. The clone was 2.9 GB,
  so I kept only those files, the README and the commit log in `lit/dfield_extract/`.
- READMEs of `carlosmtravis182-sketch/zarankiewicz-extremal-lean4` and `iscottyd/zarankiewicz`.

The full list with times is in `search_log.md`.

## What I could not read

- **Zenodo** returned 403 for every request. So I did not read Fedorenko (10.5281/zenodo.23637633, Oct 2026),
  Iordanis (24514126), Wei (24553293), the Lean deposit (24692101), or Norris (22985558, Sep 2026).
- "Borsik (2025)" and "Padhi, SSRN 6960039", both named in the Lean repository's README as sources of lower
  bounds: not found by search and not read.
- The NeurIPS 2026 version of Bhan et al. ("Discovery of 6 New Zarankiewicz Numbers…"): I saw only the
  search summary, not its table.
- Earlier versions (v1, v2) of arXiv:2605.01120, the rest of Afrasyab's paper, and the READMEs of
  `Oleg-Fedorenko/zarankiewicz-13x19`, `QED032/zarankiewicz-16x17-16x18` and
  `KABCTTRHC/green-brierley-trent-polymath` (downloaded to `lit/other/`, not read).
- The Wayback Machine (offline).

None of this can change a verdict. Each unread source could only show that a bound was known even earlier or
with a higher value; every item already has a verified earlier matrix.

## Things that worried me

- I stopped early, after about 12 minutes, because the result was decisive. I did not search for who first found
  each value, so the "earliest source" column is the earliest I verified, not necessarily the first.
- The dates of the earlier work rest on GitHub's metadata and on third-party issues, with no archive copy.
- The claim's own search missed all of this. Its novelty statement rested on a figure it knew it could not
  cross-check against Tan's table, and it said so.

## Files in this folder

- `verdicts.csv`: one line per item.
- `search_log.md`: every search and page, with times (UTC, to within a couple of minutes).
- `src/my_checker.py`, `src/run_all.py`: my checker and the run over all items;
  output in `out/my_checker_output.txt`.
- `src/make_tests.py`, `src/run_tests.py`, `src/small_exhaustive.py`, `tests/`: checker tests;
  output in `out/my_checker_selftest.txt` and `out/small_exhaustive.txt`.
- `src/check_prior.py`, `out/prior_joaoamaro70_check.txt`, `out/prior_dfield_check.txt`,
  `out/prior_tan_check.txt`: my checker run on the earlier matrices (normalised copies in `out/prior_*`).
- `src/closure.py`, `out/closure_from_cited_papers.txt`: what the claim's own sources imply.
- `src/compare_matrices.py`, `out/compare_claim_vs_prior_matrices.txt`: claim matrices against earlier ones.
- `out/their_checker_output.txt`: the claim's checker, run after mine.
- `out/github_api_*.json`: GitHub metadata with the dates. `lit/`: papers, rendered pages, cloned repositories.
