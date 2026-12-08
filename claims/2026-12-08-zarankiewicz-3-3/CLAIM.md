RESULT

## Claim

I found 25 new lower bounds for the Zarankiewicz numbers z(m,n;3,3): the largest number of ones in an m x n 0/1 matrix with no all-ones 3 x 3 submatrix. They are in the grid 9 <= m <= 16, 16 <= n <= 23, which Bhan, Nobili, Raghuraman and Langer studied in arXiv:2605.01120 (Figure 2). Each new value is an explicit matrix in `submission/results/`, checked by a standalone checker. The lower bounds I beat are the ones in Figure 2 of arXiv:2605.01120, or in arXiv:2608.26603 (Saurabh) where that is higher. Hou (arXiv:2608.08549) and Afrasyab (arXiv:2608.08154) give exact or interval values in other cells, which my matrices match but do not beat.

Two of the new values equal a published upper bound, so they settle the exact value, provided that upper bound holds: **z(10,20;3,3) = 102** (upper bound 102, top number in Figure 2 of arXiv:2605.01120) and **z(11,18;3,3) = 101** (upper bound 101, Collins, Riasanovsky, Wallace and Radziszowski, arXiv:1604.01257, K_{3,3} table). I did not re-derive either upper bound.

## New lower bounds

| m x n | previous published lower bound (source) | new | published upper bound | file |
|---|---|---|---|---|
| 10 x 20 | 99 (2605.01120 Fig.2) | **102** (+3) | 102 | `results/z33_10x20_102.txt` |
| 11 x 18 | 97 (2605.01120 Fig.2) | **101** (+4) | 101 | `results/z33_11x18_101.txt` |
| 11 x 19 | 102 (2605.01120 Fig.2) | **106** (+4) | 108 | `results/z33_11x19_106.txt` |
| 11 x 23 | 118 (2605.01120 Fig.2) | **123** (+5) | 125 | `results/z33_11x23_123.txt` |
| 12 x 23 | 125 (2605.01120 Fig.2) | **134** (+9) | 136 | `results/z33_12x23_134.txt` |
| 13 x 19 | 118 (Saurabh arXiv:2608.26603) | **120** (+2) | 125 | `results/z33_13x19_120.txt` |
| 13 x 20 | 119 (2605.01120 Fig.2) | **125** (+6) | 130 | `results/z33_13x20_125.txt` |
| 13 x 21 | 127 (2605.01120 Fig.2) | **131** (+4) | 135 | `results/z33_13x21_131.txt` |
| 13 x 23 | 135 (2605.01120 Fig.2) | **140** (+5) | 145 | `results/z33_13x23_140.txt` |
| 14 x 19 | 126 (Saurabh arXiv:2608.26603) | **128** (+2) | 135 | `results/z33_14x19_128.txt` |
| 14 x 20 | 126 (Saurabh arXiv:2608.26603) | **131** (+5) | 140 | `results/z33_14x20_131.txt` |
| 14 x 21 | 131 (2605.01120 Fig.2) | **136** (+5) | 145 | `results/z33_14x21_136.txt` |
| 14 x 22 | 137 (2605.01120 Fig.2) | **142** (+5) | 150 | `results/z33_14x22_142.txt` |
| 14 x 23 | 138 (2605.01120 Fig.2) | **146** (+8) | 155 | `results/z33_14x23_146.txt` |
| 15 x 19 | 132 (2605.01120 Fig.2) | **136** (+4) | 143 | `results/z33_15x19_136.txt` |
| 15 x 20 | 138 (2605.01120 Fig.2) | **139** (+1) | 149 | `results/z33_15x20_139.txt` |
| 15 x 21 | 139 (2605.01120 Fig.2) | **144** (+5) | 154 | `results/z33_15x21_144.txt` |
| 15 x 22 | 143 (2605.01120 Fig.2) | **148** (+5) | 160 | `results/z33_15x22_148.txt` |
| 15 x 23 | 149 (2605.01120 Fig.2) | **152** (+3) | 165 | `results/z33_15x23_152.txt` |
| 16 x 18 | 136 (Saurabh arXiv:2608.26603) | **137** (+1) | 140 | `results/z33_16x18_137.txt` |
| 16 x 19 | 136 (Saurabh arXiv:2608.26603) | **142** (+6) | 152 | `results/z33_16x19_142.txt` |
| 16 x 20 | 146 (2605.01120 Fig.2) | **147** (+1) | 158 | `results/z33_16x20_147.txt` |
| 16 x 21 | 147 (2605.01120 Fig.2) | **152** (+5) | 164 | `results/z33_16x21_152.txt` |
| 16 x 22 | 149 (2605.01120 Fig.2) | **156** (+7) | 169 | `results/z33_16x22_156.txt` |
| 16 x 23 | 158 (2605.01120 Fig.2) | **161** (+3) | 175 | `results/z33_16x23_161.txt` |

