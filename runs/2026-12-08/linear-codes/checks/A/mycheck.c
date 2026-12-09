/*
 * mycheck.c -- independent checker for linear codes over GF(3), GF(4), GF(5).
 *
 * Written from the definition only:
 *   - a linear [n,k,d]_q code is the row space of a k x n matrix of rank k over GF(q);
 *   - its minimum distance is the least Hamming weight (number of nonzero coordinates)
 *     of a nonzero codeword.
 *
 * File format (as described in CLAIM.md): comment lines beginning '#', then
 * "q n k d", then k rows of n entries in 0..q-1.  For q = 3, 5: residues mod q.
 * For q = 4: 0,1,2,3 mean 0,1,w,w+1 with w^2 = w+1.
 *
 * Method: plain exhaustive enumeration.  Every nonzero codeword is a scalar multiple of
 * exactly one codeword whose first nonzero message coefficient is 1; weights are invariant
 * under nonzero scalars.  For each leading index i the (q^(k-1-i)) messages
 * (0,..,0,1,m_{i+1},..,m_{k-1}) are visited in "modular q-ary Gray code" order, in which
 * successive messages differ by adding one field element to one message digit, so one
 * row operation per codeword.  Codewords are stored one byte per coordinate.  The whole
 * weight histogram is recorded (not only the minimum).
 *
 * Output per file: rank, number of codewords visited, the exact minimum weight, the number
 * of minimum weight codewords, PASS/FAIL, and (with -w) the whole weight distribution.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>

#define MAXN 512
#define MAXK 40

static int q, n, k, dclaim;
static uint8_t G[MAXK][MAXN];
static uint8_t ADD[8][8], MUL[8][8], INV[8];

static void build_field(void)
{
    if (q == 3 || q == 5) {
        for (int a = 0; a < q; a++)
            for (int b = 0; b < q; b++) {
                ADD[a][b] = (a + b) % q;
                MUL[a][b] = (a * b) % q;
            }
    } else if (q == 4) {
        /* elements b0 + b1*w, encoded as b0 + 2*b1 ; w^2 = w + 1 */
        for (int a = 0; a < 4; a++)
            for (int b = 0; b < 4; b++) {
                ADD[a][b] = a ^ b;
                int a0 = a & 1, a1 = a >> 1, b0 = b & 1, b1 = b >> 1;
                /* (a0 + a1 w)(b0 + b1 w) = a0b0 + (a0b1+a1b0) w + a1b1 (w+1) */
                int c0 = (a0 & b0) ^ (a1 & b1);
                int c1 = (a0 & b1) ^ (a1 & b0) ^ (a1 & b1);
                MUL[a][b] = c0 | (c1 << 1);
            }
    } else {
        fprintf(stderr, "unsupported q=%d\n", q);
        exit(2);
    }
    for (int a = 1; a < q; a++)
        for (int b = 1; b < q; b++)
            if (MUL[a][b] == 1) INV[a] = b;
    /* sanity: field axioms on the tables */
    for (int a = 0; a < q; a++)
        for (int b = 0; b < q; b++) {
            if (ADD[a][b] != ADD[b][a] || MUL[a][b] != MUL[b][a]) { fprintf(stderr, "field table error\n"); exit(2); }
            for (int c = 0; c < q; c++) {
                if (MUL[a][ADD[b][c]] != ADD[MUL[a][b]][MUL[a][c]]) { fprintf(stderr, "distributivity error\n"); exit(2); }
                if (ADD[a][ADD[b][c]] != ADD[ADD[a][b]][c]) { fprintf(stderr, "assoc error\n"); exit(2); }
                if (MUL[a][MUL[b][c]] != MUL[MUL[a][b]][c]) { fprintf(stderr, "assoc error\n"); exit(2); }
            }
        }
    for (int a = 1; a < q; a++)
        if (MUL[a][INV[a]] != 1) { fprintf(stderr, "inverse error\n"); exit(2); }
}

