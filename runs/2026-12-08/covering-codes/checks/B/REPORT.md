# Check of claim-66aa: 11 upper bounds on K_q(n,R)

Final report, written 2026-12-09 about 17:10 UTC. The claim was made in a session that began 2026-12-08 15:34 UTC.

## Summary

| Question | Result |
|---|---|
| Valid? | **11 valid**, 0 not valid, 0 couldn't tell |
| New? | **3 already known** (items 1, 4, 10), **8 nothing found** (items 2, 3, 5, 6, 7, 8, 9, 11), 0 couldn't tell |

- **Every code file proves its bound.** Two exact whole-space checkers that I wrote from the definition, and afterwards the claim's own checker, all agree on the word counts and covering radii.
- **Items 1 and 4 were public before the claim, with explicit codes.** K_6(7,3) ≤ 216 and K_6(9,3) ≤ 3888 are in `github.com/AlexOnGidhup/improved-code-bounds`, created and last pushed on 25 November 2026. I ran my checker on that repository's files and they pass.
- **Item 10 was announced before the claim, without a code.** K_14(7,2) ≤ 76,832, the identical number, is listed on quantavane.com on a page dated 15 November 2026. This is the weakest of the three "already known" verdicts; the caveats are below.
- **For the other eight items I found no earlier source at or below the claimed value**, and none follows from earlier public bounds by the standard table rules.
- **Two of the claim's "previous best" figures are out of date** (items 2 and 9, and possibly 8), though the claimed values still beat the better figures.

| Item | Bound | Valid | New | Best earlier public value I found |
|---|---|---|---|---|
| 1 | K_6(7,3) ≤ 216 | valid | already known | 216, AlexOnGidhup repo, 2026-11-25, with code |
| 2 | K_6(8,3) ≤ 864 | valid | nothing found | 950, Mapika/coldcore docs, 2026-10-15, no code (claim says 1005) |
| 3 | K_6(8,4) ≤ 144 | valid | nothing found | 166, Marosi |
| 4 | K_6(9,3) ≤ 3888 | valid | already known | 3888, Quantavane (Nov 2026, no code) and AlexOnGidhup repo (2026-11-25, with code) |
| 5 | K_6(9,4) ≤ 648 | valid | nothing found | 660, Marosi |
| 6 | K_6(9,5) ≤ 108 | valid | nothing found | 119, Marosi |
| 7 | K_6(10,4) ≤ 2592 | valid | nothing found | 2751, Marosi |
| 8 | K_6(10,5) ≤ 432 | valid | nothing found | 484, Marosi (coldcore docs of 2026-10-15 mention 483, unclear whether achieved) |
| 9 | K_10(8,3) ≤ 10000 | valid | nothing found | 10888, implied by Mitchell's K_9(8,3) ≤ 4689 of 2026-12-07 (claim says 11968) |
| 10 | K_14(7,2) ≤ 76832 | valid | already known | 76,832, quantavane.com, page dated 2026-11-15, no code |
| 11 | K_15(6,2) ≤ 10125 | valid | nothing found | 10625, Kéri |

## 1. Validity

### What was checked

The definition used is the published one (Cohen, Honkala, Litsyn, Lobstein, *Covering Codes*; Kéri's tables; Marosi's Section 1). A code C ⊆ Z_q^n has covering radius at most R if every word of Z_q^n is within Hamming distance R of some codeword, and K_q(n,R) is the smallest size of such a code. A file of M distinct words with covering radius at most R therefore proves K_q(n,R) ≤ M.

I wrote my checkers before opening `check_covering.py` or `verify_all.sh`.

- **`checker/covcheck.c`** computes the exact distance from every word of the space to the code by a coordinate-by-coordinate distance transform. It also rejects wrong lengths and symbols outside the alphabet, and counts distinct words. As a cross-check it recomputes distances by direct comparison with every codeword, for all words when the space is small and for a random sample otherwise.
- **`checker/ballmark.c`** is a second exact method. It enumerates the Hamming ball around every codeword, marks a bitmap of the whole space, and counts unmarked words.

### Tests of the checkers

Output is in `out/selftest_output.txt` and `out/ballmark_output.txt`.

