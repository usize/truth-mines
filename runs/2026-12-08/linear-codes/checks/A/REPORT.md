# Check of claim-fc47: 61 linear codes said to beat M. Grassl's table (codetables.de) by one

Checked on 2026-12-09, 05:17–06:00 UTC. The claim was made by a session that began 2026-12-08 15:34 UTC.

## Summary

| Question | valid / already known | not valid / nothing found | couldn't tell |
|---|---|---|---|
| **1. Valid?** | **61 valid** | 0 not valid | 0 |
| **2. New?** | 0 already known | **61 nothing found** | 0 |

- **Validity.** All 61 generator matrices have full rank, and the exact minimum weight of each code equals the
  claimed d. My own checker (written before I opened the claim's `check.c`) enumerated every codeword of every
  code. For every one of the 61 cells the live codetables.de entry shows lower bound = claimed d − 1 and
  upper bound ≥ claimed d.
- **Novelty.** I tried to refute it and could not. No earlier public source that I could read has a code at or
  above the claimed value in any of the 61 cells, and none of the cells follows from the table plus every
  earlier public code I collected (2,488 records) by puncturing, shortening, lengthening, taking subcodes or
  juxtaposition. This is "nothing found", not "new": see "What I could not read" below.
- **What kind of result it is.** The method is not new. Every code is a known cyclic/BCH code from the table,
  with a better-chosen set of coordinates deleted. The table's own entries in 27 of these cells are credited to
  the same idea (Grassl–White 2004, Maruta et al. 2006). The claim says this itself.

## 1. Validity

### What was checked

The problem definition used: a linear [n,k,d] code over GF(q) is the row space of a rank-k matrix with n
columns, and d is the smallest number of nonzero coordinates in a nonzero codeword. For GF(4) the claim's
encoding is 0,1,2,3 = 0,1,w,w+1 with w² = w+1.

| Check | Result | Files |
|---|---|---|
| Own checker `mycheck.c`: rank by elimination, then every nonzero codeword up to scalars, whole weight histogram | 61 of 61 PASS; exact minimum weight = claimed d in every file; (q^k−1)/(q−1) words visited each time (1,743,392,200 for the GF(3), k=20 codes) | `out/mycheck_results.txt`, `out/mycheck_weight_distributions.txt` |
| Published examples that should pass | ternary Golay [11,6,5] and [12,6,6], hexacode [6,3,4], GF(5) [6,2,5] and [6,4,3]: all pass, with the published weight distributions (e.g. 264/440/24 for the extended Golay code) | `tests/` |
| Published examples at full scale | the nine parent cyclic codes rebuilt from the headers: [242,11,152]₃, [242,20,132]₃, [255,7,187]₄, [255,10,176]₄, [255,11,175]₄, [255,14,172]₄, [255,15,171]₄, [124,8,93]₅, [124,12,83]₅ — each gives exactly the table's value; Vivas's published [98,12,60]₅ gives d=60 with 692 minimum words, as published | `out/mycheck_parents.log`, `tests/parents/`, `tests/vivas_gf5_98_12_60.txt` |
| Damaged files that should fail | header d raised by one; duplicated row; a row made sparse; entry out of range; short row; 40 random entry changes — all six FAIL | `tests/damaged_*.txt` |
| Second, separate program (pure Python): rebuild each code from the file's header (check polynomial, deleted positions) and compare row spaces | 61 of 61 identical to the supplied matrix; each check polynomial divides x^N − 1 | `structure_check.py`, `out/structure_check.txt` |
| MacWilliams consistency of each weight distribution (dual counts must be non-negative integers; B₁, B₂ compared with values counted directly from the columns) | 61 of 61 consistent | `macwilliams_check.py`, `out/macwilliams_check.txt` |
| The claim's own `check.c`, run afterwards | 61 PASS, "ALL PASS", 17 min 48 s; agrees with mine on rank, word count, minimum weight **and number of minimum-weight words** for all 61 files; uses a different enumeration order from mine | `out/their_check.log`, `theirs/` |

### "These cases" and "all cases"

There is no proof and no general statement in the claim. Each item is one explicit code, checked exhaustively,
so "these cases" is the whole claim. Nothing is asserted beyond the 61 cells.

### What the claim borrows, and whether the source says so

| Borrowed statement | Source read | Holds? |
|---|---|---|
| Table lower/upper bounds "before" for all 61 cells | live codetables.de, each cell page and the full q=3,4,5 tables, read 2026-12-09 05:18–05:22 UTC (`out/codetables_cells.tsv`, `out/codetables_live_2026-12-09.json`) | Yes, all 61 match the claim exactly. Entries dated 2001–2014, as stated |
| Parent codes cyclic [242,11,152]₃ … [124,12,83]₅ | rebuilt and enumerated myself; table values at the parent cells | Yes. The header calls them "constacyclic"; all are plain cyclic (x^N − 1) |
| "25 of the 61 follow from a neighbouring code in the list; no cell outside the list improves" | recomputed | Yes (18 over GF(3), 7 over GF(4)); no outside cell is raised by the standard derivations |
| Chen's database entry "4-ary [224,10,153]" is really a GF(5) code | entry read; built from its four polynomials over GF(5) | Yes: rank 10, exact minimum weight 153 over GF(5) (`tests/chen_gf5_224_10_153.txt`) |
| Nearest claims by others ([219,11,132]₃, [220,11,133]₃, [209,10,140]₄, [229..231,10,154..156]₄, [203..211,11,133..138]₄, [194,14,120]₄, [200,14,124]₄, [81,8,55]₅, [98,12,60]₅) | Crawford, Bolívar Centeno and Vivas deposits | Yes, all present with those values |
| "No source has GF(3) k=20, or GF(4) k=7 or k=15 above length 45" | my merged list | Holds for the 2026 releases. The older Bayreuth lists do have GF(4) k=7 codes up to [214,7,152], which are below the table and do not matter |

## 2. Novelty

### The record the claim says it beats

- The numbers are right at the source for all 61 cells.
- **The live table is not a complete record.** It contains codes from a 2024 paper (entries dated 2024-07-10)
  but none of the autumn-2026 releases I tested (e.g. Bolívar Centeno's [209,10,140]₄ from 5 Nov 2026 still
  shows 138). So I compared against everything else I could find, not just the table.
- MinT (Salzburg, database dated 2024-09-05) gives a best-known value below the claimed d in all 61 cells
  (`out/mint_cells.tsv`).

### Merged comparison

I collected every earlier public code over GF(3), GF(4), GF(5) that I could read into
`out/external_codes.tsv` (2,488 records, 1,748 distinct cells; in 310 cells one of them is above the live table), added them to the live table and closed the
result under puncturing, shortening, appending a zero coordinate, subcodes, and juxtaposition of two codes
of equal dimension (`closure.py`, `out/closure_result.txt`). Result: **no claimed cell is reached, and in
every claimed cell the merged bound equals the table value.**

Sources in the merge, all read directly:

| Source | Public | Relevant content |
|---|---|---|
| Crawford, Zenodo 24865345 (v1.0.0) | 2026-12-05 | GF(3)/GF(4)/GF(5) codes, e.g. [210,10,139]₄, [211,10,140]₄ |
| Crawford, Zenodo 24972836 (v2.0.0) | 2026-12-08 11:54 UTC | 91 GF(3), 64 GF(4), 6 GF(5) codes, plus its list of others' 2026 codes |
| Crawford, Zenodo 24979638 (v2.1.0) | 2026-12-08 15:59 UTC — **25 min after the claim session began** | one more GF(4) code; does not touch any claimed cell either |
| Vivas, Zenodo 24962158 | 2026-12-08 04:29 UTC | closest prior work: same method on cyclic length-124 GF(5) codes, k = 9, 10, 12, 13 |
| Bolívar Centeno, Zenodo 23989999 | 2026-11-05 | 13 GF(4) codes |
| Yu, Chen, Sun, Zhu, arXiv:2608.18664 | 2026-08-19 | GF(3) lengths 169–179, GF(4) lengths 75–78 |
| nondoli11/classical-code-records (GitHub) | 2026-12-08 09:47 UTC | 239 cells, high-rate only (k ≥ 21) |
| arhancanli/quantavane-records, vidigoat/optimization-records, rpinho/math-certificates, Loop (Zenodo 24641243), Bendkule | Oct–Dec 2026 | a few GF(3)/GF(4)/GF(5) codes, none near the claimed cells |
| E. Chen's quasi-twisted code database | full listings for q = 3, 4, 5 read (1,055 codes) | above the table only at [168,13,93]₃, [176,14,96]₃, [153,10,99]₄, [182,13,114]₄, [195,13,122]₄ and seven GF(5) cells with n ≤ 93, none near a claimed cell; one GF(5) code mis-filed as 4-ary; three impossible entries (misprints) and one parsing artefact dropped, listed in `out/external_codes_dropped_as_impossible.tsv` |
| Bayreuth (Braun–Kohnert–Wassermann): all 31 update pages 2008–2013 | 2008–2013 | 298 codes over GF(3)/GF(4)/GF(5) merged; none exceeds the table (two page headings show a larger d, but the minimum distance computed on the same page equals the table's value, so they are misprints). The 2005 list was read but not merged: it has only dimensions up to 8 and nothing near these cells |

Not named in the claim's source list: Pinho's and Bendkule's repositories (they are inside Crawford's
collection, which the claim did merge), the Bayreuth pages, MinT, and `Foundation-0/gfq-codes` (which holds
only upper-bound work, no codes).

### Does it follow easily from something known?

- Not from a neighbouring table entry or any collected code by the standard derivations (above).
- Not by a general theorem that I know of: deleting s coordinates guarantees only d − s, and the gain here
  (1 to 12 above that) depends on the particular positions.
- Item 61 specifically: Vivas's published [98,12,60]₅ comes from a cyclic [124,12,83]₅ code by the same
  method, 11 hours earlier. I tested all 3,612,280 ways of deleting four coordinates from it; every one gives
  distance exactly 56. So [94,12,57]₅ is not a puncturing of that code (`out/puncture_test_vivas.txt`).
  The two parents also have different check polynomials.
- The method itself is known and is the table's own: 14 of the 61 cells are credited there to Grassl–White
  ("special puncturings", ISIT 2004) and 13 to Maruta et al. (puncturing cyclic codes, ACCT 2006). The claim
  is a better choice of positions on the same parents, not a new construction.

### Searches

Full list with times in `LOG.md`. In short: Zenodo API (21 queries, 316+ records scanned), GitHub repository
search (14 queries), arXiv API (10 queries), 16 web searches by exact parameters, problem names and method,
Chen's database, MinT, Maruta's tables (cover only k ≤ 6, 5, 5 for q = 3, 4, 5, so none of these cells), and
the papers named above. Nothing at or above the claimed values turned up.

### What appeared after the claim was made

- Crawford v2.1.0 (15:59 UTC on 2026-12-08) and its GitHub mirror: no overlap with the 61 cells.
- Nothing else posted on 8–9 December that I found concerns these cells.
- The live table on 2026-12-09 still shows the old values in all 61 cells.

### What I could not read

| Not read | Why | Does it matter? |
|---|---|---|
| Bayreuth online code database (`cgi-bin/axel/codedb`), which has tables for GF(3) k=11, GF(4) k=7, GF(5) k=8 (items 1–6, 33–35, 60) | server returns the program file instead of running it; the Wayback copy is the same | Probably not: its improvements were announced on the update pages, which I read in full, and none is in these cells. But I could not confirm it directly |
| Grassl & White, ISIT 2004, and Maruta et al., ACCT-10 2006, full texts | paywalled / proceedings site gone | Low: the table credits both for these very cells, so their values are the "before" values |
| `usize/truth-mines` | excluded by instruction | Crawford's index lists it as active from 17 Nov 2026 on linear codes; I did not open it |
| GitHub code search; repositories whose name and description do not mention codes | needs a login; repository search only matches names and descriptions | A deposit under an unrelated name would be missed |
| Journal papers after mid-2024 that are not on arXiv; arXiv:2609.31300 and 2607.12242 beyond their titles | not searched / not read in full | Low; neither title concerns records in these fields |
| Submissions sent privately to the table's maintainer | not public | Cannot count against the claim |

I judged none of these an obvious place for the result, so the verdict stays "nothing found". The first row
is the one I would look at again if the database comes back.

## Things that worried me

- The table alone would have been a weak comparison, because it lags the 2026 releases. The claim says this
  too and compares against a merged list; my independent merge agrees with theirs.
- The field is moving by the hour: Vivas's deposit using the same method appeared 11 hours before this
  session, and Crawford's v2.1.0 appeared 25 minutes into it. A same-day deposit that neither I nor the
  claim found is the most likely way this could be wrong.
- The claim's source list does not name every source that exists (Bayreuth, MinT; Pinho and Bendkule only
  through Crawford's collection). None of them changes anything.
- Minor wording: the file headers say "constacyclic" for codes that are simply cyclic.
- Log times are from my own notes and are accurate to a few minutes, not to the second.

## Files in this folder

- `REPORT.md`, `verdicts.csv`, `LOG.md` (searches and pages, with times)
- `mycheck.c` (my checker), `structure_check.py`, `macwilliams_check.py`, `puncture_test.c`, `closure.py`,
  `gather_external.py`, `parse_tables.py`, `cells_table.py`, `mint_cells.py`, search helpers
- `out/` — all outputs; `tests/` — pass and fail examples; `theirs/` — the claim's checker as built;
  `web/` — every page and archive downloaded (except one program file served in place of a web page, deleted unrun; see `web/bayreuth/codedb_cgi_NOTE.txt`)
