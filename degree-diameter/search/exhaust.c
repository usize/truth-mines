/*
 * exhaust.c: for ONE fixed wiring of the base graph, try the labels exhaustively.
 *
 * Why this exists. A saved near-miss from lift.c has a wiring (which half-edges are
 * paired) and a label on every pair (a shift on a cycle, or in general a group element).
 * Most of those labels are redundant: relabelling the positions inside one base vertex
 * changes the labels on its edges without changing the graph. Fix a spanning tree of
 * the base graph and every tree edge's label can be made the identity. What is left are
 * the "free" pairs: (pairs) - (base vertices - 1). For 11 base vertices that is 6 labels.
 *
 * So for a given wiring the whole search space is g^6, and a symmetry of the group
 * (multiplying by a unit on a cycle; conjugating in general) gives the same graph, so
 * the first free label only needs one representative per symmetry class. That is small
 * enough to try EVERYTHING and get a definite answer: either this wiring has labels
 * with diameter <= k, or it does not.
 *
 * Modes:
 *   -m M   keep the current labels, and for every choice of M free pairs try all values
 *          on them (a deep, exact neighbourhood search). M=3 takes seconds.
 *   -full  try all assignments of all free pairs.
 *          -part i/n runs only the i-th of n slices, so n processes can share the work.
 *
 * Usage: exhaust -k DIAM -I state [-G group] [-m M | -full [-part i/n]] [-O out.state] [-o out.edges]
 * Build: cc -O2 -o bin/exhaust exhaust.c          cyclic, cycle <= 64
 *        add -DWIDE for 128-bit words; add -DGEN (and pass -G) for any group lift.c -DGEN knows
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
static uint64_t rs_dummy;
static inline int rint_(int n) { rs_dummy = rs_dummy * 6364136223846793005ull + 1442695040888963407ull; return (int)((rs_dummy >> 33) % (uint64_t)n); }

#ifdef GEN
#define MAXG MAXCYCLE
static uint16_t MULT[MAXG][MAXG], INVT[MAXG];
static int INVOL[MAXG], n_invol = 0;
static mask_t *TAB; static int n_bytes;
static inline mask_t rot(mask_t x, int s) {
    if (!s) return x;
    const mask_t *t = TAB + (size_t)s * (size_t)n_bytes * 256;
    mask_t r = 0;
    for (int p = 0; p < n_bytes; p++) r |= t[p * 256 + (int)((uint8_t)(x >> (8 * p)))];
    return r;
}
static inline int ginv(int s) { return INVT[s]; }
static inline int gmul(int e, int s) { return MULT[e][s]; }
/* Build a group's multiplication table from a short description:
     cyc:n            cyclic                       dih:n   dihedral, order 2n
     meta:n,m,a       Z_n x| Z_m, (u,v)(u2,v2) = (u+u2, v*a^u2 + v2), needs a^m = 1 mod n
     dic:n            dicyclic, order 4n (n=2 is the quaternion group)
     sl2:p            2x2 matrices of determinant 1 over the integers mod p (p prime)
     A*B              direct product of two descriptions
   Element 0 is always the identity. */