- **Should pass, and do:** the ternary Golay code (729 words, n=11, R=2), the quinary Hamming code of length 6 (625 words, R=1), the ternary Hamming code of length 4 (9 words), the Kalbfleisch–Stanton code for K_6(3,1) = 18, and a q=15 repetition code that exercises the symbols a–e.
- **Should fail, and do:** each of those with one word removed, the Golay code with one symbol changed, a correct code tested at radius R−1, a file with an out-of-range symbol, and a file with a short line.
- **Damaged claim files fail:** for each of the 11 files, removing the first word, removing the last word, or testing at radius R−1 gives FAIL (`out/damage_claim_files_output.txt`).

### Results on the 11 items

| Item | File | Distinct words | Exact covering radius | covcheck | ballmark | Claim's checker |
|---|---|---|---|---|---|---|
| 1 | K6_7_3_M216 | 216 | 3 | PASS | PASS | PASS |
| 2 | K6_8_3_M864 | 864 | 3 | PASS | PASS | PASS |
| 3 | K6_8_4_M144 | 144 | 4 | PASS | PASS | PASS |
| 4 | K6_9_3_M3888 | 3888 | 3 | PASS | PASS | PASS |
| 5 | K6_9_4_M648 | 648 | 4 | PASS | PASS | PASS |
| 6 | K6_9_5_M108 | 108 | 5 | PASS | PASS | PASS |
| 7 | K6_10_4_M2592 | 2592 | 4 | PASS | PASS | PASS |
| 8 | K6_10_5_M432 | 432 | 5 | PASS | PASS | PASS |
| 9 | K10_8_3_M10000 | 10000 | 3 | PASS | PASS | PASS |
| 10 | K14_7_2_M76832 | 76832 | 2 | PASS | PASS | PASS |
| 11 | K15_6_2_M10125 | 10125 | 2 | PASS | PASS | PASS |

Outputs are in `out/my_checker_output.txt` (with the SHA-256 of each file), `out/ballmark_output.txt` and `out/their_checker_output.txt`. No file has duplicate words. Every claimed size is above the known lower bound for its cell, so nothing contradicts the tables.

### "These cases" and "all cases"

Each item is a single finite statement, and its file settles it completely. There is no general theorem in the claim, so there is no "all cases" part to score.

The claim's description of how the codes were built (C = {x : Hx ∈ D} for a matrix H over Z_q and a small set D) is not needed for validity, because the word lists are checked directly. I did confirm it is consistent with the files: each q=6 file is a union of 2 to 6 cosets of a subgroup of Z_6^n, and the q=15 file is itself a subgroup (`out/structure_output.txt`).

### What the claim borrows

| Borrowed statement | Source read | Holds? |
|---|---|---|
| Kéri's upper bounds 246, 1080, 216, 4752, 738, 144, 2952, 615 (q=6), 11968, 78934, 10625, with keys e, f, f, f, f, j, f, f, f, q, j | `6-21_tables.pdf` at old.sztaki.hu/~keri/codes/ | Yes, all values and keys match |
| Kéri's lower bounds 70, 246, 46, 921, 136, 32, 417, 83, 2415, 29273, 3812 | same PDF | Yes |
| Kéri's tables last revised 2011 | index page; last entry 2011.11.21 | Yes |
| Marosi's 227, 1005, 166, 660, 119, 2751, 484, and that the paper does not touch K_6(9,3), K_10(8,3), K_14(7,2), K_15(6,2) | arXiv:2608.19872v3, Table 1; file tree of Mapika/coldcase | Yes |
| Patzdorf's ledger lists the Kéri or Marosi value for all 11 cells | `ledger/cells.json` on all 125 branches | Yes |
| Ledger and nondoli values 1887, 1134, 1250, 248, 50 for the withdrawn cells | ledger; nondoli11 README | Yes |
| "I found nothing below these previous values for any listed cell" | my own search | **No** for items 1, 4, 10 (see below); and lower values than quoted exist for items 2, 8, 9 |

## 2. Novelty

### Items 1 and 4: already known

`github.com/AlexOnGidhup/improved-code-bounds` was created on 2026-11-25 09:53 UTC and last pushed at 10:13 UTC the same day (GitHub API). That is 13 days before the claim. It contains:

- `codes/covering/K6_6_2__216.txt`, giving K_6(6,2) ≤ 216 (Kéri's table has 274);
- `codes/covering/K6_7_3__216.txt`, giving K_6(7,3) ≤ 216;
- `codes/covering/K6_9_3__3888.txt`, giving K_6(9,3) ≤ 3888;
- `codes/covering/K6_10_3__15552.txt`, giving K_6(10,3) ≤ 15552.

My checker passes all four (`out/earlier_AlexOnGidhup_check.txt`). The codes differ from the claim's: the two K_6(7,3) codes share no word and the two K_6(9,3) codes share 4. The bounds are the same.

That repository's README says the last three follow from K_6(6,2) ≤ 216 by standard rules: append a coordinate for (7,3), and take the direct sum with K_6(3,1) = 18 for (9,3), since 216 · 18 = 3888. My own rule closure (`tools/derive.py`, `out/derive_output.txt`) confirms both derivations.

K_6(9,3) ≤ 3,888 is also listed on quantavane.com, whose timeline dates it to 10 November 2026.

### Item 10: already known, with caveats

`https://quantavane.com/achievements/covering-codes/cov-14-7-2/` states "K_14(7,2) ≤ 76,832 … the best value known before was 78,934 (Rivas Soriano, 2008). Verified, not yet sent." This is exactly the claimed number.

Evidence for the date:

- The page's own metadata gives `dateModified` 2026-11-15, and the site's `sitemap.xml` gives 2026-11-15 for all seven covering-code pages. The newest date anywhere in the sitemap is 2026-11-19.
- The site's timeline reports "four smaller covering codes in Gerzson Kéri's tables" on 10 November 2026 and "two smaller covering codes" on 11 November. The site lists six in all.
- An independent party, W. Mitchell's Zenodo record 10.5281/zenodo.24908141 (created 2026-12-07), cites the sibling page for K_7(9,2) as read on 6 December 2026. That shows the covering-code pages were online before the claim, though it does not name the K_14(7,2) page.

Caveats:

- **No code is published.** I found none on the site or in Quantavane's GitHub repositories, and Mitchell's record also notes "no code found" for the sibling record. The earlier statement is an announcement that cannot be checked.
- **The dates are the site's own.** The Wayback Machine returned no snapshots and was partly offline when I tried.

I score this "already known" because the identical bound was publicly stated by someone else before the claim, and the record it replaces (78,934, Rivas Soriano) is itself an entry reported to the table keeper without a published code. A reader who counts only bounds with a public witness should read item 10 as "nothing found"; the claim's file would then be the first public code for this value.

### Items 2, 3, 5, 6, 7, 8, 9, 11: nothing found

No source I could read has these bounds or better. The best earlier values I found are in the summary table. Two differ from what the claim states, and a third may:

- **Item 2.** `docs/cosets.md` in Mapika/coldcore (v0.3.0, 2026-10-15) has a measurements table giving "best verified size per seed" for K_6(8,3) as 950, 955 and 972 from 600-second runs. No code file is given. The claim quotes 1005.
- **Item 8.** `docs/search-passes.md` in the same repository uses a seed file named `best_483.txt` for q=6, n=10, R=5 in an example that attacks size 482, and has a table row "K_6(10,5), M = 483, 6 uncovered at the wall". I could not tell from the text whether a full 483-word covering code was reached; no code file is given. The claim quotes 484. Either way the claimed 432 is far below.
- **Item 9.** Mitchell's K_9(8,3) ≤ 4689 (2026-12-07) gives K_10(8,3) ≤ 10888 by the alphabet-extension rule that Kéri's table already uses (key k). The claim quotes 11968.

**Do they follow easily from something known?** I closed all bounds that were public before the claim under the rules Kéri's tables use: K_q(n+1,R+1) ≤ K_q(n,R); K_q(n+1,R) ≤ q·K_q(n,R); direct sum; merging symbols from a larger alphabet; extension from a smaller alphabet; and the alphabet-product rule K_tq(n,R) ≤ σ_t(n,n−R)·K_q(n,R), with current covering-array sizes from coveringarraytools. The inputs were Kéri's tables, Marosi, Patzdorf's ledger, Maharaj, nondoli11, Hashimoto, Mitchell, AlexOnGidhup, Quantavane, jareth89 and the coldcore figures. Only items 1 and 4 come out (`out/derive_output.txt`). That output lists 483 as the prior value for K_6(10,5); it was fed in as the most cautious reading of the coldcore text and makes no difference to the result. The product rule was applied with the best covering-array sizes known today, not with proven minima, so a future smaller covering array could in principle change that; I did not try to rule this out.

**The method is not new.** Covering the quotient group by translates of the syndrome ball (the "matrix method") is classical. For q=6 with the group Z_2 × Z_3 it is documented and implemented in Mapika/coldcore's `docs/cosets.md` since October 2026, and it was used over Z_6 by the AlexOnGidhup run. The claim does not present the method as new.

### Where I looked

Full queries, pages and times are in `LOG.md`.

- **The records at source.** Kéri's index page and `6-21_tables.pdf`; Marosi's arXiv abstract page (v3 is the latest version) and PDF; the full file tree of Mapika/coldcase.
- **Newer tables and ledgers.** Patzdorf's ledger on every branch, and its issue tracker; Florath's post-Kéri table; chrispbsmolen/covering-codes; coveringarraytools.
- **Papers.** arXiv API, 11 queries sorted by date; Maharaj arXiv:2610.03760; Florath arXiv:2606.09600 and 2606.16688; Davydov et al. arXiv:2609.16078. Marosi's paper itself reports a search of arXiv, DBLP, OpenAlex and Lobstein's bibliography in August 2026 that found no upper-bound improvement for q ≥ 5 since 2011.
- **Zenodo.** 28 queries, including the exact cell names; records by Mitchell, Hashimoto and Patzdorf read.
- **GitHub.** Repository search by name, description and README in four batches. The last batch lists every repository whose README mentions Kéri, sztaki, Marosi or 2608.19872 and was pushed since mid-August 2026; I looked at each covering-code one. Repositories cloned and searched are listed in `sources/repos_commits.txt`.
- **Web.** Seven searches by cell names and exact numbers.
- **By following citations.** Mitchell's Zenodo record led to both the AlexOnGidhup repository and the Quantavane pages. Neither turned up in my first keyword searches, and the claim's own novelty check did not mention either.

### What I could not read

- **Colbourn's covering-array tables** at public.asu.edu sit behind a sign-in page. I used coveringarraytools, their public successor, instead.
- **The Wayback Machine** was partly offline and returned no snapshots for the Quantavane pages. This affects only the dating of item 10.
- **Kéri and Östergård's papers** (Des. Codes Cryptogr. 2005; Discrete Math. 2007) are paywalled, and the SZTAKI repository copy has no full text. Their results are already in Kéri's 2011 tables, so they are not a likely place for a better value.
- **GitHub code search** needs a sign-in. A repository that never mentions Kéri, Marosi or "covering code" in its name, description or README would be missed.
- **Quantavane's unpublished material**, private submissions to table keepers, and social media.

None of these is an obvious home for the eight remaining bounds, so I have left them at "nothing found" and not downgraded them to "couldn't tell".

### Appeared after the claim

I found nothing relevant dated after 2026-12-08 15:34 UTC. As instructed, I ignored `usize/truth-mines`. The nondoli11 repository was pushed at 13:12 UTC on 8 December, before the claim, and has no q = 6, 10, 14 or 15 cells.

## 3. Things that worried me

- **Three of eleven had prior art that the claim's novelty check missed.** These cells are being worked on by several automated efforts using the same method, and the values it produces are "natural" ones (products of powers of the prime factors of q). The claim's withdrawn list contains four values (1372, 1250, 250, 50) that are exactly those in the AlexOnGidhup repository, and the same repository holds items 1 and 4. Independent rediscovery of the remaining eight elsewhere, unpublished or in a place I did not find, is more likely than usual.
- **The public coldcore tool implements this search for q=6.** Its documented ten-minute result for K_6(8,3) is 950, so 864 is not what the tool gives out of the box, but the gap between "known" and "obtainable by running public software longer" is small for items 2, 3, 5, 6, 7 and 8.
- **Item 10 rests on an announcement without a code** and on self-reported dates. I have said how to read it if that is not accepted.
- **The claim's "previous best" column** is wrong for items 1 and 4 (already matched), and out of date for items 2 and 9 (possibly also 8).

## 4. Files in this folder

| Path | Content |
|---|---|
| `verdicts.csv` | One line per item |
| `LOG.md` | Every search and page read, with times |
| `checker/covcheck.c`, `checker/ballmark.c` | My two checkers; `run_all.sh` runs the first on all items |
| `checker/run_theirs.sh` | Runs the claim's checker, used only after mine had answered |
| `tests/` | Generator for the known-good and damaged test codes, and the damage test on the claim's files |
| `out/` | All checker outputs, the rule-closure output, the structure analysis, and the check of the earlier repository's files |
| `tools/derive.py` | Closure of prior public bounds under the standard rules |
| `sources/` | Downloaded tables, papers, API responses, the cloned repositories that matter, and `evidence/` copies of files from clones I removed for size |
