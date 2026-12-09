# Log of searches, pages read and actions (times in UTC, 2026-12-09)

| time (UTC) | action | result |
|---|---|---|
| 18:44 | Read claim/PACK.md, CLAIM.md, PROOF.md, MANIFEST.txt (not check.py) | 13 items; claim is R(C4,K_{2,q^2-q-1}) = q^2+q-1 |
| 18:50 | Wrote check/mycheck.py from the definition (own checker) | |
| 18:46 | Ran mycheck.py on all 13 files (out/mycheck_all.txt) | all ACCEPT; q5 file REJECTed for n=18 |
| 18:46 | Downloaded + read Harborth–Mengersen 1996, https://ajc.maths.uq.edu.au/pdf/13/ocr-ajc-v13-p119.pdf (pages rendered as images, read pp. 2,4,5,6,7) | Thm 1: R(C4,K_{2,n}) <= n+2q for 2<=s<=q-1; Thm 2 (14): n+2q-1 <= R <= n+2q for 1<=s<=q-2, q prime power. Lower bound there = ER(q) minus an absolute vertex and q-s+1 of its neighbours. Proof of Thm 1 re-derived by me for s=q-2: correct. |
| 18:46 | Downloaded + read DS1 rev #18 (24 Apr 2026), https://www.combinatorics.org/ojs/index.php/eljc/article/download/DS1/pdf , Sec 3.3.1(f), 3.3.2(f),(l), 5.3 (C4 vs books) | "20, 22, 22, 24, 25, 26, 27, 28/29, 30 and 32 for 12<=n<=21" confirmed; n=19 is 28/29 |
| 18:47 | WebSearch: Dybizbański "On some Ramsey numbers of C4 versus K_{2,n}" JCMCC 2013 | no full text found |
| 18:47 | WebSearch: Ramsey number C_4 versus K_{2,n} polarity graph Erdős–Rényi exact values new lower bound 2025 2026 arXiv | found book-graph papers arXiv 2108.11201, 2506.10477; nothing on K_{2,n} |
| 18:47 | WebSearch: "R(C_4, K_{2,19})" OR "R(C4,K2,19)" ... 29 | nothing relevant |
| 18:48 | curl https://combinatorialpress.com/jcmcc/vol87/ | lists Dybizbański, JCMCC 87, 137-145 (2013); no PDF/abstract available there |
| 18:48 | WebSearch (extended): Dybizbański "Ramsey numbers of C4 versus K2,n" abstract ... | found thesis PDF at mimuw.edu.pl |
| 18:48 | WebSearch (extended): "K_{2,n}" "C_4" Ramsey "q^2-q-1" polarity graph triangle removed | only star/book results |
| 18:49 | Downloaded + read Dybizbański PhD thesis (Polish), https://www.mimuw.edu.pl/media/uploads/doctorates/thesis-janusz-dybizbanski.pdf , abstract, Ch. 3 (pp. 23-25, 29-31), Ch. 6 | Thm 3.2: n even, q odd, s<=q/2 => R<=n+2q-1 (does not touch n=q^2-q-1, which is odd with s=q-2). Table 3.1: n=19 "28-29". Values 14,15,18,38 only. |
| 18:49 | Downloaded + read arXiv 2108.11201 (Li, Lin, Peng, Ramsey numbers of quadrilateral versus books; JGT 103 (2023)) in full | **Thm 3 / Cor 1: r(C4,B_{q^2-q-2}) = q^2+q-1. Lower-bound graph for odd q, t=q-1: ER_q minus {<0,0,1>, w_q, w_{q+1}} — for q≡3 mod 4 this is ER_q minus a triangle with three external polar lines, i.e. the claim's graph. Only the book property (non-adjacent pairs) is stated there.** |
| 18:51 | Own experiments exp_triangles.py, exp_tests.py, exp_recipe.py, exp_subsets.py (outputs in out/) | see REPORT |
| 18:53 | OpenAlex API: works citing Harborth–Mengersen 1996 (W2752201994; 11 works) and Li–Lin–Peng (W3193978006; 3 works) | only new item: arXiv 2604.02086 |
| 18:53 | Read arXiv 2604.02086 (Dewan, Gupta, Mishra, On Ramsey number of K_{2,n} versus even cycles, Apr 2026), pp. 1-4 | long even cycles only; not relevant |
| 18:53 | arXiv API queries: all:Ramsey AND "K_{2,n}" AND "C_4"; Ramsey AND polarity AND C_4; abs:Ramsey AND abs:quadrilateral; abs:Ramsey AND abs:C_4 (29 hits listed); abs:Ramsey AND abs:"4-cycle"; abs:Ramsey AND abs:"K_{2,n}" | nothing on R(C4,K_{2,n}); related: 2311.13582, 2409.12770, 1710.06383, 2605.06253 (downloaded, grepped for K_{2,n}/Harborth/Dybizbański: no relevant content) |
| 18:54 | WebSearch: "Star-Quadrilateral Ramsey Number and Beyond" Chen Zhang Zhang 2025 | paper not found online (NOT READ) |
| 18:54 | WebSearch (extended): Ramsey number quadrilateral versus complete bipartite graph K_{2,n} exact value "polarity graph" 2024..2026 | nothing on K_{2,n} |
| 18:54 | WebSearch: Radziszowski Small Ramsey Numbers DS1 revision 19 2026; then read https://www.cs.rit.edu/~spr/ElJC/eline.html and EJC DS1 landing page | rev #18 (24 Apr 2026) is the latest; no rev #19 |
| 18:54 | Semantic Scholar API search for Dybizbański's paper | HTTP 429 (rate limited) — NOT READ |
| 18:55 | OpenAlex: title/abstract searches (C4 versus K2,n; quadrilateral bipartite; "K_{2,n}"; "K2,n"); works citing Dybizbański 2013 (W7249097895: 0), Zhang–Chen–Cheng 2017 (W2569802163: 11), Zhang–Chen–Cheng FFA 2017 (8), Wu–Sun–Radziszowski 2015 (7), Lortz–Mengersen 2003 (3) | nothing giving R(C4,K_{2,n}) values; checked arXiv 2610.41999 (R(K_{1,4},K_{m,n}), not relevant); Liu–Du, Ramsey Numbers of Complete Bipartite Graphs, Graphs Combin. 2025 is paywalled (NOT READ; DS1 describes it as asymptotic) |
| 18:55 | WebSearch (extended): "R(K_{2,2},K_{2,19})" OR "R(C_4,K_{2,19})" ... 29 | nothing |
| 18:55 | WebSearch (extended): github small Ramsey numbers new lower bounds 2026 AI agent K_{2,2} K_{2,n} ... | several 2026 AI-agent repos on classical numbers; none on this cell in results |
| 18:55 | WebSearch: polarity graph "deleting a triangle" ... Ramsey C4 K_{2,n} | nothing |
| 18:55 | GitHub API repo search: "ramsey C4 K2", 'ramsey "K_{2,n}"', "ramsey bipartite lower bound", "ramsey quadrilateral", "small ramsey numbers" (11 repos) | found chrispbsmolen/ramsey-witnesses, arhancanli/quantavane-zarankiewicz-ramsey-cells, ... |
| 18:56 | Read README of arhancanli/quantavane-zarankiewicz-ramsey-cells (Nov 2026) | its seven Ramsey values do not include R(C4,K_{2,19}); it cites github.com/alejandrozarco/ramsey-cells |
| 18:56 | **Read README, FINDINGS.md, k2x2-k2x19-lb29/README.md of github.com/alejandrozarco/ramsey-cells; commit list for that directory via GitHub API; Zenodo API record 10.5281/zenodo.23196590 (v1.1 = 10.5281/zenodo.23234619, published 2026-10-08)** | **PRIOR PUBLIC RECORD for item 1: a 2-colouring of K_28 with no K_{2,2} in colour 1 and no K_{2,19} in colour 2, "Found 2026-08-22 by prescribed-automorphism SAT search", first commit 7637a04607 (author date 2026-08-23, commit date 2026-08-25), file unchanged since. The README says it "would settle the cell at 29". No general family, no mention of polarity graphs.** |
| 18:57 | Downloaded that witness (HEAD and first commit: identical), converted with conv_edgelist.py, ran mycheck.py; networkx isomorphism test iso.py | ACCEPT for n=19; **isomorphic to the claim's q5_n19_N28.txt and also to sa_n19_N28.txt** (out/iso_n19.txt) |
| 18:57 | GitHub API: issues of alejandrozarco/ramsey-cells (2 issues), repo search "ramsey-cells" | no discussion of n=19 or of a general family |
| 18:58 | Ran the claim's own check.py (only after my checker had answered) -> out/claim_checker_output.txt | ALL VALID; N, edge counts and both maxima agree with mine on all 13 files |
| 18:58 | iso_llp.py (networkx VF2++) | claim files q=5,7,9,11,13 are isomorphic to my ER_q − triangle; for q=7, 11 that is exactly the Li–Lin–Peng graph ER_q − {e1,e2,e3}; q=17 timed out (300 s), larger q not attempted |
| 18:59 | arXiv API: all:Harborth AND Mengersen AND Ramsey (0); abs:"polarity graph" AND Ramsey (1: 1710.06383); abs:Ramsey AND "complete bipartite", 2026 only (7 listed); abs:Ramsey AND "K_{2", 2025–2026 (5 listed) | nothing on R(C4,K_{2,n}) |
| 19:00 | Zenodo API queries: +Ramsey +"K_{2,19}" (0); title:(Ramsey bipartite) (9); +Ramsey +"polarity graph" (13); title:(Ramsey quadrilateral) (1); +Ramsey +"K_{2,2}" +"K_{2,n}" (0); +Ramsey +Harborth +Mengersen (2) | read the records 21878986 (D'Ambrosio–Vergeres, five K_{2,a} vs K_{2,b} values; not ours), 23910236 (Murakami, fans and K_{3,3}/K_{3,4}; not ours), 22086492 (Boza, On Quadrilateral–Book Ramsey Numbers, 24 Aug 2026; PDF downloaded and grepped: no K_{2,n} content), 24996192 (Mahmud; created 9 Dec 2026, i.e. after the claim; unrelated values), 24738808 (Erdős #85, polarity graph minus subplanes; stars, not ours) |
| 19:01 | WebSearch (extended, Chinese): 数学进展 2025 54(2) 292-314 陈耀俊 张雪梅 张岩波 | found https://ccj.pku.edu.cn/article/info?id=679227200979013 |
| 19:01 | **Downloaded and read Chen–Zhang–Zhang, Star-quadrilateral Ramsey Number and Beyond, Adv. Math. (China) 54(2) (2025) 292–314 (PDF from ccj.pku.edu.cn): Sec. 3 intro, Sec. 3.4 (C4 versus K_{2,n}), Sec. 7 (problems)** | Thm 3.8(5): "R(C4,K_{2,(q−1)²+s}) = q²+s or q²+s+1 for 2 ≤ s ≤ q−2" (so the claim's family s=q−2 is listed as undetermined in 2025); Table 2: n=19 "28 or 29"; Thm 3.10 settles only even s with q ≥ 2s+1 (lower value). No statement of the claimed values. |
| 19:01 | WebSearch (extended): "Ramsey" "C_4" "K_{2,n}" Harborth Mengersen lower bound improved ... "q^2+q-1" | nothing |
| 19:03 | GitHub API: chrispbsmolen/ramsey-witnesses phase3/COVERAGE_IV.md and recent commits | does not cover the n=19 cell (tables only); its Table IV group is dated 8–9 Dec 2026 (after/around the claim) — noted, not counted |
| 19:03 | WebSearch (extended, Chinese): 四边形 对 完全二部图 K_{2,n} Ramsey 数 ...; WebSearch (extended): "R(C_4,K_{2,n})" exact values infinitely many n polarity graph odd prime power 2023..2026 | nothing on K_{2,n} |
| 19:04 | Downloaded Zenodo archive ramsey-cells-v1.1.zip (10.5281/zenodo.23234619, md5 3e0de648880509c595b27e501c7f63c7, record created 2026-10-08), extracted only k2x2-k2x19-lb29/witness/witness_k2x2k2x19_n28.txt, compared with the GitHub file | byte-identical; the archive was then deleted (69 MB), the extracted witness is kept in sources/zenodo_rc/ |
| 19:05 | sat_small.py: exhaustive SAT determination of R(C4,K_{2,n}), n=2..6 from the definition | 6, 8, 9, 11, 12 reproduced (SAT at R−1 with witness accepted by mycheck, UNSAT at R) |

## Not read / not reachable
- J. Dybizbański, On some Ramsey numbers of C4 versus K_{2,n}, JCMCC 87 (2013) 137–145: no full text online (combinatorialpress.com lists the title only). Substitutes read: his PhD thesis, Chapter 3 (which says it contains the results of that paper), and the description of the paper in the 2025 survey and in DS1.
- R. Lortz, I. Mengersen, JGT 43 (2003) 252–268 and Results Math. 41 (2002): paywalled, not read.
- M. Liu, B. Du, Ramsey Numbers of Complete Bipartite Graphs, Graphs Combin. 41 (2025): paywalled, not read (DS1 describes its result as asymptotic).
- X. Zhang, Y. Chen, T.C.E. Cheng, Polarity graphs and Ramsey numbers for C4 versus stars, Discrete Math. 340 (2017): full text not read (only what Li–Lin–Peng and the 2025 survey quote from it).
- MathSciNet, zbMATH, Google Scholar "cited by" lists: not accessible. Semantic Scholar API: rate-limited (HTTP 429). OpenAlex was used instead.
- GitHub code search (needs login): not used; only repository search, READMEs and the files named above.
- CNKI / Chinese-language journals other than the 2025 survey: not searched systematically.
- github.com/usize/truth-mines: deliberately not opened (posted after the claim).

## Later entries
| time (UTC) | action | result |
|---|---|---|
| 19:07 | GitHub API: all repositories matching "ramsey" created after 2026-03-01 (602 listed, sources/gh/gh_all.tsv), filtered for C4 / K_{2 / bipartite / quadrilateral / polarity / DS1 | only ramsey-cells and the Quantavane repo concern K_{2,n} cells; C4-versus-star repos (zach7036, suitedaces, Uuuuuuz) are about stars; nothing on the general family |
| 19:08 | GitHub API: README of loopfunder/ramsey-atlas; repo searches "polarity graph", "C4-free" (2026), "bipartite ramsey" (2026), "K2n ramsey", "erdos renyi polarity" | nothing relevant |
| 19:09 | exp_alltri_big.py finished q=31 | all 4960 triangles of ER_31: works iff at most one secant polar (0 mismatches) |
| 19:10 | sat_small.py finished n=7; iso_llp.py finished | R(C4,K_{2,7}) = 14 reproduced (UNSAT at N=14 in 313 s); isomorphism tests for q=17 and q=19 timed out at 300 s each (undecided) |
