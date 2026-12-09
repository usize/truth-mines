/* Independent covering-radius checker for q-ary codes.
 *
 * Definition used (Cohen, Honkala, Litsyn, Lobstein, "Covering Codes", 1997, ch.1;
 * Keri's tables): a code C is a subset of Z_q^n (words of length n over an
 * alphabet of q symbols).  Its covering radius is
 *     R(C) = max over x in Z_q^n of  min over c in C of d_H(x,c),
 * d_H = Hamming distance.  K_q(n,R) is the least |C| with R(C) <= R.
 * So a file of M distinct words of length n over {0..q-1} with R(C) <= R
 * proves K_q(n,R) <= M.
 *
 * Method A (exact, whole space): Hamming distance transform.  dist[x] = 0 for
 * x in C, "infinity" otherwise; then for each coordinate i in turn replace
 * dist on every axis-parallel line {x : x_j fixed for j != i} by
 * min(dist[x], 1 + min of dist over the line).  After coordinate i is
 * processed, dist[x] = min over c of (#{j<=i: x_j != c_j}) subject to c agreeing with x
 * on the unprocessed coordinates (infinity if none), hence after all n
 * coordinates dist[x] = min_c d_H(x,c) exactly.
 *
 * Method B (brute force, independent of A): for given points x (all points if
 * the space is small, otherwise random sample) compute min_c d_H(x,c) by
 * direct comparison with every codeword, and compare with Method A.
 *
 * usage: covcheck q n R file [brute_samples]   (brute_samples: 0 = none, -1 = all points)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int dig(int ch) {
    if (ch >= '0' && ch <= '9') return ch - '0';
    if (ch >= 'a' && ch <= 'z') return ch - 'a' + 10;
    if (ch >= 'A' && ch <= 'Z') return ch - 'A' + 10;
    return -1;
}
static uint64_t rng_s = 88172645463325252ULL;
static uint64_t rng(void) { rng_s ^= rng_s << 13; rng_s ^= rng_s >> 7; rng_s ^= rng_s << 17; return rng_s; }

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: covcheck q n R file [brute_samples]\n"); return 2; }
    int q = atoi(argv[1]), n = atoi(argv[2]), R = atoi(argv[3]);
    long long brute = argc > 5 ? atoll(argv[5]) : 0;
    if (q < 2 || q > 36 || n < 1 || n > 20) { fprintf(stderr, "bad q/n\n"); return 2; }
    uint64_t N = 1;
    for (int i = 0; i < n; i++) { N *= (uint64_t)q; if (N > (1ULL << 33)) { fprintf(stderr, "space too big\n"); return 2; } }
    FILE *f = fopen(argv[4], "r");
    if (!f) { perror("open"); return 2; }
    uint8_t *dist = malloc(N);
    if (!dist) { fprintf(stderr, "malloc\n"); return 2; }
    const uint8_t INF = 200;
    memset(dist, INF, N);
    size_t cap = 1024, M = 0, lines = 0, dup = 0;
    uint8_t *words = malloc(cap * n);
    char buf[1024];
    while (fgets(buf, sizeof buf, f)) {
        size_t L = strlen(buf);
        while (L && (buf[L-1] == '\n' || buf[L-1] == '\r' || buf[L-1] == ' ' || buf[L-1] == '\t')) buf[--L] = 0;
        if (L == 0) continue;
        lines++;
        if ((int)L != n) { printf("FORMAT ERROR: line %zu has length %zu, expected %d\n", lines, L, n); return 3; }
        uint64_t idx = 0;
        if (M == cap) { cap *= 2; words = realloc(words, cap * n); }
        for (int i = 0; i < n; i++) {
            int d = dig((unsigned char)buf[i]);
            if (d < 0 || d >= q) { printf("FORMAT ERROR: line %zu symbol '%c' not in alphabet of size %d\n", lines, buf[i], q); return 3; }
            idx = idx * q + d;
            words[M * n + i] = (uint8_t)d;
        }
        if (dist[idx] == 0) { dup++; continue; }
        dist[idx] = 0; M++;
    }
    fclose(f);
    printf("q=%d n=%d R_claimed=%d space=%llu\n", q, n, R, (unsigned long long)N);
    printf("lines=%zu distinct_codewords=%zu duplicates=%zu\n", lines, M, dup);
    /* Method A */
    uint64_t stride = 1;
    for (int i = 0; i < n; i++) {
        uint64_t block = stride * q;
        for (uint64_t base = 0; base < N; base += block) {
            for (uint64_t off = 0; off < stride; off++) {
                uint8_t *p = dist + base + off;
                uint8_t m = INF;
                for (int a = 0; a < q; a++) { uint8_t v = p[(uint64_t)a * stride]; if (v < m) m = v; }
                uint8_t m1 = (uint8_t)(m + 1);
                for (int a = 0; a < q; a++) { if (p[(uint64_t)a * stride] > m1) p[(uint64_t)a * stride] = m1; }
            }
        }
        stride = block;
    }
    uint64_t hist[256]; memset(hist, 0, sizeof hist);
    for (uint64_t x = 0; x < N; x++) hist[dist[x]]++;
    int rad = 0;
    for (int d = 0; d < 256; d++) if (hist[d]) rad = d;
    printf("distance histogram (methodA):");
    for (int d = 0; d <= rad; d++) printf(" d%d:%llu", d, (unsigned long long)hist[d]);
    printf("\n");
    printf("covering_radius=%d\n", rad);
    /* Method B */
    int bad = 0;
    if (brute != 0) {
        uint64_t cnt = (brute < 0 || (uint64_t)brute >= N) ? N : (uint64_t)brute;
        int all = (cnt == N);
        uint8_t x[32];
        int maxb = 0;
        for (uint64_t t = 0; t < cnt; t++) {
            uint64_t idx = all ? t : rng() % N;
            uint64_t r = idx;
            for (int i = n - 1; i >= 0; i--) { x[i] = r % q; r /= q; }
            int best = n + 1;
            for (size_t c = 0; c < M; c++) {
                const uint8_t *w = words + c * n;
                int d = 0;
                for (int i = 0; i < n; i++) d += (w[i] != x[i]);
                if (d < best) best = d;
            }
            if (best != dist[idx]) { bad++; if (bad < 5) printf("MISMATCH at idx %llu: brute %d vs transform %d\n", (unsigned long long)idx, best, dist[idx]); }
            if (best > maxb) maxb = best;
        }
        printf("methodB: %s %llu points brute-forced, max distance seen=%d, mismatches with methodA=%d\n",
               all ? "ALL" : "random", (unsigned long long)cnt, maxb, bad);
    }
    int ok = (rad <= R) && bad == 0;
    printf("RESULT: %s  (K_%d(%d,%d) <= %zu %s)\n", ok ? "PASS" : "FAIL", q, n, R, M, ok ? "proved by this file" : "NOT proved by this file");
    return ok ? 0 : 1;
}
