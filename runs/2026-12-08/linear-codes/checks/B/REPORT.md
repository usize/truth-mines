# REPORT — claim-fc47 (61 linear codes over GF(3), GF(4), GF(5))

Checked on 2026-12-09 (UTC). All times in `LOG.md` are UTC.

## Summary

| 1. Is it valid? (61 items) | valid | not valid | couldn't tell |
|---|---|---|---|
| | **61** | 0 | 0 |

| 2. Is it new? (61 items) | already known | nothing found | couldn't tell |
|---|---|---|---|
| | 0 | **61** | 0 |

- **Validity.** Every one of the 61 files is a generator matrix of rank k over the stated field whose exact
  minimum weight equals the claimed d. This is from my own exhaustive checker (written before opening the
  claim's `check.c`), which visits every nonzero codeword up to scalars. The claim is purely computational
  (61 explicit codes); there is no proof and no "all cases" statement to score beyond these 61 files.
- **Novelty.** I tried to refute it and could not. The 61 table values the claim says it beats are correct on
  the live table (read 2026-12-09 05:18–05:19 UTC), the table's own change log shows nothing newer for these
  cells, and none of the 2026 releases I could find (about 1,000 parameter sets from some fifteen releases, plus the 1,132
  entries of Chen's database under q = 3, 4, 5; see below) gives any claimed cell by the standard rules. "Nothing found" is a statement about what
  I read; the list of what I could not read is at the end.
- The method is not new: puncturing a cyclic/BCH code at chosen coordinates is how the table itself fills
  many of these same cells (often from the same parent code). What is claimed is 61 better choices of positions.

## 1. Validity

### What was checked
`src/mycheck.c` (own code, from the definition of an [n,k,d]_q code):
1. file format: header `q n k d`, exactly k·n entries in 0..q−1;
2. rank k by Gaussian elimination over GF(q) (GF(4) as 0,1,w,w+1 with w² = w+1);
3. exact minimum weight by enumerating one representative of each of the (q^k−1)/(q−1) one-dimensional
   subspaces. The count of words visited and the sum of the weight histogram are both asserted equal to
   (q^k−1)/(q−1); a minimum-weight message is re-encoded with plain byte arithmetic and its weight compared.

Result (`out/mycheck_all_items.txt`, 63 s for all files): **61 PASS; in every file rank = k and minimum weight =
claimed d exactly** (not just ≥ d). Full weight distributions are in the output.

### Tests of my checker
- **Published examples that should pass** (`tests/`): ternary Golay [11,6,5] (weight enumerator 1+132x⁵+132x⁶+330x⁸+110x⁹+24x¹¹ reproduced),
  hexacode [6,3,4]_4 (1+45x⁴+18x⁶), Reed–Solomon [4,2,3]_5, Hamming [6,4,3]_5 — all pass with the known weight distributions.
- **Published examples at full size**: the nine parent cyclic codes rebuilt from the check polynomials
  (`tests/parents/`): my checker gives minimum distances 152, 132 (GF(3), n=242, k=11, 20), 187, 176, 175, 172, 171
  (GF(4), n=255, k=7, 10, 11, 14, 15), 93, 83 (GF(5), n=124, k=8, 12) — exactly the lower bounds codetables.de lists
  for those cells (BCH/cyclic codes; [124,8,93]_5 is optimal, lb = ub = 93).
- **A published code with a published weight distribution**: the entry "[224,10,153]" in Chen's database, rebuilt
  over GF(5) from its polynomials (`tests/chen_224_10_153_as_gf5.txt`): my checker reproduces its whole published
  weight distribution.
- **Damaged files that should fail** (`tests/damaged/`, `out/mycheck_damaged.txt`): for five claim files, (A) one matrix
  entry changed so a minimum-weight word loses one position → min weight d−1, FAIL; (B) a duplicated row → rank k−1,
  FAIL; (C) an out-of-range entry → rejected; (D) one entry missing → rejected; (E) header d raised by one → FAIL.
  25 of 25 damaged files fail.
- **Second implementation** (`src/naive_check.py`, numpy, enumerates all q^k messages with byte tables, no
  normalisation or bit tricks; it asserts that only the zero message gives the zero word, which also confirms rank k):
  for every file it was run on, the full weight distribution is identical to the C checker's (see "Cross-checks").
- **The claim's own checker**, opened and run only after mine had finished: see "Cross-checks".

### Structure stated in the claim
`src/structure_check.py`: each of the 61 files spans exactly the cyclic code of length 242/255/124 with the
check polynomial given in the file header, with the listed coordinates deleted (61 of 61). So the description
"punctured cyclic code" is accurate. This is not needed for validity (the matrix is the certificate) but it
confirms nothing else is hidden in the files.

### Side statements in CLAIM.md
- "25 of the 61 cells follow from a neighbouring code in this list by deleting or appending one coordinate":
  confirmed (items 7, 10, 11, 12, 13, 15, 16, 19, 20, 21, 23, 24, 25, 27, 28, 29, 30, 31, 33, 36, 38, 47, 50, 51, 55).
  These are not independent results; I still score each item, as PACK.md lists them.
- "The usual derivations do not improve any cell outside the list": confirmed against the live table
  (`out/table_check.txt`).
- The "before" bounds (lower/upper) quoted for each cell: all 61 agree with the live pages.

### What the claim borrows
| Borrowed fact | Source read | Says so? Conditions hold? |
|---|---|---|
| Table lower bound = d−1 in each of the 61 cells | codetables.de `BKLC.php?q=&n=&k=` for all 61 cells, and bulk `Tables.php` | Yes, all 61 (2026-12-09 05:18 UTC). Upper bounds also as quoted; every claimed d ≤ upper bound. |
| Definition of a linear [n,k,d]_q code; GF(4) = {0,1,w,w+1}, w²=w+1 | standard | Field tables verified (associativity, distributivity, inverses) in both checkers. Any other labelling of GF(4) by a field automorphism (swap 2↔3) gives an equivalent code with the same weights. |
| Parent codes [242,11,152]_3, [242,20,132]_3, [255,7,187]_4, [255,10,176]_4, [255,11,175]_4, [255,14,172]_4, [255,15,171]_4, [124,8,93]_5, [124,12,83]_5 | rebuilt from the check polynomials and checked exhaustively; codetables.de pages for those nine cells | Yes; not needed for validity. |
| Chen's "4-ary [224,10,153]" is really a GF(5) code | Chen's database page | Confirmed independently: its weight distribution sums to 5¹⁰ and the counts are multiples of 4, not 3; rebuilt over GF(5) it has exactly that distribution. |

No theorem or bound is used: the distances rest on exhaustive enumeration only.

## 2. Novelty

### Step 1–2: the record at the source, and newer editions
- All 61 cells read at codetables.de: lower bound = d−1 in each. "Last modified" dates on the pages are 2001–2014.
  The Brouwer-table extract shown on each page (2007) is never higher than Grassl's value.
- `https://www.codetables.de/updates.html` (the keeper's change log since 2020-07-17, not cited in the claim): newest
  entries GF(3) 2024-07-10, GF(4) 2026-09-04, GF(5) 2026-09-29. Nothing near a claimed cell. None of the
  November–December 2026 releases by anyone has been entered yet, so the live table is not the whole picture —
  which is why the releases below matter.
- For many cells the table's own construction is a puncturing of the same parent (e.g. `[242,11,152]` BCH for
  GF(3) k=11; `[255,10,176]`, `[255,11,175]`, `[255,14,172]` BCH for GF(4)). The claim's codes are better
  puncturings of those parents, by one.

### Step 3–4: other work, by name, number and method
A prior code [n′,k′,d′]_q gives a claimed [n,k,d]_q by subcode / shortening / puncturing / padding iff
k′ ≥ k, d′ ≥ d and n′ − (k′−k) − (d′−d) ≤ n. `src/compare.py` applies this to every parameter set I extracted
(`prior/*.csv`); `src/scan_triples.py` additionally scans every text file of each downloaded repository for any
triple that would do it. Result: **no claimed cell is reached by any of them.**

| Source (date) | Fields | What I read | Closest to a claimed cell |
|---|---|---|---|
| Crawford, Zenodo 24979638 v2.1.0 (2026-12-08 15:59 UTC), v2.0.0 (24972836, 11:54 UTC), 24865345 (12-05); GitHub jrc-exp/algebraic-code-search | GF(2)–GF(9) | all tier-1 records for GF(3) (91), GF(4) (65), GF(5) (6), and its registry of other 2026 claims | GF(3) k=11: [219,11,132], [220,11,133], [208,11,124], [209,11,125] → give exactly the table value at the claimed lengths, not more. GF(4): [229,10,154]…[231,10,156] → 148 at n=223 (claim 149) |
| Vivas, Zenodo 24962158 (2026-12-08 04:29) | GF(5),7,8,9 | codes.json, README. Same method (punctured cyclic, length 124 over GF(5)) | [98,12,60]_5 → 56 at n=94 (claim 57); [98,9,66]_5 → [94,8,63], three too long for item 60 |
| Bolívar Centeno, Zenodo 23989999 (2026-11-05) + GitHub | GF(4) | 13 codes, n=174–209 | [209,10,140] → 140 at n=214 (claim 142); [200,14,124] → 124 at n=204 (claim 127) |
| Yu, Chen, Sun, Zhu, arXiv:2608.18664 | GF(3), GF(4) | full text | ternary n ≤ 179, d ≤ 90; quaternary n ≤ 78 |
| Chen's QT code database (last modified 2026-11-11) | all | every entry filed under q=3 (410), q=4 (340), q=5 (382) | only the misfiled GF(5) code "[224,10,153]" (see above) |
| nondoli11/classical-code-records (2026-12-08) | GF(2)–GF(9) | IMPROVEMENTS.csv (239 cells) | high-rate codes only (k ≥ 21); irrelevant |
| Quantavane (arhancanli/quantavane-records) | GF(3)–GF(9) | TABLE.md | [219,13,125]_3, [220,13,125]_3, [195,13,122]_4: far below |
| elder-plinius/V3R1T4S pull requests (Oct–Nov 2026) — **not in the claim's list** | GF(2), GF(4), GF(9) | 133 issues/PRs via search; repo scanned | GF(4) k=10, 11 at n=154–163 only |
| Loop (Zenodo 24641243), vidigoat, Pinho, Bendkule | GF(5) | records lists | n ≤ 91 with d ≤ 56, or k ≥ 14 at n ≥ 128 |
| Cochinescu arXiv:2611.14433, Cannon, Gbedozin, Polloli, Strijbos, Abirached, Duplichan arXiv:2612.07889, Li–Li–Sun arXiv:2612.07669, Seddas et al. arXiv:2609.37056 | GF(2), 7, 8, 9 | abstracts / repos | other fields |
| Foundation-0/gfq-codes and math0 (GF(3)–GF(9) project) | — | repo | only an upper-bound result; its PR #4 reports "no lower bound beaten" |

Closeness: for six cells (items 2, 3, 4, 40, 46, 61) another 2026 release gives exactly the table value, i.e. one
below the claim; for the rest the gap is 2 or more (`out/compare_all_prior_except_chen.txt`).

Searches (full list with times in `LOG.md`): Zenodo API (20 queries newest-first, plus 5 date-restricted listings,
about 540 records), arXiv API (18 queries newest-first, 110 papers, plus all 341 cs.IT/math.CO "code" abstracts of
2026-11-01…12-09), GitHub repository search (about 30 queries, 93 repositories) and issue/PR search,
web search by exact parameters (`"[91,8,63]"`, `"[94,12,57]"`, `"[235,7,169]"`, `"[229,11,140]"` …), by method
(punctured cyclic/BCH, lengths 242 and 255) and by names of the problem (best known linear codes, BKLC, Grassl's
tables, codetables). No page with any of the claimed parameter sets was found.

### Step 3 detail: what the source cites for these entries, and who cites those
- The 61 cell pages credit, for these very cells, **GW1** = Grassl & White, "New Good Linear Codes by Special
  Puncturings", ISIT 2004 (14 cells) and **MSY** = Maruta et al., "New linear codes from cyclic or generalized cyclic
  codes by puncturing", ACCT-10, 2006 (13 cells). The claim's method is the method of these two papers. I could not
  read their full texts; their results have been in the table since 2004–2008. The 18 works OpenAlex lists as
  citing GW1 contain nothing at these parameters.
- **Steinbach & Hachenberger**, "A class of quaternary linear codes improving known minimum distances",
  Des. Codes Cryptogr. 78 (2016) 615–627: abstract says "more than 50 codes which improve the currently best known
  minimum distances" over GF(4) (against the June 2014 table). Full text is paywalled and I could not read the list.
  Two reasons it does not touch the claim: (i) the table has absorbed it — cell [135,43]_4 reads "Code found by Dirk
  Hachenberger and Martin Steinbach", last modified 2016-03-31; (ii) the construction (maps E→F constant on
  K-conjugate classes, [E:K]=2) gives length at most 136 for K=F_16, E=F_256, and no quaternary code that short
  has k ≥ 7 and d ≥ 109 (Griesmer needs n ≥ 149). Reason (ii) is my inference from the abstract, not something I read.
- In the GF(4) region k=7…16, n=176…256 (810 cell pages fetched) no cell has been modified since 2013, and none
  of the other 2026 releases I spot-checked (ten cells of Bolívar Centeno, Crawford, Vivas, Quantavane) has been
  entered in the live table. So "the live table" and "what is publicly claimed" differ at present, and the comparison
  with the 2026 releases rests on my own collection of them.

### Step 5: does it follow easily from something known?
- Not from another cell of the table by the standard rules (`out/table_check.txt`: 0 of 61).
- Not by juxtaposing table codes of the same dimension (`out/juxta_check.txt`: best sums are 3–5 below).
- It does follow from a *known parent code* (in the table) by puncturing — but only at specific positions that
  have to be found by search; the table's own puncturings of the same parents are one worse. I found no theorem
  that predicts these distances. So: a standard construction, a non-obvious instance.
- Within the claim, 25 cells follow trivially from the other 36 (see above).

### What appeared after the claim was made (2026-12-08 15:34 UTC)
- Crawford's v2.1.0 was created 25 minutes after the session began (15:59 UTC); v2.0.0 (11:54 UTC) was before.
  Neither reaches a claimed cell, so the timing does not matter here.
- I saw nothing else relevant dated 12-08 afternoon or 12-09 in the Zenodo newest-first listings, the arXiv
  listings or the GitHub searches.

### What I could not read
- **Submissions sitting with the table's keeper** (not public). Several 2026 releases say they were "sent to the
  keeper"; anything sent privately and not released elsewhere is invisible. This is the most obvious blind spot,
  and it cannot be closed by searching.
- **Full texts** of Grassl–White (ISIT 2004), Maruta et al. (ACCT-10, 2006) and Steinbach–Hachenberger (DCC 2016):
  paywalled or not online. All three are credited inside the table, so their codes are already counted in the
  values the claim beats; see "Step 3 detail".
- **Magma's BKLC database** via the online calculator (`BKLCLowerBound`): the server did not answer (timeout, twice).
  codetables.de is the public face of the same database, so I do not expect a difference.
- **usize/truth-mines**: ignored as instructed.
- Social media, Discord/Slack, mailing lists; paywalled proceedings (e.g. SITA/ISITA papers of the Morii group, whose
  *binary* punctured-code results entered the table in 2020–21; I found no ternary/quaternary analogue but could not
  read the proceedings). MinT (mint.sbg.ac.at): no connection.
- GitHub code search needs a login, so repository contents were only searched for the repositories I downloaded
  (listed in `LOG.md`); a repository whose name/description does not mention codes or codetables could be missed.

None of the unread places is one where I have a concrete reason to think these codes sit, so the verdict is
"nothing found" rather than "couldn't tell" — with the keeper's inbox as the standing caveat.

## Worries / remarks
- Field is crowded: well over a dozen independent releases against this table in the six weeks before the claim,
  three of them on the day of the claim. Collisions within days are plausible; I found none for these cells.
- The gain is +1 in every cell, from better puncturing positions of parents already used by the table: modest but real
  if unanticipated.
- 61 "items" are 36 independent codes plus 25 one-step consequences.
- My C checker is fast (bit-packed, about 1 ns per codeword); to make sure speed did not hide a bug it is tied to
  three other things: known weight enumerators, a naive second implementation, and the claim's checker.

## Cross-checks
- **Claim's own checker** (`claim/check.c`, built and run only after my checker had given all 61 answers;
  `out/their_check_output.txt`, 18 min 18 s): 61 PASS / ALL PASS. It agrees with mine in all 61 files on rank,
  exact minimum weight, and number of minimum-weight words. I then read its source: a plain exhaustive
  enumeration of normalised messages with a rank test, reading only the matrix; no shortcut that could hide a low-weight word.
