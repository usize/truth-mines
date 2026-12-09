# Check of claim-66aa: eleven upper bounds on K_q(n,R)

Checked on 2026-12-09 (claim session began 2026-12-08 15:34 UTC).

## Summary

| Question | Result |
|---|---|
| **Valid?** | **11 valid**, 0 not valid, 0 couldn't tell |
| **New?** | **3 already known** (items 1, 4, 10), **8 nothing found** (items 2, 3, 5, 6, 7, 8, 9, 11), 0 couldn't tell |

- **All eleven codes are correct.** Each file has exactly the stated number of distinct words and covering
  radius exactly R, by my own exhaustive checker (two different methods over the whole space, which agree
  on every word).
- **Items 1 and 4 were already public with explicit codes.** K_6(7,3) ≤ 216 and K_6(9,3) ≤ 3888 are in
  `github.com/AlexOnGidhup/improved-code-bounds`, created and pushed on 2026-11-25, thirteen days before the
  claim. I ran my checker on that repository's files and they pass.
- **Item 10 was already announced with the identical value, but without a public code.**
  K_14(7,2) ≤ 76,832 is listed on `quantavane.com/achievements/covering-codes/cov-14-7-2/` (page metadata
  dated 2026-11-15) and in `github.com/arhancanli/quantavane-records`, `data/records.csv` (first commit
  2026-11-19, last push 2026-11-21). That row says "verified, not yet sent" and "certificate: not yet public".
  I scored this "already known" because the same bound was publicly stated three weeks earlier. The
  claim's file is the first public witness I could find. A reader who counts only verifiable prior
  codes would score item 10 "nothing found".
- **The other eight** are not in any source I could read, and they do not follow from earlier public bounds
  by the standard rules (see "Does it follow easily").
- **One number in the claim is out of date.** For item 2 the claim gives 1005 (Marosi) as the previous
  best. `Mapika/coldcore` `docs/cosets.md` (v0.3.0, 2026-10-15) already reports verified codes of size 950
  for K_6(8,3), without a code file. The claimed 864 is still smaller.

The claim's own novelty check missed three public sources: the AlexOnGidhup repository, the Quantavane
pages and repository, and the coldcore documentation.

## Verdicts

| Item | Bound | Valid | New | Best earlier public value and where |
|---|---|---|---|---|
| 1 | K_6(7,3) ≤ 216 | valid | **already known** | 216, AlexOnGidhup/improved-code-bounds, 2026-11-25 (explicit code) |
| 2 | K_6(8,3) ≤ 864 | valid | nothing found | 950, Mapika/coldcore docs, 2026-10-15 (size only); 1005, Marosi |
| 3 | K_6(8,4) ≤ 144 | valid | nothing found | 166, Marosi arXiv:2608.19872v3 |
| 4 | K_6(9,3) ≤ 3888 | valid | **already known** | 3888, AlexOnGidhup, 2026-11-25 (explicit code); also Quantavane, 2026-11-15/19 (no code) |
| 5 | K_6(9,4) ≤ 648 | valid | nothing found | 660, Marosi |
| 6 | K_6(9,5) ≤ 108 | valid | nothing found | 119, Marosi |
| 7 | K_6(10,4) ≤ 2592 | valid | nothing found | 2751, Marosi |
| 8 | K_6(10,5) ≤ 432 | valid | nothing found | 484, Marosi |
| 9 | K_10(8,3) ≤ 10000 | valid | nothing found | 11968, Kéri 2011 (direct sum) |
| 10 | K_14(7,2) ≤ 76832 | valid | **already known** (announced, no public code) | 76832, Quantavane, 2026-11-15/19; before that 78934, Kéri 2011 (Rivas Soriano) |
| 11 | K_15(6,2) ≤ 10125 | valid | nothing found | 10625, Kéri 2011 (key j) |

## 1. Validity

### What was checked

