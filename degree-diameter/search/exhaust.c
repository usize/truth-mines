/*
 * exhaust.c: for ONE fixed wiring of the base graph, try shift values exhaustively.
 *
 * Why this exists. A saved near-miss from lift.c has a wiring (which half-edges are
 * paired) and a shift on every pair. Most of those shifts are redundant: relabelling
 * the positions inside one base vertex changes the shifts on its edges without
 * changing the graph. Fix a spanning tree of the base graph and you can make every
 * tree edge's shift 0. What is left are the "free" pairs: (pairs) - (base vertices - 1).
 * For 11 base vertices that is only 6 numbers, each in 0..g-1.
 *
 * So for a given wiring the whole search space is g^6, and multiplying every shift by
 * a unit of Z_g gives the same graph, so the first free shift only needs to run over
 * the divisors of g. That is small enough to try EVERYTHING and get a definite answer:
 * either a wiring has a set of shifts with diameter <= k, or it does not.
 *
 * Modes:
 *   -m M   keep the current shifts, and for every choice of M free pairs try all g^M
 *          values on them (a deep, exact neighbourhood search). M=3 takes seconds.
 *   -full  try all assignments of all free pairs (first one restricted to divisors of g).
 *          -part i/n runs only the i-th of n slices, so n processes can share the work.
 *
 * Usage: exhaust -k DIAM -I state [-m M | -full [-part i/n]] [-O out.state] [-o out.edges]
 * Build: cc -O2 -o bin/exhaust exhaust.c        (add -DWIDE for cycles up to 128)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXB 256
#define MAXD (MAXB * 16)
#ifdef WIDE
typedef unsigned __int128 mask_t;
#define MAXCYCLE 128
static inline int popc(mask_t x) { return __builtin_popcountll((uint64_t)x) + __builtin_popcountll((uint64_t)(x >> 64)); }
#else
typedef uint64_t mask_t;
#define MAXCYCLE 64
static inline int popc(mask_t x) { return __builtin_popcountll(x); }
#endif

static int d, b, g, kdiam, D;
static int mate[MAXD], volt[MAXD];
static mask_t GM;
static int order[MAXB];
static inline mask_t rot(mask_t x, int s) { return s ? (((x << s) | (x >> (g - s))) & GM) : x; }

/* ordered pairs farther apart than k; stops as soon as the count exceeds limit */
static long eval(long limit, long *per_source) {
    long total = 0;
    mask_t R[MAXB], F[MAXB], N[MAXB];
    for (int si = 0; si < b; si++) {
        int src = order[si];
        memset(R, 0, sizeof(mask_t) * (size_t)b); memset(F, 0, sizeof(mask_t) * (size_t)b);
        R[src] = F[src] = 1;
        int reached = 1;
        for (int t = 0; t < kdiam; t++) {
            memset(N, 0, sizeof(mask_t) * (size_t)b);
            for (int i = 0; i < b; i++) {
                mask_t f = F[i]; if (!f) continue;
                const int *m = mate + i * d, *v = volt + i * d;
                for (int q = 0; q < d; q++) N[m[q] / d] |= rot(f, v[q]);
            }
            int any = 0;
            for (int j = 0; j < b; j++) {
                mask_t nw = N[j] & ~R[j]; F[j] = nw;
                if (nw) { R[j] |= nw; any = 1; reached += popc(nw); }
            }
            if (!any) break;
        }
        long u = (long)b * g - reached;
        if (per_source) per_source[src] = u;
        total += u;
        if (total > limit) return total;
    }
    return total;
}
static inline void setv(int a, int s) { volt[a] = s; volt[mate[a]] = (g - s) % g; }

static void write_state(const char *path) {
    FILE *f = fopen(path, "w"); if (!f) { perror(path); return; }
    fprintf(f, "%d %d %d\n", d, b, g);
    for (int a = 0; a < D; a++) fprintf(f, "%d %d\n", mate[a], volt[a]);
    fclose(f);
}
static void write_edges(const char *path) {
    FILE *f = fopen(path, "w"); if (!f) { perror(path); return; }
    for (int a = 0; a < D; a++) {
        int i = a / d, j = mate[a] / d, s = volt[a];
        for (int x = 0; x < g; x++) { long u = (long)i * g + x, v = (long)j * g + (x + s) % g; if (u < v) fprintf(f, "%ld %ld\n", u, v); }
    }
    fclose(f);
}

static int freeA[MAXD], nfree = 0;            /* one dart of each free pair */
static long tested = 0; static clock_t t0;
static const char *out_state = NULL, *out_edges = NULL;
static long best_seen = 1L << 60;

static void found(void) {
    printf("FOUND score 0 after %ld candidates (%.1fs): degree %d base %d cycle %d vertices %d diameter<=%d\n", tested, (double)(clock() - t0) / CLOCKS_PER_SEC, d, b, g, b * g, kdiam);
    if (out_state) write_state(out_state);
    if (out_edges) { write_edges(out_edges); printf("  edge list written to %s (unverified until verify/verify says so)\n", out_edges); }
    fflush(stdout);
    exit(0);
}
/* try every value on the free pairs idx[0..m-1] (recursively); other shifts stay as they are */
static void scan(const int *idx, int m, int depth, const int *first_vals, int n_first) {
    if (depth == m) {
        tested++;
        long sc = eval(best_seen < 2 ? 0 : best_seen - 1, NULL);
        if (sc < best_seen) { best_seen = sc; printf("  new best %ld after %ld candidates (%.1fs)\n", sc, tested, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); if (out_state) write_state(out_state); }
        if (sc == 0) found();
        return;
    }
    int a = freeA[idx[depth]];
    if (depth == 0 && first_vals) { for (int q = 0; q < n_first; q++) { setv(a, first_vals[q]); scan(idx, m, 1, first_vals, n_first); } }
    else for (int s = 0; s < g; s++) { setv(a, s); scan(idx, m, depth + 1, first_vals, n_first); }
}