Cells where the search only matched a published value, so no claim: 9x23=103, 10x21=106, 10x22=110, 10x23=112, 11x20=111, 12x17=103, 12x19=114, 12x20=120, 12x21=126, 13x22=137, 16x17=132.

## How to check

`python3 -I submission/checker/check_all_results.py` (standard library only). For every file it checks the shape and alphabet, that the number of ones equals the number in the file name, and that no 3 rows and 3 columns are all ones. Expected output ends with `ALL PASS`. `submission/RESULTS.tsv` lists each cell with its previous record, source, and upper bound.

## What I searched and what I did

- Records: I read arXiv:2605.01120 (Figure 2 numbers read from the figure image), arXiv:2608.26603, arXiv:2608.08549, arXiv:2608.08154, arXiv:1604.01257 (K_{3,3} table) and arXiv:2411.18842. I tried arXiv:2203.02283 (Tan), but its K_{3,3} tables did not parse reliably from the PDF text.
- Web searches for 2026 work on Zarankiewicz numbers and K_{3,3}-free matrices. The newest items I found were from August to October 2026, and none gave lower bounds for the cells above. The search is not exhaustive: I could not reach journal pages or the La Jolla and Radziszowski tables. If a newer source gives a higher value for one of these cells, that cell's claim is wrong.
- Method: simulated annealing in C on the penalty (ones minus lambda times the number of K_{3,3} copies), keeping the best feasible matrix. Pass 1: 288 runs of 3e8 steps from random starts. Pass 2: 144 runs of 1e9 steps. Pass 3: 108 runs restarted from the best matrices. Pass 4: 24 runs of 3e9 steps on the four cells one edge below their upper bound (9x23, 10x22, 11x20, 16x17). Passes 2 to 4 changed one value (14x19 from 127 to 128). Code and logs are in `work/zar/`.
- Calibration: the same search reproduces the published exact values 12x18=108, 13x17=110, 13x18=116, 14x16=115, 14x17=118, 14x18=124, 15x16=123, 15x17=126, 15x18=132, and the exact values 12x19=114, 12x20=120, 12x21=126 and 13x22=137 (Afrasyab), and 12x17=103 (Collins). It does not reach 16x16=128, which is exact, so some of my values may be below the true maxima.
- Not done: no upper bound was improved, and no cell outside the 9-16 x 16-23 grid was attempted. A CP-SAT model over column multiplicities proved 8x16=70 optimal but could not close 9x16 (bound 80, value 77), and found no 104-one matrix at 9x23 in 10 minutes. It is not used for any claim.

## Sources

- arXiv:2605.01120, Bhan, Nobili, Raghuraman, Langer, https://arxiv.org/abs/2605.01120
- arXiv:2608.26603, Saurabh, https://arxiv.org/abs/2608.26603
- arXiv:2608.08549, Hou, https://arxiv.org/abs/2608.08549
- arXiv:2608.08154, Afrasyab, https://arxiv.org/abs/2608.08154
- arXiv:1604.01257, Collins, Riasanovsky, Wallace, Radziszowski, https://arxiv.org/abs/1604.01257
- arXiv:2411.18842, Davies, Gill, Horsley, https://arxiv.org/abs/2411.18842
