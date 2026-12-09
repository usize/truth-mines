# Build submission/CLAIM.md from RESULTS.tsv so that the text and the files agree.
import csv, os
ROOT = "/Users/Shared/eight-hours/1208-5a1794"
rows = list(csv.DictReader(open(os.path.join(ROOT, "submission/RESULTS.tsv")), delimiter="\t"))
new = [r for r in rows if int(r["gain"]) > 0]
same = [r for r in rows if int(r["gain"]) == 0]
exact_new = [r for r in new if r["verified_ones"] == r["published_upper"]]
L = []
A = L.append
A("RESULT")
A("")
A("## Claim")
A("")
A(f"I found {len(new)} new lower bounds for the Zarankiewicz numbers z(m,n;3,3): the largest number of ones in an m x n 0/1 matrix with no all-ones 3 x 3 submatrix. They are in the grid 9 <= m <= 16, 16 <= n <= 23, which Bhan, Nobili, Raghuraman and Langer studied in arXiv:2605.01120 (Figure 2). Each new value is an explicit matrix in `submission/results/`, checked by a standalone checker. The lower bounds I beat are the ones in Figure 2 of arXiv:2605.01120, or in arXiv:2608.26603 (Saurabh) where that is higher. Hou (arXiv:2608.08549) and Afrasyab (arXiv:2608.08154) give exact or interval values in other cells, which my matrices match but do not beat.")
A("")
A("Two of the new values equal a published upper bound, so they settle the exact value, provided that upper bound holds: **z(10,20;3,3) = 102** (upper bound 102, top number in Figure 2 of arXiv:2605.01120) and **z(11,18;3,3) = 101** (upper bound 101, Collins, Riasanovsky, Wallace and Radziszowski, arXiv:1604.01257, K_{3,3} table). I did not re-derive either upper bound.")
A("")
A("## New lower bounds")
A("")
A("| m x n | previous published lower bound (source) | new | published upper bound | file |")
A("|---|---|---|---|---|")
for r in new:
    src = r["source_of_previous"].split(" (")[0].replace("LLM ", "")
    A(f"| {r['rows_m']} x {r['cols_n']} | {r['previous_published_lower']} ({src}) | **{r['verified_ones']}** (+{r['gain']}) | {r['published_upper']} | `{r['file']}` |")
A("")
A("Cells where the search only matched a published value, so no claim: " + ", ".join(f"{r['rows_m']}x{r['cols_n']}={r['verified_ones']}" for r in same) + ".")
A("")
A("## How to check")
A("")
A("`python3 -I submission/checker/check_all_results.py` (standard library only). For every file it checks the shape and alphabet, that the number of ones equals the number in the file name, and that no 3 rows and 3 columns are all ones. Expected output ends with `ALL PASS`. `submission/RESULTS.tsv` lists each cell with its previous record, source, and upper bound.")
A("")
A("## What I searched and what I did")
A("")
A("- Records: I read arXiv:2605.01120 (Figure 2 numbers read from the figure image), arXiv:2608.26603, arXiv:2608.08549, arXiv:2608.08154, arXiv:1604.01257 (K_{3,3} table) and arXiv:2411.18842. I tried arXiv:2203.02283 (Tan), but its K_{3,3} tables did not parse reliably from the PDF text.")
A("- Web searches for 2026 work on Zarankiewicz numbers and K_{3,3}-free matrices. The newest items I found were from August to October 2026, and none gave lower bounds for the cells above. The search is not exhaustive: I could not reach journal pages or the La Jolla and Radziszowski tables. If a newer source gives a higher value for one of these cells, that cell's claim is wrong.")
A("- Method: simulated annealing in C on the penalty (ones minus lambda times the number of K_{3,3} copies), keeping the best feasible matrix. Pass 1: 288 runs of 3e8 steps from random starts. Pass 2: 144 runs of 1e9 steps. Pass 3: 108 runs restarted from the best matrices. Pass 4: 24 runs of 3e9 steps on the four cells one edge below their upper bound (9x23, 10x22, 11x20, 16x17). Passes 2 to 4 changed one value (14x19 from 127 to 128). Code and logs are in `work/zar/`.")
A("- Calibration: the same search reproduces the published exact values 12x18=108, 13x17=110, 13x18=116, 14x16=115, 14x17=118, 14x18=124, 15x16=123, 15x17=126, 15x18=132, and the exact values 12x19=114, 12x20=120, 12x21=126 and 13x22=137 (Afrasyab), and 12x17=103 (Collins). It does not reach 16x16=128, which is exact, so some of my values may be below the true maxima.")
A("- Not done: no upper bound was improved, and no cell outside the 9-16 x 16-23 grid was attempted. A CP-SAT model over column multiplicities proved 8x16=70 optimal but could not close 9x16 (bound 80, value 77), and found no 104-one matrix at 9x23 in 10 minutes. It is not used for any claim.")
A("")
A("## Sources")
A("")
A("- arXiv:2605.01120, Bhan, Nobili, Raghuraman, Langer, https://arxiv.org/abs/2605.01120")
A("- arXiv:2608.26603, Saurabh, https://arxiv.org/abs/2608.26603")
A("- arXiv:2608.08549, Hou, https://arxiv.org/abs/2608.08549")
A("- arXiv:2608.08154, Afrasyab, https://arxiv.org/abs/2608.08154")
A("- arXiv:1604.01257, Collins, Riasanovsky, Wallace, Radziszowski, https://arxiv.org/abs/1604.01257")
A("- arXiv:2411.18842, Davies, Gill, Horsley, https://arxiv.org/abs/2411.18842")
open(os.path.join(ROOT, "submission/CLAIM.md"), "w").write("\n".join(L) + "\n")
print("wrote CLAIM.md:", len(new), "new cells,", len(exact_new), "exact-settling cells,", len(same), "matching cells")
