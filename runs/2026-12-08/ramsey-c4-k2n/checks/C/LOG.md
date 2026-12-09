# Log of searches and pages read

All times UTC on 2026-12-09 (machine clock). Session ran 20:02 – 20:22.
Raw outputs are in `out/` and `sources/`. "Read" means I read the text myself; "abstract" means metadata only.

## Claim files

| time | action | result |
|---|---|---|
| 20:02 | Read `claim/PACK.md`, `CLAIM.md`, `DISAGREEMENT.md`, `PROOF.md`, `MANIFEST.txt`, `graphs/q5_n19_N28.txt`. Did **not** open `claim/check.py` yet. | Only item 1 (n = 19) is to be scored. |
| 20:07 | After my own checker had given its answers: read and ran `claim/check.py` (copy in `work/theirs/`) -> `out/their_checker_output.txt` | Agrees with mine on the claim file (n = 19 valid, n = 18 invalid), my damaged file (invalid) and the earlier GitHub witness (valid). |

## Checker and validity

| time | action | result |
|---|---|---|
| 20:03 | Wrote `checker/mycheck.py` from the definition; `checker/make_tests.py`, `checker/run_tests.sh` -> `out/selftest.txt` | 11/11 tests as expected: C5 (n=2), Petersen (n=5), ER_5 (n=21) accepted; C5 (n=1), Petersen (n=4), ER_5 (n=20) rejected; 5 damaged copies of the claim file rejected. |
| 20:03 | Ran it on `graphs/q5_n19_N28.txt` (n=19 and n=18) and `graphs/sa_n19_N28.txt` -> `out/item1.txt` | n=19 ACCEPT (max common nbrs 1, max common non-nbrs 18); n=18 REJECT, as it must be since R(C4,K_{2,18}) = 27. |
| 20:10 | `checker/exh.c` on the output of `nauty-geng -f N` (all C4-free graphs), N = 2..15 -> `out/exhaustive_small.txt`, `out/exh15_part*.txt` | Graph counts match OEIS A006786 as I remember it (not looked up). Reproduces R(C4,K_{2,n}) = 6, 8, 9, 11, 12, 14, 15 for n = 2..8 exactly as in DS1 Tables IVb/IVc. |
| 20:11 | `checker/hm_upper_n19.py` -> `out/hm_upper_n19.txt` | Arithmetic of my re-derivation of the upper bound 29 (REPORT §1.3). |
| 20:14 | `checker/er5_triples.py` -> `out/er5_triples.txt`: all 4,495 three-vertex deletions of ER_5 tested for n = 19 | 15 witnesses, all triangles of non-absolute points (15/20); claim file is isomorphic to one. |
| 20:12–20:20 | Same for N = 16 in three background parts (`out/exh16_part*.txt`), 1,318,017,549 graphs | m(16) = 9, so R(C4,K_{2,9}) = 16, as in DS1. |

## Sources read

