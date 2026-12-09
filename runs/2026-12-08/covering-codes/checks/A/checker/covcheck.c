/* Independent checker for q-ary covering codes.
 * Definition (Cohen, Honkala, Litsyn, Lobstein, "Covering Codes", 1997; Keri's tables):
 *   A code C subset Z_q^n has covering radius R(C) = max_{x in Z_q^n} min_{c in C} d_H(x,c).
 *   K_q(n,R) = min |C| over codes with R(C) <= R.
 * This program reads a file with one codeword per line, each symbol one character
 * 0-9, a-z (value 10..35), checks: line length == n, each symbol < q, counts DISTINCT words,
 * then computes the exact Hamming distance from every word of Z_q^n to the code by
 * two different methods and reports the covering radius.
 *
 * Method A (distance transform): D[x]=0 if x in C else INF; for each coordinate i,
 *   D[x] <- min(D[x], 1 + min_{y ~ x differing only in coord i} D[y]).
 *   After all n coordinates D[x] = d_H(x,C) exactly (Hamming metric is a sum of
 *   discrete metrics, min-plus convolution of separable kernels).
 * Method B (ball marking): for every codeword c enumerate every word within distance <= R
 *   explicitly and set a bit; then count unset words. Totally different code path.
 *
 * usage: covcheck q n R file [expectedM]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int q, n, R;
static uint64_t N;
static uint64_t pw[64];
static unsigned char *mark;
static uint64_t marks = 0;

static int symval(int ch) {
    if (ch >= '0' && ch <= '9') return ch - '0';
    if (ch >= 'a' && ch <= 'z') return ch - 'a' + 10;
    if (ch >= 'A' && ch <= 'Z') return ch - 'A' + 10;
    return -1;
}

/* enumerate all words at distance exactly <= rem more changes, positions >= start */
static void ball(uint64_t idx, const int *w, int start, int rem) {
    mark[idx] = 1; marks++;
    if (rem == 0) return;
    for (int i = start; i < n; i++) {
        uint64_t base = idx - (uint64_t)w[i] * pw[i];
        for (int v = 0; v < q; v++) {
            if (v == w[i]) continue;
            ball(base + (uint64_t)v * pw[i], w, i + 1, rem - 1);
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: covcheck q n R file [M]\n"); return 2; }
    q = atoi(argv[1]); n = atoi(argv[2]); R = atoi(argv[3]);
    long expM = argc > 5 ? atol(argv[5]) : -1;
    if (q < 2 || q > 36 || n < 1 || n > 30) { fprintf(stderr, "bad params\n"); return 2; }
    pw[0] = 1; for (int i = 1; i <= n; i++) pw[i] = pw[i-1] * (uint64_t)q;
    N = pw[n];
    FILE *f = fopen(argv[4], "r");
    if (!f) { perror("open"); return 2; }
    unsigned char *D = malloc(N);
    mark = calloc(N, 1);
    if (!D || !mark) { fprintf(stderr, "oom\n"); return 2; }
    memset(D, 255, N);
    char line[4096];
    long lines = 0, distinct = 0, bad = 0;
    int cap = 1 << 20, cnt = 0;
    int *words = malloc(sizeof(int) * (size_t)cap * n);
    uint64_t *idxs = malloc(sizeof(uint64_t) * cap);
    while (fgets(line, sizeof line, f)) {
        size_t L = strlen(line);
        while (L > 0 && (line[L-1] == '\n' || line[L-1] == '\r' || line[L-1] == ' ')) line[--L] = 0;
        if (L == 0) continue;
        lines++;
        if ((int)L != n) { bad++; fprintf(stderr, "line %ld: length %zu != n\n", lines, L); continue; }
        uint64_t idx = 0; int ok = 1; int w[64];
        for (int i = 0; i < n; i++) {
            int v = symval((unsigned char)line[i]);
            if (v < 0 || v >= q) { ok = 0; break; }
            w[i] = v; idx += (uint64_t)v * pw[i];
        }
        if (!ok) { bad++; fprintf(stderr, "line %ld: bad symbol\n", lines); continue; }
        if (D[idx] != 0) {
            D[idx] = 0;
            if (cnt >= cap) { fprintf(stderr, "too many words\n"); return 2; }
            memcpy(words + (size_t)cnt * n, w, sizeof(int) * n);
            idxs[cnt] = idx; cnt++; distinct++;
        }
    }
    fclose(f);
    printf("q=%d n=%d R=%d file=%s\n", q, n, R, argv[4]);
    printf("lines=%ld bad_lines=%ld distinct_codewords=%ld space=%llu\n", lines, bad, distinct, (unsigned long long)N);

    /* Method A */
    unsigned char *tmp = malloc(q);
    for (int i = 0; i < n; i++) {
        uint64_t st = pw[i], blk = pw[i+1];
        for (uint64_t hi = 0; hi < N; hi += blk) {
            for (uint64_t lo = 0; lo < st; lo++) {
                uint64_t b = hi + lo;
                /* min and second-min along the line */
                unsigned m1 = 255, m2 = 255; int a1 = -1;
                for (int v = 0; v < q; v++) {
                    unsigned d = D[b + (uint64_t)v * st];
                    if (d < m1) { m2 = m1; m1 = d; a1 = v; }
                    else if (d < m2) m2 = d;
                }
                if (m1 == 255) continue;
                for (int v = 0; v < q; v++) {
                    unsigned other = (v == a1) ? m2 : m1;
                    unsigned d = D[b + (uint64_t)v * st];
                    if (other != 255 && other + 1 < d) D[b + (uint64_t)v * st] = (unsigned char)(other + 1);
                }
            }
        }
    }
    free(tmp);
    uint64_t hist[66]; memset(hist, 0, sizeof hist);
    int maxd = 0; uint64_t inf = 0;
    for (uint64_t x = 0; x < N; x++) {
        if (D[x] == 255) { inf++; continue; }
        if (D[x] > maxd) maxd = D[x];
        hist[D[x]]++;
    }
    printf("METHOD_A distance distribution:");
    for (int d = 0; d <= maxd; d++) printf(" d%d=%llu", d, (unsigned long long)hist[d]);
    printf(" unreachable=%llu\n", (unsigned long long)inf);
    printf("METHOD_A exact covering radius = %d\n", inf ? 999 : maxd);

    /* Method B */
    for (int c = 0; c < cnt; c++) ball(idxs[c], words + (size_t)c * n, 0, R);
    uint64_t unc = 0, firstunc = 0, mismatch = 0;
    for (uint64_t x = 0; x < N; x++) {
        if (!mark[x]) { if (!unc) firstunc = x; unc++; }
        if ((mark[x] != 0) != (D[x] <= R)) mismatch++;
    }
    printf("METHOD_B ball marks=%llu uncovered_words=%llu A/B_mismatches=%llu\n",
           (unsigned long long)marks, (unsigned long long)unc, (unsigned long long)mismatch);
    if (unc) {
        printf("first uncovered word: ");
        for (int i = 0; i < n; i++) { int v = (int)((firstunc / pw[i]) % q); putchar(v < 10 ? '0' + v : 'a' + v - 10); }
        printf("\n");
    }
    int ok = (bad == 0) && (inf == 0) && (maxd <= R) && (unc == 0) && (mismatch == 0);
    if (expM >= 0 && distinct > expM) ok = 0;
    printf("RESULT: %s  K_%d(%d,%d) <= %ld %s\n", ok ? "PASS" : "FAIL", q, n, R, distinct,
           (expM >= 0) ? (distinct == expM ? "(matches expected M)" : "(DIFFERS from expected M)") : "");
    return ok ? 0 : 1;
}