The claim has no proof to read: each item is a finite statement ("this list of M words covers Z_q^n within
radius R"), settled by exhaustive computation. So "these cases" and "all cases" coincide here. Each bound
is fully established by its file.

### My checker

`checker/covcheck.c`, written from the textbook definition before I opened the claim's checker. It reads
the file, rejects wrong-length lines and out-of-range symbols, counts distinct words, and then:

- **Method A**: computes the exact Hamming distance from every word of Z_q^n to the code by a
  coordinate-by-coordinate distance transform, giving the exact covering radius and the full distance
  distribution.
- **Method B**: enumerates the radius-R ball around every codeword explicitly, marks those words, and
  counts unmarked words.
- It then compares A and B word by word.

### Tests of the checker (`tests/test_output.txt`)

- **Should pass, and do**: binary Hamming [7,4] (K_2(7,1) = 16), ternary Hamming (K_3(4,1) = 9), ternary
  Golay (K_3(11,2) = 729), binary Golay (K_2(23,3) = 4096), and three small diagonal codes including a
  14-symbol one to exercise letter symbols.
- **Should fail, and do**: each Golay code with one word deleted, a diagonal code with one word deleted, a
  Hamming code with a duplicated line, and a radius-2 code tested at radius 1.
- **Published codes from another source**: the ten covering files of AlexOnGidhup/improved-code-bounds all
  pass (`checker/output_prior_AlexOnGidhup.txt`).

### Results on the eleven items (`checker/output_all_items.txt`)

| Item | q, n, R | Lines | Distinct | Exact covering radius | Uncovered words | A/B mismatches |
|---|---|---|---|---|---|---|
| 1 | 6, 7, 3 | 216 | 216 | 3 | 0 | 0 |
| 2 | 6, 8, 3 | 864 | 864 | 3 | 0 | 0 |
| 3 | 6, 8, 4 | 144 | 144 | 4 | 0 | 0 |
| 4 | 6, 9, 3 | 3888 | 3888 | 3 | 0 | 0 |
| 5 | 6, 9, 4 | 648 | 648 | 4 | 0 | 0 |
| 6 | 6, 9, 5 | 108 | 108 | 5 | 0 | 0 |
| 7 | 6, 10, 4 | 2592 | 2592 | 4 | 0 | 0 |
| 8 | 6, 10, 5 | 432 | 432 | 5 | 0 | 0 |
| 9 | 10, 8, 3 | 10000 | 10000 | 3 | 0 | 0 |
| 10 | 14, 7, 2 | 76832 | 76832 | 2 | 0 | 0 |
| 11 | 15, 6, 2 | 10125 | 10125 | 2 | 0 | 0 |

Further controls:

- **Damaged claim files** (`tests/damaged_claim_output.txt`): for every item I deleted the middle word,
  altered one symbol of the first word, and tested the intact file at radius R−1. All 33 runs fail, as they
  should.
- **Independent spot check** (`checker/sample_check.py`, `checker/output_sample_check.txt`): a pure-Python
  brute force on random words, sharing no code with the C checker. Every sampled word is covered. This is a
  sample, not exhaustive.
- **The claim's checker**, run only after mine had given its answers
  (`checker/output_claims_own_checker.txt`): 11 of 11 pass with the same exact covering radii. I read it;
  it is a straightforward dilation check and I found no fault in it.

### What the claim borrows

Nothing is borrowed for validity. For the comparison it borrows table values, all confirmed at source:

- **Kéri's tables** (`6-21_tables.pdf`, PDF dated 2009-10-15, site index revised 2011-11-25). Upper bounds
  and keys as the claim states: K6(7,3) 246 e, K6(8,3) 1080 f, K6(8,4) 216 e, K6(9,3) 4752 f, K6(9,4) 738 f,
  K6(9,5) 144 j, K6(10,4) 2952 f, K6(10,5) 615 f, K10(8,3) 11968 f, K14(7,2) 78934 q, K15(6,2) 10625 j.
  Lower bounds 70, 246, 46, 921, 136, 32, 417, 83, 2415, 29273, 3812 also match.
- **Marosi, arXiv:2608.19872v3** (2 Sep 2026, no later version): Table 1 gives 227, 1005, 166, 660, 119,
  2751, 484 for the seven q = 6 cells, and has no upper bound for K6(9,3), K10(8,3), K14(7,2), K15(6,2).
- The claim's statements about Patzdorf's ledger, nondoli11, ramuza0113-sketch and Florath are accurate.
- Not material: the lower bounds quoted are Kéri's; Marosi has since raised four of them (K6(9,3) ≥ 926,
  K6(10,4) ≥ 441, K14(7,2) ≥ 29404, K15(6,2) ≥ 3862). All claimed sizes remain far above them.

## 2. Novelty

### The records the claim says it beats

Kéri's and Marosi's numbers are quoted correctly, but they were not the best public values for four cells:

- **K_6(7,3)** and **K_6(9,3)**: AlexOnGidhup/improved-code-bounds (2026-11-25) has K_6(6,2) ≤ 216, found
  by the same matrix method, and states as consequences K_6(7,3) ≤ 216 (append a coordinate),
  K_6(9,3) ≤ 3888 (direct sum with K_6(3,1) = 18) and K_6(10,3) ≤ 15552, each with a code file. GitHub API:
  `created_at 2026-11-25T09:53:49Z`, `pushed_at 2026-11-25T10:13:53Z` (`sources/github_api/`). The claim's
  K_6(7,3) code is a different code (no puncturing of it has covering radius 2), but the bound is the same.
- **K_14(7,2)**: Quantavane, as described in the summary. Its repository was created 2026-11-19 and last
  pushed 2026-11-21; the row is in the first commit. A third party (issue #133 in thiagopatzdorf/Matematica,
  6 Dec 2026) records reading Quantavane's covering-code pages on 23 and 25 November. Quantavane also
  lists K_6(9,3) ≤ 3888 and K_6(10,3) ≤ 15552. The number 76,832 = 2·14^4 is exactly what the claim's
  construction gives (a two-element syndrome set over a codimension-3 map), which makes the earlier
  announcement credible, though I could not check a code that is not public.
- **K_6(8,3)**: 950 in coldcore's documentation, as noted above.

It is also worth noting that the five bounds the claim withdrew match the AlexOnGidhup repository's values
for K_7(9,4), K_5(9,3), K_5(9,4), K_5(9,5) exactly.

### Newer tables, editions and corrections

- Kéri's site: nothing newer than December 2011 in `/~keri/`, `/codes/`, `/codes-hu/`, `/codes-hu/lemez/`.
- Marosi: v3 is the latest arXiv version; the `coldcase` repository matches the paper.
- Later ledgers and deposits read: Patzdorf's ledger (2026-10-07) and its seven open issues; Florath's
  post-Kéri table (2026-09-21); nondoli11 (2026-12-08 13:12 UTC, two hours before the claim session);
  Hashimoto (ramuza0113-sketch, Zenodo 24867072); Mitchell (Zenodo 24908140, 2026-12-06, abstract only);
  Maharaj arXiv:2610.03760; chrispbsmolen/covering-codes; leaps-in-bounds; numberdb; Cairn Commons;
  ruturajr-raval (K_4(8,4) ≤ 27 and three lower-bound notes); jareth89-gif/Syndicate-Sovereign-Ai-Systems
  (2026-12-03: K_8(8,5) ≤ 64, K_11(8,4) ≤ 1331, K_13(8,4) ≤ 2197).
  None has an upper bound for a q ∈ {6, 10, 14, 15} cell other than those listed above, and none of their
  bounds implies a claimed cell by alphabet projection.

### Does it follow easily from something known?

`closure/closure.py` takes every upper bound public before the claim and closes the table under the
standard rules: radius monotonicity, K_q(n+1,R) ≤ q·K_q(n,R), K_q(n+1,R+1) ≤ K_q(n,R), direct sum,
alphabet projection K_q ≤ K_{q+1}, the product K_{q1q2}(n,R1+R2) ≤ K_{q1}(n,R1)·K_{q2}(n,R2), and Kéri's
key j, K_{tq}(n,R) ≤ CAN(n−R,n,t)·K_q(n,R).

- **Result** (`closure/closure_output.txt`): items 1, 4 and 10 are in the public table already. For the
  other eight the closure gives exactly the previous values (950, 166, 660, 119, 2751, 484, 11968, 10625),
  so none follows.
- **Covering-array numbers** for rule j came from Colbourn's tables (archived copies) and the current
  ca-tools table (2026-12-09). The closest calls: K_6(9,4) ≤ CAN(5,9,3)·K_2(9,4) = 381·2 = 762 > 648;
  K_15(6,2) ≤ 625·K_3(6,2) = 625·17 = 10625, and K_3(6,2) ≤ 17 still stands (a September 2026 Zenodo note
  confirms the interval 15–17 is unchanged); K_15(6,2) ≤ CAN(4,6,3)·K_5(6,2) = 111·125.
- **Among the claim's own items**, 1 and 4 follow from K_6(6,2) ≤ 216, which is the earlier repository's
  result and not in the claim. The other nine are independent of each other under these rules.