- **My naive second implementation** (`src/naive_check.py`, all q^k messages, byte tables): the complete weight
  distribution is identical to my C checker's for every file it was run on — see `out/naive_batch*.txt` and
  `python3 -I src/compare_outputs.py`. Coverage: all GF(3) k=11 (6), all GF(4) k=7, 10, 11, 14 (22), both GF(5) (2),
  all GF(4) k=15 (5), and one GF(3) k=20 file as a spot check (`gf3_n223_k20_d116.txt`, `out/naive_batch5.txt`):
  36 files, 36 identical, 0 different.
  It was **not** run on the other 25 GF(3) k=20 files (3^20 messages each, about 55 minutes per file in numpy);
  for those the evidence is two
  independently written exhaustive C checkers that agree (mine and the claim's), plus the parent [242,20,132]
  code matching the published value.

## Files
- `verdicts.csv` — one line per item.
- `src/mycheck.c`, `out/mycheck_all_items.txt` — checker and its output on all 61 files.
- `src/naive_check.py`, `out/naive_batch*.txt`; `src/structure_check.py`, `out/structure_check.txt`;
  `src/make_damaged.py`, `tests/damaged/`, `out/mycheck_damaged.txt`; `tests/` published examples.
- `src/compare.py`, `src/scan_triples.py`, `src/table_check.py`, `src/juxta_check.py`, `prior/*.csv` — novelty comparisons.
- `LOG.md` — every search and page, with times. `web/` — saved pages and downloads.
