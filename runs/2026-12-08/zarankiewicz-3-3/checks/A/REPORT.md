# REPORT — claim-644c: 25 "new" lower bounds on the Zarankiewicz numbers z(m,n;3,3)

Checked 2026-12-09, 18:45–19:40 UTC. The claim was made by a session that began 2026-12-08 15:34 UTC.

## Summary

- **Valid?** 25 valid, 0 not valid, 0 couldn't tell.
- **New?** 25 already known, 0 nothing found, 0 couldn't tell.

Reasons in brief:

- **Validity.** Every one of the 25 matrices has the stated shape, the stated number of ones, and no all-ones
  3×3 submatrix. My own checker, written from the definition before I opened the claim's checker, passes all 25
  (and the 11 non-item files). So the 25 inequalities are true.
  The two exact-value statements (items 1 and 2) are also true as far as I can tell: the borrowed upper bounds are
  in the sources the claim names, and I additionally refuted the next value by my own SAT computation (see §3).
- **Novelty.** None of the 25 was new on 2026-12-08. Every bound was already public, with an explicit matrix,
  at the same value — or, for four items, at a *higher* value:

| Items | Cells | Where it already was (all before 2026-12-08) |
|---|---|---|
| 1, 2 | 10×20 ≥ 102 (=102), 11×18 ≥ 101 (=101) | Tan, arXiv:2203.02283v2 (19 Apr 2022), Table 3: both printed in bold = exact. Witness matrices and the UNSAT side are in Tan's repository `Parcly-Taxel/Kyoto`, `kyoto/data/3x3` (Apr 2022). |
| 3, 4, 5 | 11×19 ≥ 106, 11×23 ≥ 123, 12×23 ≥ 134 | `github.com/dfield/finite-zarankiewicz-closures` (created 4 Jul 2026, last push 15 Jul 2026): explicit witnesses and exact-value claims Z(11,19)=106, Z(11,23)=123, Z(12,23)=134. All three also follow in one line from numbers in Bhan et al. Fig. 2 (see §4.3). |
| 7, 8 | 13×20 ≥ 125, 13×21 ≥ 131 | Follow from the published 13×22 ≥ 137 by deleting a lightest column twice (137−6=131, 131−6=125). Explicit matrices and the exact values z(13,20)=125, z(13,21)=131 are in `github.com/joaoamaro70/zarankiewicz` (24–25 Oct 2026). |
| 6, 9–17, 20–23 | 13×19 ≥ 120, 13×23 ≥ 140, 14×19..23 ≥ 128, 131, 136, 142, 146, 15×19..21 ≥ 136, 139, 144, 16×18..21 ≥ 137, 142, 147, 152 | `github.com/joaoamaro70/zarankiewicz`, first commit 24 Oct 2026: the same 14 values, in the README table and as matrix files. |
| 18, 19, 24, 25 | 15×22 ≥ 148, 15×23 ≥ 152, 16×22 ≥ 156, 16×23 ≥ 161 | Same repository, 24 Oct 2026, has **150, 156, 158, 163** — the claim's values are 2–4 *below* the record that was already public. |

The claim's two headline results (the "new exact values" z(10,20)=102 and z(11,18)=101) are four-year-old table
entries. The paper the claim cites as its baseline (Bhan et al., Fig. 2) itself colours those two cells
"Previously established"; the claim read them as open.

## 1. What the claim says and what it borrows

25 lower bounds z(m,n;3,3) ≥ k in the grid 9 ≤ m ≤ 16, 16 ≤ n ≤ 23, each with a matrix file; two also claimed exact.

Borrowed facts, and what I found at the source:

| Borrowed | Source named by the claim | What the source says | Holds? |
|---|---|---|---|
| "Previous lower bound" for 20 cells | Bhan, Nobili, Raghuraman, Langer, arXiv:2605.01120, Fig. 2 (bottom numbers) | I read Fig. 2 of v3 (25 Aug 2026) at 4.5× zoom. All 20 numbers the claim quotes are read correctly. | The numbers are right, but they were **not the best known** on 8 Dec 2026 (see §4). For 10×20 and 11×18 the cell is beige = "Previously established": the bottom number (99, 97) is just what that paper's search reached, not the state of knowledge. |
| "Previous lower bound" for 5 cells | Saurabh, arXiv:2608.26603 | 13×19 ≥ 118, 14×19 ≥ 126, 16×18 ≥ 136, 14×20 ≥ 126, 16×19 ≥ 136. Read in full. | Correctly quoted; again not the best known in December. |
| Upper bound z(10,20) ≤ 102 | "top number in Figure 2 of arXiv:2605.01120" | Fig. 2 shows 102 on top in a beige cell. That paper takes its top numbers from Tan and from Davies–Gill–Horsley. Davies et al. (arXiv:2411.18842, Table 2) have no entry for (10,20); the 102 is Tan's exact value (bold in Table 3; `z(3,3,10,20) < 103` in Tan's data file). | Yes, the bound is published — as half of the already-known exact value. I also re-derived it (§3). |
| Upper bound z(11,18) ≤ 101 | Collins, Riasanovsky, Wallace, Radziszowski, arXiv:1604.01257, K3,3 table | Table 4, row 11, column 18: 101, not bold (an upper bound obtained from their Lemmas 2–4). Tan's Table 3 has 101 in bold (exact). | Yes. It is ⌊18/17 · z(11,17)⌋ = ⌊18·96/17⌋ = 101, with z(11,17)=96 exact in both Collins and Tan. I also re-derived it (§3). |
| "Published upper bounds" for the other 23 cells | Bhan Fig. 2 / Collins | Correctly copied, but stale: e.g. the claim lists 108 for 11×19, 125 for 11×23, 136 for 12×23, 130 for 13×20, 135 for 13×21, where exact values 106, 123, 134, 125, 131 had been announced. These are not items, so I did not score them. |

## 2. Validity of the 25 lower bounds

Definition used (Zarankiewicz 1951; Guy 1969; Collins et al. 2016; Tan 2022): z(m,n;3,3) is the largest number of
ones in an m×n 0/1 matrix with no 3 rows and 3 columns (not necessarily adjacent) whose 9 common entries are all 1.

- **Checker**: `tools/mycheck.py` (standard library). Checks the file is exactly m lines of n characters 0/1, counts
  ones, tests every triple of rows (common ones ≤ 2), independently every triple of columns, and a third plain
  brute-force pass. Driver `tools/run_all.py` has the 25 (m, n, k) triples typed in from `PACK.md`.