| time | page / file | what I read | result |
|---|---|---|---|
| 20:03 | DS1 rev #18, https://www.combinatorics.org/ojs/index.php/eljc/article/download/DS1/pdf (`sources/ds1/ds1.pdf`, text in `ds1.txt`) | title page, revision table, Sec. 3.3.1 (a)–(h), Tables IVb/IVc, Sec. 3.3.2 (f), reference entries [HaMe4], [Dyb1] | "20, 22, 22, 24, 25, 26, 27, 28/29, 30 and 32 for 12 ≤ n ≤ 21": n = 19 is 28/29. Rev #18 dated 24 Apr 2026. |
| 20:07 | https://www.cs.rit.edu/~spr/ElJC/eline.html (`sources/web/eline.html`) and https://www.cs.rit.edu/~spr/ElJC/ejcram18.pdf | whole page; PDF compared byte-for-byte with the EJC copy | #18 (24 Apr 2026) is the latest revision; the two PDFs are identical. No newer edition. |
| 20:03–20:06 | Harborth & Mengersen, Australas. J. Combin. 13 (1996) 119–128, https://ajc.maths.uq.edu.au/pdf/13/ocr-ajc-v13-p119.pdf (`sources/hm/`) | pp. 119–124 (Lemmas 1–3, Theorem 1 with proof, Theorem 2 with proof); page images p2, p4 for the formulas the OCR lost | Thm 1 (12): r(C4,K_{2,n}) ≤ n + 2⌈√n⌉ if n ∈ {2,5,37,3137} or 2 ≤ s ≤ q−1. Thm 2 (14): n+2q−1 ≤ r ≤ n+2q for prime-power q, s ≤ q−2. For n = 19: q = 5, s = 3. |
| 20:04 | GitHub API https://api.github.com/repos/alejandrozarco/ramsey-cells (`sources/github/repo_api.json`) | metadata | created_at 2026-08-21T18:17:11Z, pushed_at 2026-12-07T14:46:29Z, public, 1 star. |
| 20:04 | `git clone https://github.com/alejandrozarco/ramsey-cells` (HEAD 7ef15ce; the 600 MB clone was deleted afterwards, the relevant files and the full `git log`, tags and hashes are kept in `sources/github/ramsey-cells-evidence/`) | README.md; `k2x2-k2x19-lb29/README.md`; `witness/witness_k2x2k2x19_n28.txt`; `git log`, tags | Witness added in the first commit 7637a04 (author date 2026-08-23, commit date 2026-08-25); sha256 0e78cf5e… identical at 7637a04, v1.0, v1.1, HEAD. README: "A coloring of K_28 gives R > 28, i.e. >= 29, which rules out 28 and would settle the cell at 29." |
| 20:05 | Converted that witness and ran my checker -> `out/prior_witness_check.txt`; `checker/iso.py` -> `out/iso_n19.txt` | ACCEPT for n = 19. Isomorphic to the claim's `q5_n19_N28.txt` (explicit vertex map, re-verified entry by entry). The claim's `sa_n19_N28.txt` is isomorphic to it too. |
| 20:05 | GitHub API `/releases`, `/events`, `/issues?state=all` (`sources/github/releases.json`, `events.json`, `issues.json`) | all | Release v1.1 published 2026-10-08T09:01:44Z at commit 8f312da; v1.0 published 2026-10-06T19:49:29Z. Last PushEvent 2026-12-07T14:46:30Z, head 7ef15ce (= my clone). Issues opened by third parties: #1 arhancanli 2026-11-19, #2 mayankkejriwal 2026-12-01. |
| 20:05 | Wayback Machine availability + CDX API for the repo URL; Software Heritage origin API (`sources/github/archives.txt`) | – | No snapshot in either archive. |
| 20:05 | `grep -ri truth-mines` over the clone | – | No mention (the only "usize" hit is Lean's `USize` type). |
| 20:05 | DataCite API, dois 10.5281/zenodo.23234619, 10.5281/zenodo.23196590 and versions (`sources/zenodo/datacite_*.json`) | metadata + description | v1.1 registered 2026-10-08T09:02:00Z; v1.0 (10.5281/zenodo.23196591) registered 2026-10-06T19:49:46Z. |
| 20:05–20:06 | Zenodo API https://zenodo.org/api/records/23234619 and `/files` (first attempt 403, then OK) (`sources/zenodo/rec_23234619.json`, `files_23234619.json`) | metadata | created 2026-10-08T09:01:59Z, open access; one file `ramsey-cells-v1.1.zip`, 69,224,564 bytes, md5 3e0de648880509c595b27e501c7f63c7. |
| 20:06 | Downloaded that zip (md5 matched), extracted the K_{2,19} witness (`sources/zenodo/v1.1/witness_k2x2k2x19_n28.from_zenodo.txt`), ran my checker -> `out/zenodo_witness_check.txt`. Zip then deleted (69 MB). | sha256 identical to the GitHub file; ACCEPT for n = 19. The archived README has the same "≥ 29 … would settle the cell at 29" text and the table row "R(K_{2,2}, K_{2,19}) | 28/29 | K_28". |
| 20:08 | `github.com/arhancanli/quantavane-zarankiewicz-ramsey-cells` (API + clone; README kept in `sources/github/other-repos/`) | README | Created 2026-11-19; its README (commits of 2026-11-20/21) cites "github.com/alejandrozarco/ramsey-cells (2026 …; Zenodo doi:10.5281/zenodo.23196590)". It does not itself treat K_{2,19}. |
| 20:08 | `github.com/chrispbsmolen/ramsey-witnesses` (clone; README kept in `sources/github/other-repos/`) | grep for K_{2,19} | Nothing on this cell. |
| 20:13 | `github.com/jamesal1/ramsey_records` (clone; README kept in `sources/github/other-repos/`) | README, grep | Classical K_k / K_k − e records only; nothing on this cell. |
| 20:14 | Li, Lin, Peng, *Ramsey numbers of quadrilateral versus books*, https://arxiv.org/pdf/2108.11201 (`sources/llp/`) | Abstract, Theorems 1–3, Corollaries 1–2, Sec. 3.2 (proof of Thm 3), Sec. 4 | r(C4,B_18) = 29 via ER_5 minus ⟨0,0,1⟩ and its two absolute neighbours. Not a K_{2,19} witness (`out/er5_triples.txt`: 0 of 15 such deletions work). |
| 20:15 | web search `Dybizbański "On some Ramsey numbers of C4 versus K2,n" JCMCC 87 2013 pdf`, then J. Dybizbański, thesis summary (Polish), https://mimuw.edu.pl/media/uploads/doctorates/summary-pl-janusz-dybizbanski.pdf (`sources/dyb/`) | Section on R(C4,K_{2,n}) (HM bound, main theorem, list of values) | No open copy of the JCMCC paper. Summary: main theorem is an upper bound n+2q−1 for even n, q odd, s ≤ q/2; values n = 14, 15, 18, 38. Nothing on n = 19. |
| 20:09 | DataCite abstracts: 10.5281/zenodo.21878986 (D'Ambrosio–Vergeres, Aug 2026), 10.5281/zenodo.23910236 (Murakami, Nov 2026), 10.5281/zenodo.22086492 (Boza, Aug 2026), 10.5281/zenodo.24952193 (Kawane, 7 Dec 2026) (`sources/datacite/doi_*.json`) | abstracts only | R(K_{2,n},K_{2,m}) for large n; fans and K_{3,·}; C4 versus books; C4 versus stars. None gives R(C4,K_{2,19}). |

## Searches

| time | where | query | result |
|---|---|---|---|
| 20:07 | web search | `Ramsey number R(C4, K_{2,19}) = 29` | Survey, HM paper, Li–Lin–Peng; nothing stating the value. |
| 20:07 | web search | `"ramsey-cells" alejandrozarco Ramsey K_{2,2} K_{2,19} coloring K_28` | The repo is **not** surfaced by web search. |
| 20:07 | web search | `Ramsey number quadrilateral versus K_{2,n} polarity graph "K_{2,n}" C4 exact value 2025 OR 2026 arXiv` | arXiv:2604.02086, 2506.10477, 2409.12770, 2108.11201, 1710.06383; none on C4 vs K_{2,n} values. |
| 20:07 | web search | `Radziszowski "Small Ramsey Numbers" dynamic survey DS1 revision 19 OR "revision #19" 2026` | No revision #19. (The search summary's "January 6, 2026" date for #18 is wrong; the PDF and author's page say 24 April 2026.) |
| 20:13 | web search (extended) | `"K_{2,19}" Ramsey "C_4" OR "K_{2,2}" lower bound 29 coloring K_28 witness 2026` | Nothing relevant (found `jamesal1/ramsey_records`, checked above). |
| 20:13 | web search | `Erdős–Rényi polarity graph delete triangle Ramsey number C4 versus K_{2,n} "n+2q" Harborth Mengersen improved lower bound q^2-q-1` | Parsons / Tait–Timmons / book papers; nothing on this family. |
| 20:08 | GitHub repository search API (`sources/github/repo_searches.txt`) | `ramsey K_{2,19}`; `ramsey C4 K2n`; `ramsey cells`; `small ramsey numbers bipartite witness`; `ramsey quadrilateral polarity`; `R(C4,K_{2,n})` | `ramsey cells` returns alejandrozarco/ramsey-cells first (plus 5 others, checked or unrelated). Others: 0 or junk. |
| 20:09 | DataCite API, 16 queries (`out/datacite_arxiv_searches.txt`, raw JSON in `sources/datacite/`) | titles/descriptions: `"K_{2,19}"`; ramsey + quadrilateral; ramsey + C4 + bipartite; ramsey + "28/29"; ramsey + "C_4" + "K_{2,n}"; ramsey + polarity + "K_{2"; ramsey + "complete bipartite" 2025–26; ramsey + "K_{2,n}"; "ramsey numbers" + cells 2026; exact strings R(K_{2,2}, K_{2,19}) etc.; ramsey + Harborth + Mengersen 2024–26 | Only relevant hit: the ramsey-cells Zenodo records (10.5281/zenodo.23196590 / .23196591 / .23234619). Its description does not name K_{2,19}, which is why exact-number queries miss it. |
| 20:09 | arXiv API, 10 queries (same output file; raw XML in `sources/arxiv/`) | `all:"K_{2,19}"`; Ramsey + "C_4" + "K_{2,n}"; Ramsey + quadrilateral + bipartite; ti: Ramsey + "K_{2,n}"; Ramsey + "polarity graph"; Ramsey + "C_4" + "complete bipartite"; ti: Ramsey + quadrilateral; Ramsey + "4-cycle" + "K_{2,"; Ramsey + Erdős–Rényi + C_4 | 2605.06253, 2604.02086 (K_{2,n} vs long cycles), 2402.16816, 2108.11201, 1303.5475 (other problems). Nothing on R(C4,K_{2,19}). |

## Not read / not reachable

See REPORT §4.
