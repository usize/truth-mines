RESULT

New upper bounds on K_q(n,R), the minimum size of a q-ary code of length n with covering radius R. Each is given by an explicit code in `codes/` and checked by `check_covering.py`.

| cell | new bound | previous best | source of previous | Kéri lower bound | file |
|---|---|---|---|---|---|
| K_6(7,3) | **216** | 227 | Marosi 2026 (Kéri 2011 had 246) | 70 | `codes/K6_7_3_M216.txt` |
| K_6(8,3) | **864** | 1005 | Marosi 2026 (Kéri 2011 had 1080) | 246 | `codes/K6_8_3_M864.txt` |
| K_6(8,4) | **144** | 166 | Marosi 2026 (Kéri 2011 had 216) | 46 | `codes/K6_8_4_M144.txt` |
| K_6(9,3) | **3888** | 4752 | Kéri table 2011 (key f: direct sum) | 921 | `codes/K6_9_3_M3888.txt` |
| K_6(9,4) | **648** | 660 | Marosi 2026 (Kéri 2011 had 738) | 136 | `codes/K6_9_4_M648.txt` |
| K_6(9,5) | **108** | 119 | Marosi 2026 (Kéri 2011 had 144) | 32 | `codes/K6_9_5_M108.txt` |
| K_6(10,4) | **2592** | 2751 | Marosi 2026 (Kéri 2011 had 2952) | 417 | `codes/K6_10_4_M2592.txt` |
| K_6(10,5) | **432** | 484 | Marosi 2026 (Kéri 2011 had 615) | 83 | `codes/K6_10_5_M432.txt` |
| K_10(8,3) | **10000** | 11968 | Kéri table 2011 (key f: direct sum) | 2415 | `codes/K10_8_3_M10000.txt` |
| K_14(7,2) | **76832** | 78934 | Kéri table 2011 (key q: Rivas Soriano) | 29273 | `codes/K14_7_2_M76832.txt` |
| K_15(6,2) | **10125** | 10625 | Kéri table 2011 (key j: K_tq(n,R) <= sigma_t(n,n-R) K_q(n,R)) | 3812 | `codes/K15_6_2_M10125.txt` |

**Previous records.** G. Kéri, *Tables for bounds on covering codes*, https://old.sztaki.hu/~keri/codes/
(`6-21_tables.pdf`, last revised 2011). M. Marosi, *New upper and lower bounds on covering codes K_q(n,R)
for alphabets of size 5<=q<=21*, arXiv:2608.19872 v3 (Sep 2026), data at https://github.com/Mapika/coldcase.
Where the table says "Kéri table 2011", Marosi's paper did not improve that cell and Kéri's value still stands.

**How to check.** Run `python3 check_covering.py q n R codes/K{q}_{n}_{R}_M{M}.txt M` (numpy only), or
`verify_all.sh` to run them all. The checker reads the file and counts distinct codewords. It then dilates the
indicator array of Z_q^n R times along every coordinate axis and reports the exact covering radius.
All eleven checks together take a few seconds (largest space about 1e8 points, under 1 GB). The checker shares no code with the search.

**How the codes were found.** Matrix method: take a random r x n matrix H over Z_q and let
S = {He : wt(e) <= R} ⊂ Z_q^r. Simulated annealing finds a small D with D + S = Z_q^r. (For K_10(8,3), H maps onto
Z_2^5 × Z_5^4 instead.) Then C = {x : Hx ∈ D} has covering radius <= R and |C| = |D|·q^n/|group|. For the cells with |D| = 2 or 3
(K_6(9,3), K_6(9,5), K_14(7,2), K_15(6,2), ...), D was found by an exact search over D = {0,d} or
D = {0,d1,d2} for a fixed H. Each file's name gives (q,n,R,M). Programs and logs are in `../work/`.

**Novelty checks (2026-12-08).** I compared against Kéri's tables, Marosi's v3 tables and the coldcase repo.
I also checked later code repositories on q-ary covering codes:
- Patzdorf's machine-checked ledger, https://github.com/thiagopatzdorf/Matematica (`ledger/cells.json`,
  Zenodo 10.5281/zenodo.23085769). For all these cells it lists the published Kéri or Marosi value as the best known.
- nondoli11/covering-code-records (q ∈ {2,4,5,7,8}).
- ramuza0113-sketch/covering-codes-lean4 (prime-power q only; its only q=6 entry is a lower bound).
- chrispbsmolen/covering-codes (q ≤ 3).
- florath/covering-codes-lean (arXiv:2606.09600, which says it has no new records).

I also searched arXiv, the web and GitHub for later q-ary upper bounds. I found nothing below these previous values for any listed cell.

**Withdrawn.** During the session I also found K_7(8,3) ≤ 2058, K_7(9,4) ≤ 1372, K_5(9,3) ≤ 1250,
K_5(9,4) ≤ 250 and K_5(9,5) ≤ 50. These beat Kéri and Marosi but **not** Patzdorf's ledger or nondoli's repo
(1887, 1134, 1250, 248 and 50), so they are not claimed. The codes are kept in `../work/dropped/`.

**Limitations.** A bound published somewhere I did not find cannot be ruled out. The lower bounds are far
below these values, so none of these cells is settled.