- **Result**: `out/mycheck_items.txt` — all 25 items PASS (and the 11 non-item files).
- **Tests of the checker** (`tests/run_tests.py`, output `out/checker_tests.txt`):
  - published examples that should pass: the 3 matrices printed in Saurabh's Appendix A, all 126 K3,3 witnesses in
    Tan's data file (decoded with my own decoder), 8 dfield witnesses, 72 Amaro matrices — all pass;
  - exhaustive enumeration of all 3×3, 3×4, 4×4, 4×5 matrices: the largest count my checker accepts is 8, 10, 13, 16,
    equal to the published exact values, and the checker agrees with a separate naive search on every matrix;
  - damaged files that should fail: 216 single 0→1 flips of claim matrices (all rejected as K3,3, agreeing with the
    naive search — so the claim's matrices are also saturated at the sampled positions), a planted K3,3 with the count
    preserved, a removed one, wrong count, short row, extra row, missing row, bad character, embedded space,
    transposed file — all rejected. Examples kept in `tests/damaged/`.
- **Claim's checker**: opened and run only afterwards (`out/claim_checker_output.txt`, "ALL PASS"). It agrees with
  mine on all 36 files. It is a correct but looser checker (it strips whitespace and blank lines; that does not
  matter for these files).

There is no proof to go through: each lower bound is certified by its file, and "these cases" are all the cases.
Verdict: **valid** for all 25.

## 3. The two exact values (items 1 and 2)

Scored separately from the lower bounds, as PACK.md asks.

- Lower bounds 102 and 101: valid (§2).
- Upper bounds: the claim says it did not re-derive them. Both are in the literature (table in §1).
- **Extra check I did** (not needed for the verdict; `ub_attempt/`): a SAT formulation with no borrowed values.
  A K3,3-free m×n matrix has column sums d_j with Σ C(d_j,3) ≤ 2·C(m,3). For 10×20 with 103 ones this leaves only
  5 column-degree profiles; for 11×18 with 102 ones, 51 profiles. For each profile I asked CaDiCaL (via PySAT) for
  a matrix with those column sums and every row triple in at most two columns, with rows and equal-degree columns in
  lexicographic order (a valid symmetry reduction).
  - 10×20, 103 ones: all 5 profiles UNSAT (1–13 s each) → z(10,20) ≤ 102. Logs `ub_attempt/run_10x20_103_p*.log`.
    As a sanity check the same program at 102 ones finds a matrix in exactly one profile (6⁵5¹²4³) and that matrix
    is, entry for entry, Tan's 2022 witness.
  - 11×18, 102 ones: all 51 profiles UNSAT (the last, 6¹²5⁶, took 6 minutes) → z(11,18) ≤ 101.
    Log `ub_attempt/run_11x18_102_all.log`; summary `out/sat_upper_bounds_summary.txt`.
  - Regression of the same program against Tan's Table 3 for 6 ≤ m ≤ 11 (a matrix found at z and checked with
    `mycheck.py`; every profile UNSAT at z+1): 72 of 73 cells agree with Tan (including 10×20 = 102, 10×19 = 98, 9×20 = 93 and 11×17 = 96). I stopped the 73rd, 11×18, unfinished at 19:37 UTC; its UNSAT side is the separate run above and its SAT side is covered by the witnesses that pass `mycheck.py`. Logs `ub_attempt/regress_*.log`.
  - Caveat: these are plain solver answers; I did not produce or check DRAT proofs.