- **No general theorem** that I know gives these sizes. Neighbouring prime-power alphabets get
  K_q(8,3) ≤ q^4 from linear codes with covering radius 2 and length 7, but that needs a field.
- **Method**: the construction is the classical matrix method (unions of cosets of a subgroup of the
  alphabet group). `Mapika/coldcore` v0.3.0 runs exactly this as its default first stage, and three other
  groups used it in November and December 2026. The bounds are therefore the kind that anyone running a
  public tool on these cells could reach, but I found no one who published them.

### Searches

Every search and page, with times, is in `SEARCHLOG.md`. In outline:

- Web search by cell name, by exact numbers (144, 108, 432, 648, 864, 2592, 10000, 76832, 10125) and by
  method, in standard and extended modes.
- arXiv API, newest first, for "covering codes", "covering code", "covering radius", "K_q(n,R)", "football
  pool", "saturating sets".
- GitHub: repository search with twelve keyword sets, issue and pull-request search including the exact
  cell strings, all repositories of fifteen users active in this area, all branches of the cited
  repositories.
- OpenAlex: works citing Marosi, Kéri–Östergård 2005, Östergård 1991 and 1999; exhaustive title and
  abstract filters for "covering code(s)", "covering radius", "Kéri" since August 2026.
- DataCite (which indexes every Zenodo DOI): 2026 records with "covering code(s)" in the title, or
  Kéri/"upper bound" in the description.

## What I could not read

- **Zenodo itself.** Its API and record pages returned 403/404 to this machine. I covered it through
  OpenAlex and DataCite metadata (titles and abstracts), which showed deposits up to 8 December. I did not
  open any Zenodo file, including Mitchell's and Hashimoto's.
- **Quantavane's code for K_14(7,2).** Not public, by their own statement.
- **Wayback Machine** snapshots of the Quantavane pages: the archive was partly offline and returned none.
  The dating rests on GitHub's creation and push times and on the third-party issue.
- **fohn.app**: JavaScript-only page; unread. Its GitHub organisation has only a binary K(20,3) repository.
- **Lobstein's covering-radius bibliography**: server error on every address tried.
- **Colbourn's live covering-array tables**: now behind a sign-in. I used archived copies (2019–2022) and
  the ca-tools table.
- **Full texts** of Monte Carmelo, Discrete Math. 313 (2013), and dos Santos & Monte Carmelo, Linear
  Algebra Appl. (2014), on covering codes over rings and modules: abstracts only. They give general bounds
  for "short coverings" and predate every later table, none of which credits them with these cells.
- **Full texts** of Kéri–Östergård 2005 and 2006 and the Cohen–Honkala–Litsyn–Lobstein book: not fetched.
  The rule they supply (key j) is quoted in Maharaj's paper and I verified it myself.
- **Rivas Soriano's 2005–2008 results** behind Kéri's key q: unpublished communications.
- **Google Scholar, Hugging Face, GitLab**: not searched. Semantic Scholar returned no citations for
  Marosi.
- **Private results.** Quantavane holds "verified, not yet sent" records, so other groups may hold
  unpublished codes for the remaining cells. That cannot be checked.

None of the unread sources is an obvious home for the eight remaining bounds, with the partial exception of
Zenodo, which I searched through two independent indexes rather than directly.

## Worries

- This field had at least eight independent groups publishing K_q(n,R) records between August and December
  2026, several within days of the claim. "Nothing found" for the eight items means nothing in the sources
  above, on the day I looked.
- The claim checked a ledger from October and a few repositories, and missed two earlier sources that hold
  three of its eleven items. Its "previous best" column should be read with that in mind.
- The verdict on item 10 depends on how one treats an earlier announcement without a public witness. I
  have stated both readings above.

## Files

- `verdicts.csv`: one line per item.
- `SEARCHLOG.md`: every search and page read, with times (UTC).
- `checker/`: `covcheck.c` (my checker), `sample_check.py`, and outputs for the eleven items, the earlier
  repository's codes, the spot check and the claim's own checker.
- `tests/`: test codes, their output, and the damaged-file output.
- `closure/`: the rule-closure script and its output.
- `sources/`: pages and files read (Kéri, Marosi, arXiv papers, Quantavane, Cairn Commons, covering-array
  tables, API responses) and `sources/evidence/` with the key files from the repositories. The large clones
  were deleted after reading.