static int build_one(const char *spec, uint16_t (*M)[MAXG]) {
    int n = 0, m = 0, a = 0;
    if (sscanf(spec, "cyc:%d", &n) == 1) { for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) M[x][y] = (uint16_t)((x + y) % n); return n; }
    if (sscanf(spec, "dih:%d", &n) == 1) {
        for (int e = 0; e < 2 * n; e++) for (int t = 0; t < 2 * n; t++) {
            int r;
            if (e < n) r = t < n ? (e + t) % n : n + (e + t - n) % n;
            else { int p = e - n; r = t < n ? n + ((p - t) % n + n) % n : ((p - (t - n)) % n + n) % n; }
            M[e][t] = (uint16_t)r;
        }
        return 2 * n;
    }
    if (sscanf(spec, "meta:%d,%d,%d", &n, &m, &a) == 3) {
        long t = 1; int apow[MAXG]; for (int i = 0; i < m; i++) { apow[i] = (int)t; t = t * a % n; }
        if (t != 1 % n) { fprintf(stderr, "meta:%d,%d,%d is not a group\n", n, m, a); exit(2); }
        for (int x = 0; x < n * m; x++) for (int y = 0; y < n * m; y++) {
            int u = x / n, v = x % n, u2 = y / n, v2 = y % n;
            M[x][y] = (uint16_t)(((u + u2) % m) * n + (int)(((long)v * apow[u2] + v2) % n));
        }
        return n * m;
    }
    if (sscanf(spec, "dic:%d", &n) == 1) {
        int N2 = 2 * n;
        for (int x = 0; x < 4 * n; x++) for (int y = 0; y < 4 * n; y++) {
            int i = x % N2, bx = x / N2, j = y % N2, by = y / N2, r;
            if (!bx && !by) r = (i + j) % N2;
            else if (!bx && by) r = N2 + (i + j) % N2;
            else if (bx && !by) r = N2 + ((i - j) % N2 + N2) % N2;
            else r = ((i - j + n) % N2 + N2) % N2;
            M[x][y] = (uint16_t)r;
        }
        return 4 * n;
    }
    if (sscanf(spec, "sl2:%d", &n) == 1) {
        int el[MAXG][4], cnt = 0, pp = n;
        el[cnt][0] = 1; el[cnt][1] = 0; el[cnt][2] = 0; el[cnt][3] = 1; cnt++;
        for (int A = 0; A < pp; A++) for (int B = 0; B < pp; B++) for (int C = 0; C < pp; C++) for (int Dd = 0; Dd < pp; Dd++) {
            if (((A * Dd - B * C) % pp + pp) % pp != 1) continue;
            if (A == 1 && B == 0 && C == 0 && Dd == 1) continue;
            if (cnt >= MAXG) { fprintf(stderr, "sl2:%d is too large for this build\n", pp); exit(2); }
            el[cnt][0] = A; el[cnt][1] = B; el[cnt][2] = C; el[cnt][3] = Dd; cnt++;
        }
        for (int x = 0; x < cnt; x++) for (int y = 0; y < cnt; y++) {
            int r0 = (el[x][0] * el[y][0] + el[x][1] * el[y][2]) % pp, r1 = (el[x][0] * el[y][1] + el[x][1] * el[y][3]) % pp;
            int r2 = (el[x][2] * el[y][0] + el[x][3] * el[y][2]) % pp, r3 = (el[x][2] * el[y][1] + el[x][3] * el[y][3]) % pp;
            int z = -1; for (int w = 0; w < cnt; w++) if (el[w][0] == r0 && el[w][1] == r1 && el[w][2] == r2 && el[w][3] == r3) { z = w; break; }
            M[x][y] = (uint16_t)z;
        }
        return cnt;
    }
    fprintf(stderr, "unknown group description %s\n", spec); exit(2);
}
static void build_group(const char *spec) {
    char buf[256]; strncpy(buf, spec, 255); buf[255] = 0;
    char *star = strchr(buf, '*');
    if (star) {
        *star = 0;
        static uint16_t M1[MAXG][MAXG], M2[MAXG][MAXG];
        int g1 = build_one(buf, M1), g2 = build_one(star + 1, M2);
        if (g1 * g2 > MAXG) { fprintf(stderr, "group too large for this build\n"); exit(2); }
        g = g1 * g2;
        for (int x = 0; x < g; x++) for (int y = 0; y < g; y++) MULT[x][y] = (uint16_t)(M1[x / g2][y / g2] * g2 + M2[x % g2][y % g2]);
    } else g = build_one(buf, MULT);
    for (int x = 0; x < g; x++) if (MULT[0][x] != x || MULT[x][0] != x) { fprintf(stderr, "element 0 is not the identity\n"); exit(2); }
    for (int x = 0; x < g; x++) { int f = -1; for (int y = 0; y < g; y++) if (MULT[x][y] == 0) { f = y; break; } if (f < 0) { fprintf(stderr, "no inverse\n"); exit(2); } INVT[x] = (uint16_t)f; }
    for (int x = 0; x < g; x++) for (int y = 0; y < g; y++) for (int z = 0; z < g; z += 1 + g / 17) if (MULT[MULT[x][y]][z] != MULT[x][MULT[y][z]]) { fprintf(stderr, "not associative\n"); exit(2); }
    n_invol = 0; for (int x = 1; x < g; x++) if (MULT[x][x] == 0) INVOL[n_invol++] = x;
    n_bytes = (g + 7) / 8;
    TAB = calloc((size_t)g * (size_t)n_bytes * 256, sizeof(mask_t));
    for (int t = 0; t < g; t++) for (int p = 0; p < n_bytes; p++) for (int v = 0; v < 256; v++) {
        mask_t r = 0;
        for (int i = 0; i < 8; i++) if ((v >> i) & 1) { int e = 8 * p + i; if (e < g) r |= ((mask_t)1) << MULT[e][t]; }
        TAB[((size_t)t * (size_t)n_bytes + (size_t)p) * 256 + (size_t)v] = r;
    }
}

