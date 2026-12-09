/* puncture_test.c -- can a given [n,k,d] code over a prime field GF(q) be punctured at s coordinates
 * so that the minimum distance drops by fewer than s?   (used for: Vivas [98,12,60]_5 -> [94,12,57]_5 ?)
 * The punctured code at a set S has distance >= d-s+1 iff no codeword of weight exactly d+j (j=0..) loses
 * enough; for the question "d - s + 1" it suffices that no minimum-weight word is nonzero on all of S
 * (words of weight >= d+1 lose at most s, leaving >= d-s+1).
 * So: list supports of all minimum-weight words (up to scalars), then count s-subsets S (s = 4) that are
 * NOT contained in any support.
 * usage: puncture_test file   (file format as mycheck; prime q only; target weight = d in header) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 256
#define MAXK 24
static int q, n, k, d;
static uint8_t G[MAXK][MAXN];
static uint8_t (*sup)[MAXN]; static long nsup = 0, capsup = 0;
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r"); char line[65536]; int have = 0, row = 0;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '#') continue;
        if (!have) { sscanf(line, "%d %d %d %d", &q, &n, &k, &d); have = 1; continue; }
        char *p = line; int col = 0, used, v;
        while (sscanf(p, "%d%n", &v, &used) == 1) { G[row][col++] = (uint8_t)v; p += used; }
        if (col == n) row++;
    }
    if (row != k || (q != 3 && q != 5)) { printf("bad input\n"); return 2; }
    uint8_t cur[MAXN]; long nmin = 0;
    for (int lead = 0; lead < k; lead++) {
        memcpy(cur, G[lead], n);
        int m = k - 1 - lead; uint64_t total = 1; for (int i = 0; i < m; i++) total *= q;
        for (uint64_t c = 0; c < total; c++) {
            if (c) { int j = 0; uint64_t t = c; while (t % q == 0) { t /= q; j++; }
                const uint8_t *r = G[lead + 1 + j];
                for (int x = 0; x < n; x++) { uint8_t s = cur[x] + r[x]; cur[x] = s >= q ? s - q : s; } }
            int w = 0; for (int x = 0; x < n; x++) w += cur[x] != 0;
            if (w < d) { printf("word of weight %d < d found\n", w); return 1; }
            if (w == d) {
                if (nsup == capsup) { capsup = capsup ? 2 * capsup : 1024; sup = realloc(sup, capsup * MAXN); }
                for (int x = 0; x < n; x++) sup[nsup][x] = cur[x] != 0;
                nsup++; nmin++;
            }
        }
    }
    printf("%s: minimum-weight (%d) words up to scalars: %ld (x%d = %ld)\n", argv[1], d, nmin, q - 1, nmin * (q - 1));
    /* count 4-subsets not inside any support */
    long tot = 0, free4 = 0; int ex[4] = {-1, -1, -1, -1};
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) for (int e = c + 1; e < n; e++) {
        tot++; int covered = 0;
        for (long i = 0; i < nsup; i++) if (sup[i][a] && sup[i][b] && sup[i][c] && sup[i][e]) { covered = 1; break; }
        if (!covered) { if (!free4) { ex[0] = a; ex[1] = b; ex[2] = c; ex[3] = e; } free4++; }
    }
    printf("4-subsets of coordinates: %ld; those not contained in the support of any minimum-weight word: %ld\n", tot, free4);
    if (free4) printf("  => puncturing at e.g. {%d,%d,%d,%d} (0-based) gives an [%d,%d,>=%d] code\n", ex[0], ex[1], ex[2], ex[3], n - 4, k, d - 3);
    else printf("  => every 4-fold puncturing of this code has minimum distance exactly %d: an [%d,%d,%d] code is NOT obtained by puncturing it\n", d - 4, n - 4, k, d - 3);
    return 0;
}
