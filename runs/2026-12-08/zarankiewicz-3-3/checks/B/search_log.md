# Log of searches and pages read (times UTC, 2026-12-09)

| time | action | result |
|---|---|---|
| 18:44 | read claim/PACK.md, claim/CLAIM.md, claim/RESULTS.tsv, two result files | 25 items, all lower bounds z(m,n;3,3) |
| 18:45 | wrote src/my_checker.py from the definition; ran on all 36 files | all 25 items PASS (and 11 non-items) |
| 18:45 | curl arxiv.org/pdf + /abs for 2605.01120, 2608.26603, 2608.08549, 2608.08154, 1604.01257, 2411.18842, 2203.02283 | all downloaded (lit/) |
| 18:50 | read 2605.01120 (latest version) full text | see below |
| 18:46 | rendered p.6 of 2605.01120v3 (Figure 2) to PNG and transcribed all 72 cells by eye | claim's "previous" numbers from Fig. 2 are transcribed correctly; Fig. 2 upper bounds 10x20: 102, 11x18: 101 |
| 18:47 | read 2608.26603 (Saurabh) in full | 13x19>=118, 14x19>=126, 16x18>=136 (+2 by padding); as the claim says |
| 18:47 | read 2608.08549 (Hou) in full | 7 exact values (12,18),(13,17),(13,18),(14,17),(14,18),(15,17),(15,18); none is a claim item |
| 18:47 | read 1604.01257 (Collins et al.) p.11-12, Table 4 | z(11,18;3)<=101 and z(16,18;3)<=140, z(16,17;3)<=133 confirmed |
| 18:48 | read 2203.02283v2 (Tan) sec. 1-4; rendered p.8 (Table 3) and extracted fonts (src/tan_table3.py) | **z3(10,20)=102 and z3(11,18)=101 are BOLD = exact ("proven by the methods in this paper")** -> items 1, 2 known since 2022 |
| 18:48 | read 2608.08154 (Afrasyab) p.1-5 | 12xn=6n (18..22), 13x22=137, 132<=z(16,17)<=133; none is a claim item |
| 18:48 | WebSearch (extended): "Zarankiewicz numbers z(m,n;3,3) K_{3,3}-free lower bounds 2026 new constructions" | found github.com/joaoamaro70/zarankiewicz, github.com/iscottyd/zarankiewicz (issue #1), KABCTTRHC repo, the arXiv papers above |
| 18:48 | WebSearch: arXiv Zarankiewicz "K_{3,3}" exact values "z(10,20" / "z(11,18" | only the cited arXiv papers + 2610.05442, 2609.18429 (second-order = K_{2,2}, not relevant) |
| 18:48 | WebSearch: "Zarankiewicz" "3,3" lower bounds matrices github "16x23" ... simulated annealing | NeurIPS 2026 page "Discovery of 6 New Zarankiewicz Numbers via LLM-guided Evolutionary Search" (neurips.cc/virtual/2026/168553), nothing else new |
| 18:48 | GitHub API api.github.com/repos/joaoamaro70/zarankiewicz (+ /commits, /git/trees) | created 2026-10-24T21:46:05Z, pushed 2026-10-25T21:08:56Z (server-side); 13 commits 24-25 Oct 2026 |
| 18:48 | git clone joaoamaro70/zarankiewicz; read README.md, literature.csv | **verified matrices for all 72 cells of the grid; 25/25 claim cells have >= the claim's value** (results/ last changed 2026-10-24) |
| 18:49 | ran my checker on that repo's 25 matrices (out/prior_joaoamaro70_check.txt) | all K33-free; 21 equal to the claim, 4 larger (15x22:150, 15x23:156, 16x22:158, 16x23:163) |
| 18:49 | GitHub API: dfield/finite-zarankiewicz-closures, iscottyd/zarankiewicz, joaoamaro70 events | dfield: created 2026-07-04, pushed 2026-07-15. iscottyd: created 2026-12-02, pushed 2026-12-06 |
| 18:49 | GitHub API: joaoamaro70/zarankiewicz/issues (6 issues) read in full | #1 Fedorenko 2026-10-25 (z(13,19)=120, cites "your update from 24 October"); #2 Iordanis 2026-11-24; #3 Wei 2026-11-26; #4 Lean repo 2026-11-30; #5, #6 Iordanis 2026-12-09 (AFTER the claim; upper bounds only) |
| 18:50 | git clone dfield/finite-zarankiewicz-closures; read README; my checker on data/*.csv | Z(11,19)=106, Z(11,23)=123, Z(12,23)=134 exact with witnesses, committed 2026-07-06/07 -> items 3,4,5 known since July 2026 |
| 18:51 | git clone Parcly-Taxel/Kyoto (Tan's repo, last push 2022-04-19); decoded kyoto/data/3x3 entries for (10,20) and (11,18); my checker | 102-one 10x20 and 101-one 11x18 witnesses, both K33-free, committed 2022-03-03 and 2022-01-30 |
| 18:51 | src/closure.py: one-line consequences of the papers the claim itself cites | items 1,2,3,4,5,7,8 are implied by those papers alone |
| 18:51 | Wayback: archive.org/wayback/available and CDX for the joaoamaro70 repo | no snapshot / Internet Archive "temporarily offline" -> no independent archive date |
| 18:52 | src/compare_matrices.py: claim matrices vs joaoamaro70 matrices | none identical; many differ in degree sequences, so not copies |
| 18:52 | Zenodo API + DOI for records 23637633, 24514126, 24553293, 24692101 | **403 Forbidden ("unusual traffic") - could not read** |
| 18:53 | GitHub API + README of Oleg-Fedorenko/zarankiewicz-13x19 (2026-10-25), QED032/zarankiewicz-16x17-16x18 (2026-11-26), carlosmtravis182-sketch/zarankiewicz-extremal-lean4 (2026-11-30), iscottyd/zarankiewicz (2026-12-02..06), KABCTTRHC/green-brierley-trent-polymath | Lean repo README (30 Nov) tabulates 22 frontier lower bounds identical to joaoamaro70's and says they "match values published between 2025 and October 2026 by Borsik (2025), Norris (Zenodo 22985558, Sep 2026), Amaro (Oct 2026), Fedorenko (Zenodo 23637633, Oct 2026)" |
| 18:53 | read Davies-Gill-Horsley 2411.18842 p.7 and Table 2 (p.13, rendered) | Table 2 lists only improved cells; (10,20) and (11,18) are not in it, so the 102 in Bhan Fig. 2 is Tan's value (exact). No lower bounds in this paper |
| 18:53 | WebSearch: "Norris Zarankiewicz z(m,n;3,3) lower bounds Zenodo 2026 K_{3,3}-free matrices" | Norris record not found by search (Zenodo itself blocked) |
| 18:53 | WebSearch: "Borsik 2025 Zarankiewicz numbers K_{3,3} lower bounds table" | not found |
| 18:53 | WebSearch: "Discovery of 6 New Zarankiewicz Numbers via LLM-guided Evolutionary Search" NeurIPS 2026 | NeurIPS 2026 version of Bhan et al. (6 exact values, 38 lower bounds); page not opened, table not read |
| 18:53 | read joaoamaro70 paper/main.pdf p.1-2 (PDF created 2026-10-25T20:56Z; dated "October 25, 2026") | abstract: improves 18 lower bounds for 13<=m<=16, 18<=n<=23; Figure 1 shows the same numbers as README; says "Some cells listed as open in [Bhan] were already settled in [Tan, Collins]" |
| 18:56 | wrote REPORT.md and verdicts.csv; stopped | 25 valid, 25 already known |