/* read file; returns 0 on success */
static int read_code(const char *fn)
{
    FILE *f = fopen(fn, "r");
    if (!f) { perror(fn); return 1; }
    static char line[1 << 16];
    int have_hdr = 0, row = 0;
    while (fgets(line, sizeof line, f)) {
        char *p = line;
        while (*p && isspace((unsigned char)*p)) p++;
        if (*p == '#' || *p == 0) continue;
        if (!have_hdr) {
            char extra;
            if (sscanf(p, "%d %d %d %d %c", &q, &n, &k, &dclaim, &extra) != 4) { fprintf(stderr, "%s: bad header\n", fn); fclose(f); return 1; }
            if (n < 1 || n > MAXN - 32 || k < 1 || k > MAXK || k > n) { fprintf(stderr, "%s: bad n/k\n", fn); fclose(f); return 1; }
            if (q != 3 && q != 4 && q != 5) { fprintf(stderr, "%s: bad q\n", fn); fclose(f); return 1; }
            have_hdr = 1;
            continue;
        }
        if (row >= k) { fprintf(stderr, "%s: too many rows\n", fn); fclose(f); return 1; }
        int col = 0;
        while (*p) {
            while (*p && isspace((unsigned char)*p)) p++;
            if (!*p) break;
            if (!isdigit((unsigned char)*p)) { fprintf(stderr, "%s: bad character '%c' in row %d\n", fn, *p, row); fclose(f); return 1; }
            long v = strtol(p, &p, 10);
            if (v < 0 || v >= q) { fprintf(stderr, "%s: entry %ld out of range in row %d\n", fn, v, row); fclose(f); return 1; }
            if (col >= n) { fprintf(stderr, "%s: row %d too long\n", fn, row); fclose(f); return 1; }
            G[row][col++] = (uint8_t)v;
        }
        if (col != n) { fprintf(stderr, "%s: row %d has %d entries, expected %d\n", fn, row, col, n); fclose(f); return 1; }
        row++;
    }
    fclose(f);
    if (!have_hdr || row != k) { fprintf(stderr, "%s: expected %d rows, got %d\n", fn, k, row); return 1; }
    return 0;
}

static int rank_of(void)
{
    static uint8_t M[MAXK][MAXN];
    memcpy(M, G, sizeof M);
    int r = 0;
    for (int c = 0; c < n && r < k; c++) {
        int p = -1;
        for (int i = r; i < k; i++) if (M[i][c]) { p = i; break; }
        if (p < 0) continue;
        if (p != r) { uint8_t t[MAXN]; memcpy(t, M[p], n); memcpy(M[p], M[r], n); memcpy(M[r], t, n); }
        uint8_t iv = INV[M[r][c]];
        for (int j = 0; j < n; j++) M[r][j] = MUL[iv][M[r][j]];
        for (int i = 0; i < k; i++) {
            if (i == r || !M[i][c]) continue;
            uint8_t fct = M[i][c];
            /* row_i -= fct*row_r  : add (-fct)*row_r ; -x is the y with ADD[x][y]==0 */
            uint8_t neg = 0;
            for (int y = 0; y < q; y++) if (ADD[fct][y] == 0) neg = y;
            for (int j = 0; j < n; j++) M[i][j] = ADD[M[i][j]][MUL[neg][M[r][j]]];
        }
        r++;
    }
    return r;
}