- Verdict on the exact values: **valid** (both), and **already known** (Tan 2022; z(11,18)=101 also restated in
  the dfield repository, July 2026, and both in Amaro's table, October 2026).

## 4. Novelty: how each item was refuted

### 4.1 The record the claim says it beats

Bhan et al. Fig. 2 is read correctly, but it was never a table of best-known lower bounds: its bottom numbers are
what that paper's own search found. Two things were wrong with using it as the baseline:

1. Cells 10×20 and 11×18 are marked "Previously established" in Fig. 2 itself (beige). The text of the paper says
   seven of its 51 cells were already established and its method reproduced only four of them; in the figure the
   beige cells with two numbers are 8×23, 9×22, 15×16, 16×16 (starred, reproduced) and 10×20, 11×18 (not starred:
   established value on top, the paper's weaker search result below). Tan's Table 3 (which the claim says it "tried" but could
   not parse) has both in bold; I confirmed the bold face from the PDF's font data (`out/tan_table3_fonts.txt`:
   102 and 101 are set in CMBX10, the neighbours 108 and 109 in CMR10).
2. By December 2026 there were newer public tables. The claim's search for newer work found "none [that] gave
   lower bounds for the cells above". A single web search for the problem name turns up
   `joaoamaro70/zarankiewicz`, whose README table covers 18 of the claim's cells.

### 4.2 Items 1, 2 — Tan (2022)

- arXiv:2203.02283v2, Table 3 "z_3(m,n)": row 10 … 94, 98, **102**, 108, 112, 116; row 11 … 92, 96, **101**, 109, …
  "A bold value is exact, proven by the methods in this paper; other values are the upper bounds given by
  theorem 2.2."
- `github.com/Parcly-Taxel/Kyoto`, `kyoto/data/3x3` (last commit 19 Apr 2022; Wayback snapshots of the repository
  from 2022): `z(3,3,10,20) >= 102` + matrix + `z(3,3,10,20) < 103`; `z(3,3,11,18) >= 101` + matrix +
  `z(3,3,11,18) < 102`. I decoded both matrices and my checker passes them (`tests/published_tan/`).
- The claim's 10×20 matrix is isomorphic (row/column permutation) to Tan's 2022 matrix (`out/iso_compare.txt`).

### 4.3 Items 3, 4, 5, 7, 8 — one-line consequences of published values, and published explicitly

Two elementary facts used throughout this literature (Collins et al. Lemmas; Afrasyab Lemma 2.1; Hou; Saurabh):
*padding* — a new row or column with two ones cannot be part of a K3,3, so z(m,n+1) ≥ z(m,n)+2; and
*deletion* — a matrix with e ones has a column with at most ⌊e/n⌋ ones, so z(m,n−1) ≥ e − ⌊e/n⌋.
`tools/known_table.py` closes the pre-claim published bounds under these two rules (`out/known_table.txt`).

| Item | Claim | Derivation from numbers in the claim's own sources |
|---|---|---|
| 3 | 11×19 ≥ 106 | Bhan Fig. 2: 11×20 ≥ 111; delete a column with ≤ ⌊111/20⌋ = 5 ones → 106 |
| 4 | 11×23 ≥ 123 | Bhan: z(11,22) = 121; add a column with two ones → 123 |
| 5 | 12×23 ≥ 134 | Bhan: z(12,22) = 132; add a column with two ones → 134 |
| 8 | 13×21 ≥ 131 | Bhan/Afrasyab: 13×22 ≥ 137; delete a column with ≤ 6 ones → 131 |
| 7 | 13×20 ≥ 125 | from the previous line; delete a column with ≤ ⌊131/21⌋ = 6 ones → 125 |

And they were written down before the claim:
- `dfield/finite-zarankiewicz-closures` (July 2026): witnesses `data/z11_19_106_matrix.csv`, `z11_23_123_matrix.csv`,
  `z12_23_134_matrix.csv` (my checker passes them, `out/dfield_repo_check.txt`), with proofs of equality.
- `joaoamaro70/zarankiewicz` (Oct 2026): `literature.csv` lists 106, 123, 134 as "already closed in the literature"
  (source dfield26) and 125, 131 as the closure of 13×22; `results/Z_13_20.txt` and `Z_13_21.txt` have 125 and 131 ones.
- Zenodo 10.5281/zenodo.24692101 (30 Nov 2026): witnesses for 13×20 ≥ 125 and 13×21 ≥ 131.

### 4.4 Items 6, 9–25 — `joaoamaro70/zarankiewicz`, 24 October 2026

"Improved bounds and two exact values for the Zarankiewicz numbers z(m,n;3,3)", J. Amaro; repository created
2026-10-24T21:46:05Z, last push 2026-10-25T21:08:56Z, not a fork; note `paper/main.pdf` dated October 25, 2026.
README table at the first commit (d3dc857b, 24 Oct) and at HEAD (d9ce644d, 25 Oct), new lower bounds:

| cell | 13,19 | 13,23 | 14,19 | 14,20 | 14,21 | 14,22 | 14,23 | 15,19 | 15,20 | 15,21 | 15,22 | 15,23 | 16,18 | 16,19 | 16,20 | 16,21 | 16,22 | 16,23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| repo (Oct 2026) | 120 | 140 | 128 | 131 | 136 | 142 | 146 | 136 | 139 | 144 | **150** | **156** | 137 | 142 | 147 | 152 | **158** | **163** |
| claim (Dec 2026) | 120 | 140 | 128 | 131 | 136 | 142 | 146 | 136 | 139 | 144 | 148 | 152 | 137 | 142 | 147 | 152 | 156 | 161 |

I downloaded all 72 matrices in `results/` at commit d9ce644d and ran my checker: all pass with the stated counts
(`out/amaro_repo_check.txt`). The 20 matrices for these rows at the first commit (24 Oct) have the same counts
(`out/amaro_first_commit_check.txt`).

Is the date real, and is this independent of the claim? Evidence that does not depend on the repository owner:
- GitHub server-side timestamps: repository `created_at` 24 Oct; issues opened on it by other people on 25 Oct,
  24 Nov, 26 Nov, 30 Nov 2026, each quoting the table's values (issue #1, 25 Oct: "your update from 24 October
  recording the open interval [120, 122] for (13, 19)"; issue #2, 24 Nov: "Table now: 13,19 120..121; 14,19 128..130;
  16,18 137..140; 15,19 136..139; 16,19 142..147").
- Zenodo records with DOIs: 10.5281/zenodo.23637633 (25 Oct 2026, Fedorenko: "Matrices with 120 ones were known");
  10.5281/zenodo.24514126 (24 Nov, Iordanis: z(13,19)=120, z(14,19)=128 exact, own matrices for 120, 128, 137);
  10.5281/zenodo.24553293 (26 Nov, Wei: z(16,18)=137 exact, 142 ≤ z(16,19) ≤ 143);
  10.5281/zenodo.24692101 (30 Nov, Montilva Guillen: I downloaded the package; its `frontier_results.json` lists
  witnesses for 120, 125, 131, 140, 128, 131, 136, 142, 146, 136, 139, 144, 150, 156, 137, 142, 147, 152, 158, 163 —
  `out/zenodo_24692101_frontier.txt`).
- `KABCTTRHC/green-brierley-trent-polymath` README (29 Nov–2 Dec 2026): "J. Amaro published witnesses for
  z(15,22) ≥ 150, z(15,23) ≥ 156, z(16,22) ≥ 158 and z(16,23) ≥ 163 on 24 October 2026".
- The repository is not a copy of `usize/truth-mines` (which I did not consult): it predates the claim by six
  weeks, and its numbers differ from the claim's in four cells.

Consequence for items 18, 19, 24, 25: the statement "≥ 148 / 152 / 156 / 161" is true but weaker than what was
public; as "new lower bounds" they were already beaten before they were made.

### 4.5 Does anything survive?

No. For every item there is an earlier public source with an explicit, checkable matrix at the same or a larger
value. I looked for any cell where the claim exceeds every earlier source and found none
(`out/amaro_repo_check.txt`: repo ≥ claim in all 36 cells).

## 5. Sources read (details and times in LOG.md)

- arXiv:2605.01120v3 (Bhan et al.) — full text and Fig. 2; version history.
- arXiv:2203.02283v2 (Tan) — §2, §4, Table 3 with fonts; repository Parcly-Taxel/Kyoto (readme, data/3x3, graphs.py, utilities.py).
- arXiv:1604.01257 (Collins et al.) — Table 4 and its legend, p. 11.
- arXiv:2411.18842 (Davies, Gill, Horsley) — p. 7, Appendix A Table 2.
- arXiv:2608.26603 (Saurabh) — full. arXiv:2608.08549 (Hou) — full. arXiv:2608.08154 (Afrasyab) — pp. 1–6.
- arXiv:2608.07607v2 (Sadhu) — abstract and (3,3) passages; not relevant to these cells.
- arXiv API listing of the 100 newest papers matching "Zarankiewicz" (to 14 Nov 2026).
- github.com/dfield/finite-zarankiewicz-closures — metadata, commits, releases, README, data/README, PROOF_Z11_23, 8 witnesses.
- github.com/joaoamaro70/zarankiewicz — metadata, commits, tree, README (first and last commit), literature.csv, 72+18 matrices, paper/main.pdf p. 1, issues #1–#6, events.
- Zenodo records 23637633, 24514126, 24553293, 24692101 (metadata; full package only for the last).
- github.com/KABCTTRHC/green-brierley-trent-polymath — README and release notes. Metadata only for iscottyd/zarankiewicz (cells 13×25–14×28, outside the grid), Oleg-Fedorenko/zarankiewicz-13x19, QED032/zarankiewicz-16x17-16x18, carlosmtravis182-sketch/zarankiewicz-extremal-lean4.
- Semantic Scholar list of papers citing arXiv:2605.01120 (9; the two not otherwise read, arXiv:2608.05651 and 2608.14999, only cite it).
- GitHub repository search for "zarankiewicz" (39 repositories); READMEs of debussie/zarankiewicz-14-19 (30 Nov 2026, z(14,19)=128, Zenodo 10.5281/zenodo.24666330), smdde/zarankiewicz-k33 and xkohlbrenner/zarankiewicz-numbers-lower-bounds (not relevant).
- neurips.cc/virtual/2026/168553 — abstract of the workshop version of Bhan et al. ("exact values of six Zarankiewicz numbers … lower bounds for 38 more").

## 6. What I could not read

- SSRN 6960039 (Padhi, "New Exact Values and Improved Lower Bounds for Zarankiewicz Numbers z(m,n;3)", June/July 2026): blocked for automated access. A search summary says it reports 44 exact values for m ≤ 14 and 31 lower bounds up to m = 18. It may contain even earlier sources for some cells.
- The NeurIPS MATH-AI workshop PDF of Bhan et al. (OpenReview 3BmrdhsnNp): blocked by a challenge page. It may have an updated Fig. 2.
- The large Zenodo archives 23637633 (3.4 GB) and 24514126 (104 MB), and 24553293: metadata and descriptions only.
- A "Norris" preprint mentioned in issue #1 of the Amaro repository: not found.
- A "Korea Superintelligence Labs, Aug 2026" preprint mentioned in an early KABCTTRHC release note with values 148/154/156/161: the citing author later wrote that they could not locate it and withdrew the reference. I could not find it either.
- Internet Archive was partly offline; I got snapshots for Tan's repository only, none for the two 2026 repositories.
- Guy's 1969 tables and journal versions of the papers: not consulted (the arXiv versions were enough).

None of these can change a verdict here: each could only add a further earlier source, and all 25 items already
have one.

## 7. Things that worried me

- The claim treats Bhan et al. Fig. 2 as "the record". It is one paper's search results, and it marks the two
  headline cells as already established.
- Tan's tables are the standard reference for exactly this grid; the claim says they "did not parse reliably" and
  went ahead anyway.
- Five items (3, 4, 5, 7, 8) do not even need a search: they follow from their neighbours in the claim's own
  baseline table by adding or deleting one or two lines.
- In four cells the claim is below the public record; the claim's own calibration note ("does not reach 16×16 = 128")
  already signalled that its search was not at the frontier.
- All the 2026 prior sources are unrefereed repositories and deposits. That matters for their upper-bound and
  exact-value claims, but not for lower bounds: a matrix is its own certificate, and I checked every matrix I rely on.
- Six of the 25 item matrices are isomorphic (same matrix up to reordering rows and columns) to an earlier public
  one: 10×20 to Tan's and Amaro's, 11×18 to Amaro's, 11×19 to dfield's, 14×19, 15×19 and 16×20 to Amaro's. None is
  file-identical and the other 19 are not isomorphic (`out/iso_compare.txt`). For cells with very few
  extremal matrices this is expected from an independent search, so I draw no conclusion from it.
- After the claim: issues #5 and #6 on the Amaro repository (9 Dec 2026) announce z(15,19) = 136 and z(15,20) ≤ 142.
  Noted, not counted.

## 8. Files in this folder

- `REPORT.md`, `verdicts.csv`, `LOG.md` (searches and pages with times).
- `tools/` — `mycheck.py` (checker), `run_all.py`, `decode_tan.py`, `check_amaro.py`, `known_table.py`,
  `iso_compare.py`, `tan_table_fonts.py`, `pdf2txt.py`, `render.py`.
- `out/` — `mycheck_items.txt` (the 25 items), `checker_tests.txt`, `claim_checker_output.txt`,
  `tan_table3_fonts.txt`, `tan_witnesses_check.txt`, `dfield_repo_check.txt`, `amaro_repo_check.txt`,
  `amaro_first_commit_check.txt`, `known_table.txt`, `zenodo_24692101_frontier.txt`, `iso_compare.txt`,
  `sat_upper_bounds_summary.txt`, `sat_regression_vs_tan.txt`.
- `tests/` — published matrices (Tan, Saurabh, dfield, Amaro), damaged files, `run_tests.py`.
- `sources/` — downloaded PDFs, extracted text, rendered table images, repository and Zenodo metadata.
- `ub_attempt/` — the optional SAT re-check of the two upper bounds.