#else
static inline mask_t rot(mask_t x, int s) { return s ? (((x << s) | (x >> (g - s))) & GM) : x; }
static inline int ginv(int s) { return (g - s) % g; }
static inline int gmul(int e, int s) { return (e + s) % g; }
#endif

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
static inline void setv(int a, int s) { volt[a] = s; if (mate[a] != a) volt[mate[a]] = ginv(s); }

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
        for (int x = 0; x < g; x++) { long u = (long)i * g + x, v = (long)j * g + gmul(x, s); if (u < v) fprintf(f, "%ld %ld\n", u, v); }
    }
    fclose(f);
}

/* free variables: one dart per free pair (or a semi-edge dart), each with its list of allowed labels */
static int freeA[MAXD], nfree = 0;
static int dom[64][MAXCYCLE], ndom[64];
static long tested = 0; static clock_t t0;
static const char *out_state = NULL, *out_edges = NULL;
static long best_seen = 1L << 60;

static void found(void) {
    printf("FOUND score 0 after %ld candidates (%.1fs): degree %d base %d group order %d vertices %d diameter<=%d\n", tested, (double)(clock() - t0) / CLOCKS_PER_SEC, d, b, g, b * g, kdiam);
    if (out_state) write_state(out_state);
    if (out_edges) { write_edges(out_edges); printf("  edge list written to %s (unverified until verify/verify says so)\n", out_edges); }
    fflush(stdout);
    exit(0);
}
static void scan(const int *idx, int m, int depth) {
    if (depth == m) {
        tested++;
        long sc = eval(best_seen < 2 ? 0 : best_seen - 1, NULL);
        if (sc < best_seen) { best_seen = sc; printf("  new best %ld after %ld candidates (%.1fs)\n", sc, tested, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); if (out_state) write_state(out_state); }
        if (sc == 0) found();
        return;
    }
    int v = idx[depth], a = freeA[v];
    for (int q = 0; q < ndom[v]; q++) { setv(a, dom[v][q]); scan(idx, m, depth + 1); }
}