int main(int argc, char **argv)
{
    int showdist = 0, allok = 1, nfiles = 0;
    for (int ai = 1; ai < argc; ai++) {
        if (!strcmp(argv[ai], "-w")) { showdist = 1; continue; }
        const char *fn = argv[ai];
        nfiles++;
        memset(G, 0, sizeof G);
        if (read_code(fn)) { printf("%s : FAIL (unreadable / malformed)\n", fn); allok = 0; continue; }
        build_field();
        int rk = rank_of();

        int np = (n + 31) & ~31;                 /* padded length (padding stays zero) */
        static uint8_t R[MAXK][MAXN] __attribute__((aligned(64)));   /* rows */
        static uint8_t RW[MAXK][MAXN] __attribute__((aligned(64)));  /* w*rows (q=4) */
        memset(R, 0, sizeof R); memset(RW, 0, sizeof RW);
        for (int i = 0; i < k; i++)
            for (int j = 0; j < n; j++) { R[i][j] = G[i][j]; if (q == 4) RW[i][j] = MUL[2][G[i][j]]; }

        static uint64_t hist[MAXN + 1];
        memset(hist, 0, sizeof hist);
        uint64_t visited = 0;
        uint8_t cur[MAXN] __attribute__((aligned(64)));
        uint8_t par[MAXK];
        const uint8_t qq = (uint8_t)q;

        for (int lead = 0; lead < k; lead++) {
            memset(cur, 0, sizeof cur);
            memcpy(cur, R[lead], np);
            int m = k - 1 - lead;                /* free digits: rows lead+1 .. k-1 */
            memset(par, 0, sizeof par);
            /* number of messages = q^m */
            uint64_t total = 1;
            for (int i = 0; i < m; i++) total *= (uint64_t)q;
            {
                int w = 0;
                for (int j = 0; j < np; j++) w += (cur[j] != 0);
                hist[w]++; visited++;
            }
            for (uint64_t c = 1; c < total; c++) {
                /* digit to change = q-adic valuation of c */
                int j = 0; uint64_t t = c;
                while (t % (uint64_t)q == 0) { t /= (uint64_t)q; j++; }
                const uint8_t *row;
                int w = 0;
                if (q == 4) {
                    /* digit cycles 0 -> 1 -> 1+w -> w -> 0 : add 1, w, 1, w times the row */
                    row = par[j] ? RW[lead + 1 + j] : R[lead + 1 + j];
                    par[j] ^= 1;
                    for (int x = 0; x < np; x++) {
                        uint8_t s = cur[x] ^ row[x];
                        cur[x] = s;
                        w += (s != 0);
                    }
                } else {
                    row = R[lead + 1 + j];
                    for (int x = 0; x < np; x++) {
                        uint8_t s = cur[x] + row[x];
                        s = (s >= qq) ? (uint8_t)(s - qq) : s;
                        cur[x] = s;
                        w += (s != 0);
                    }
                }
                hist[w]++; visited++;
            }
        }
        /* expected count (q^k-1)/(q-1) */
        uint64_t expect = 0, pw = 1;
        for (int i = 0; i < k; i++) { expect += pw; pw *= (uint64_t)q; }
        int minw = -1;
        for (int w = 1; w <= n; w++) if (hist[w]) { minw = w; break; }
        int ok = (rk == k) && (hist[0] == 0) && (visited == expect) && (minw >= dclaim);
        printf("%s : q=%d n=%d k=%d claimed_d=%d rank=%d visited=%llu (expected %llu) zero_words=%llu min_weight=%d num_min_words=%llu : %s%s\n",
               fn, q, n, k, dclaim, rk, (unsigned long long)visited, (unsigned long long)expect,
               (unsigned long long)hist[0], minw, (unsigned long long)(hist[minw > 0 ? minw : 0] * (uint64_t)(q - 1)),
               ok ? "PASS" : "FAIL", (ok && minw > dclaim) ? " (min weight exceeds claim)" : "");
        if (showdist) {
            printf("  WD %s :", fn);
            for (int w = 0; w <= n; w++) if (hist[w]) printf(" %d:%llu", w, (unsigned long long)(hist[w] * (uint64_t)(q - 1)));
            printf("\n");
        }
        fflush(stdout);
        if (!ok) allok = 0;
    }
    if (nfiles) printf("%s\n", allok ? "ALL PASS" : "SOME FAIL");
    return allok ? 0 : 1;
}