int main(int argc, char **argv) {
    const char *in = NULL; int m = 3, full = 0, part_i = 0, part_n = 1;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-k")) kdiam = atoi(argv[++i]); else if (!strcmp(argv[i], "-I")) in = argv[++i];
        else if (!strcmp(argv[i], "-m")) m = atoi(argv[++i]); else if (!strcmp(argv[i], "-full")) full = 1;
        else if (!strcmp(argv[i], "-part")) sscanf(argv[++i], "%d/%d", &part_i, &part_n);
        else if (!strcmp(argv[i], "-O")) out_state = argv[++i]; else if (!strcmp(argv[i], "-o")) out_edges = argv[++i];
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    if (!in || kdiam <= 0) { fprintf(stderr, "usage: exhaust -k DIAM -I state [-m M | -full [-part i/n]] [-O out.state] [-o out.edges]\n"); return 2; }
    FILE *f = fopen(in, "r"); if (!f) { perror(in); return 2; }
    if (fscanf(f, "%d %d %d", &d, &b, &g) != 3) return 2;
    D = d * b;
    if (g > MAXCYCLE || b > MAXB) { fprintf(stderr, "shape too large for this build\n"); return 2; }
    for (int a = 0; a < D; a++) if (fscanf(f, "%d %d", &mate[a], &volt[a]) != 2) return 2;
    fclose(f);
    GM = g == MAXCYCLE ? ~(mask_t)0 : ((((mask_t)1) << g) - 1);
    for (int j = 0; j < b; j++) order[j] = j;

    /* spanning tree of the base graph by breadth-first search; phi = relabelling that zeroes tree shifts */
    int phi[MAXB], seen[MAXB], queue[MAXB], qh = 0, qt = 0; static char is_tree[MAXD];
    memset(seen, 0, sizeof seen); memset(is_tree, 0, sizeof is_tree);
    seen[0] = 1; phi[0] = 0; queue[qt++] = 0;
    while (qh < qt) {
        int i = queue[qh++];
        for (int q = 0; q < d; q++) {
            int a = i * d + q, j = mate[a] / d;
            if (!seen[j]) { seen[j] = 1; phi[j] = (phi[i] + volt[a]) % g; is_tree[a] = is_tree[mate[a]] = 1; queue[qt++] = j; }
        }
    }
    if (qt != b) { fprintf(stderr, "base graph is not connected\n"); return 2; }
    for (int a = 0; a < D; a++) if (mate[a] != a) { int i = a / d, j = mate[a] / d; volt[a] = ((volt[a] + phi[i] - phi[j]) % g + g) % g; }
    for (int a = 0; a < D; a++) if (is_tree[a] && volt[a] != 0) { fprintf(stderr, "gauge fixing failed\n"); return 2; }
    for (int a = 0; a < D; a++) if (mate[a] > a && !is_tree[a]) freeA[nfree++] = a;
    long per[MAXB]; long start = eval(1L << 60, per);
    /* worst sources first, so a bad candidate is rejected after one search */
    for (int x = 0; x < b; x++) for (int y = x + 1; y < b; y++) if (per[order[y]] > per[order[x]]) { int t = order[x]; order[x] = order[y]; order[y] = t; }
    printf("loaded %s: degree %d base %d cycle %d, score %ld; %d free pairs after fixing a spanning tree\n", in, d, b, g, start, nfree);
    best_seen = start; t0 = clock();
    if (start == 0) found();

    if (full) {
        /* first free shift: one representative per orbit of the units of Z_g, i.e. the divisors of g (g itself = 0) */
        int reps[MAXCYCLE + 1], nr = 0;
        for (int x = 1; x <= g; x++) if (g % x == 0) reps[nr++] = x % g;
        int idx[64]; for (int i = 0; i < nfree; i++) idx[i] = i;
        int mine[MAXCYCLE + 1], nm = 0;
        /* slices: split on (first representative, second shift) so the parts are even */
        long slice = 0;
        if (nfree < 2) { for (int q = 0; q < nr; q++) if (q % part_n == part_i) mine[nm++] = reps[q]; scan(idx, nfree, 0, mine, nm); }
        else {
            int a0 = freeA[0], a1 = freeA[1];
            for (int q = 0; q < nr; q++) for (int s = 0; s < g; s++, slice++) {
                if (slice % part_n != part_i) continue;
                setv(a0, reps[q]); setv(a1, s);
                scan(idx, nfree, 2, NULL, 0);
            }
        }
        printf("NOTFOUND full search part %d/%d: best score %ld after %ld candidates (%.1fs)\n", part_i, part_n, best_seen, tested, (double)(clock() - t0) / CLOCKS_PER_SEC);
        return 1;
    }
    /* all subsets of m free pairs; restore the starting shifts after each subset */
    if (m > nfree) m = nfree;
    int idx[64], keep[MAXD];
    memcpy(keep, volt, sizeof(int) * (size_t)D);
    for (int i = 0; i < m; i++) idx[i] = i;
    for (;;) {
        scan(idx, m, 0, NULL, 0);
        memcpy(volt, keep, sizeof(int) * (size_t)D);
        int i = m - 1; while (i >= 0 && idx[i] == nfree - m + i) i--;
        if (i < 0) break;
        idx[i]++; for (int j = i + 1; j < m; j++) idx[j] = idx[j - 1] + 1;
    }
    printf("NOTFOUND %d-subset search: best score %ld after %ld candidates (%.1fs)\n", m, best_seen, tested, (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 1;
}