int main(int argc, char **argv) {
    const char *in = NULL, *gspec = NULL; int m = 3, full = 0, part_i = 0, part_n = 1;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-k")) kdiam = atoi(argv[++i]); else if (!strcmp(argv[i], "-I")) in = argv[++i];
        else if (!strcmp(argv[i], "-m")) m = atoi(argv[++i]); else if (!strcmp(argv[i], "-full")) full = 1;
        else if (!strcmp(argv[i], "-part")) sscanf(argv[++i], "%d/%d", &part_i, &part_n);
        else if (!strcmp(argv[i], "-O")) out_state = argv[++i]; else if (!strcmp(argv[i], "-o")) out_edges = argv[++i];
        else if (!strcmp(argv[i], "-G")) gspec = argv[++i];
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    if (!in || kdiam <= 0) { fprintf(stderr, "usage: exhaust -k DIAM -I state [-G group] [-m M | -full [-part i/n]] [-O out.state] [-o out.edges]\n"); return 2; }
    FILE *f = fopen(in, "r"); if (!f) { perror(in); return 2; }
    int gfile;
    if (fscanf(f, "%d %d %d", &d, &b, &gfile) != 3) return 2;
    D = d * b;
#ifdef GEN
    if (!gspec) { fprintf(stderr, "this build needs -G <group>\n"); return 2; }
    build_group(gspec);
    if (g != gfile) { fprintf(stderr, "state is for a group of order %d, -G has order %d\n", gfile, g); return 2; }
#else
    (void)gspec; g = gfile;
#endif
    if (g > MAXCYCLE || b > MAXB) { fprintf(stderr, "shape too large for this build\n"); return 2; }
    for (int a = 0; a < D; a++) if (fscanf(f, "%d %d", &mate[a], &volt[a]) != 2) return 2;
    fclose(f);
    GM = g == MAXCYCLE ? ~(mask_t)0 : ((((mask_t)1) << g) - 1);
    for (int j = 0; j < b; j++) order[j] = j;
    long per[MAXB]; long before = eval(1L << 60, per);

    /* spanning tree by breadth-first search; c[i] relabels base vertex i so tree labels become the identity:
       position x of base vertex i is renamed x*c[i], which turns a label s on i->j into c[i]^-1 * s * c[j]. */
    int c[MAXB], seen[MAXB], queue[MAXB], qh = 0, qt = 0; static char is_tree[MAXD];
    memset(seen, 0, sizeof seen); memset(is_tree, 0, sizeof is_tree);
    seen[0] = 1; c[0] = 0; queue[qt++] = 0;
    while (qh < qt) {
        int i = queue[qh++];
        for (int q = 0; q < d; q++) {
            int a = i * d + q, j = mate[a] / d;
            if (!seen[j]) { seen[j] = 1; c[j] = gmul(ginv(volt[a]), c[i]); is_tree[a] = is_tree[mate[a]] = 1; queue[qt++] = j; }
        }
    }
    if (qt != b) { fprintf(stderr, "base graph is not connected\n"); return 2; }
    int nv[MAXD];
    for (int a = 0; a < D; a++) { int i = a / d, j = mate[a] / d; nv[a] = gmul(gmul(ginv(c[i]), volt[a]), c[j]); }
    memcpy(volt, nv, sizeof(int) * (size_t)D);
    for (int a = 0; a < D; a++) {
        if (is_tree[a] && volt[a] != 0) { fprintf(stderr, "gauge fixing failed\n"); return 2; }
        if (volt[mate[a]] != ginv(volt[a])) { fprintf(stderr, "gauge fixing broke a pair\n"); return 2; }
    }
    long start = eval(1L << 60, per);
    if (start != before) { fprintf(stderr, "gauge fixing changed the score (%ld -> %ld): bug\n", before, start); return 2; }
    for (int x = 0; x < b; x++) for (int y = x + 1; y < b; y++) if (per[order[y]] > per[order[x]]) { int t = order[x]; order[x] = order[y]; order[y] = t; }

    /* the free variables and their domains */
    for (int a = 0; a < D; a++) {
        if (mate[a] == a) {                       /* semi-edge: any element of order 2 */
#ifdef GEN
            if (n_invol > 1) { freeA[nfree] = a; ndom[nfree] = n_invol; for (int q = 0; q < n_invol; q++) dom[nfree][q] = INVOL[q]; nfree++; }
#endif
        } else if (mate[a] > a && !is_tree[a]) { freeA[nfree] = a; ndom[nfree] = g; for (int q = 0; q < g; q++) dom[nfree][q] = q; nfree++; }
    }
    /* put a full-domain variable first (it carries the symmetry reduction) */
    for (int v = 0; v < nfree; v++) if (ndom[v] == g) { int ta = freeA[0]; freeA[0] = freeA[v]; freeA[v] = ta; int tn = ndom[0]; ndom[0] = ndom[v]; ndom[v] = tn; int tmp[MAXCYCLE]; memcpy(tmp, dom[0], sizeof tmp); memcpy(dom[0], dom[v], sizeof tmp); memcpy(dom[v], tmp, sizeof tmp); break; }
    double space = 1; for (int v = 0; v < nfree; v++) space *= ndom[v];
    printf("loaded %s: degree %d base %d group order %d, score %ld; %d free labels after fixing a spanning tree (%.3g assignments before symmetry)\n", in, d, b, g, start, nfree, space);
    best_seen = start; t0 = clock();
    if (start == 0) found();

    if (full) {
        /* symmetry: on a cycle, multiply everything by a unit; in general, conjugate everything.
           Either way the first free label only needs one representative per class. */
        int reps[MAXCYCLE], nr = 0;
#ifdef GEN
        for (int x = 0; x < g; x++) { int minimal = 1; for (int t = 0; t < g && minimal; t++) if (gmul(gmul(ginv(t), x), t) < x) minimal = 0; if (minimal) reps[nr++] = x; }
#else
        for (int x = 1; x <= g; x++) if (g % x == 0) reps[nr++] = x % g;
#endif
        if (nfree > 0 && ndom[0] == g) { ndom[0] = nr; memcpy(dom[0], reps, sizeof(int) * (size_t)nr); }
        int idx[64]; for (int i = 0; i < nfree; i++) idx[i] = i;
        long slice = 0;
        if (nfree < 2) scan(idx, nfree, 0);
        else {
            int a0 = freeA[0], a1 = freeA[1];
            for (int q = 0; q < ndom[0]; q++) for (int s = 0; s < ndom[1]; s++, slice++) {
                if (slice % part_n != part_i) continue;
                setv(a0, dom[0][q]); setv(a1, dom[1][s]);
                scan(idx, nfree, 2);
            }
        }
        printf("NOTFOUND full search part %d/%d: best score %ld after %ld candidates (%.1fs)\n", part_i, part_n, best_seen, tested, (double)(clock() - t0) / CLOCKS_PER_SEC);
        return 1;
    }
    if (m > nfree) m = nfree;
    int idx[64], keep[MAXD];
    memcpy(keep, volt, sizeof(int) * (size_t)D);
    for (int i = 0; i < m; i++) idx[i] = i;
    for (;;) {
        scan(idx, m, 0);
        memcpy(volt, keep, sizeof(int) * (size_t)D);
        int i = m - 1; while (i >= 0 && idx[i] == nfree - m + i) i--;
        if (i < 0) break;
        idx[i]++; for (int j = i + 1; j < m; j++) idx[j] = idx[j - 1] + 1;
    }
    printf("NOTFOUND %d-subset search: best score %ld after %ld candidates (%.1fs)\n", m, best_seen, tested, (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 1;
}
