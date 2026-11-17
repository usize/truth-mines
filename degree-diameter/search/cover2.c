/*
 * cover2.c: hill-climbing for graphs of diameter 2 built from a small group.
 *
 * THE SHAPE OF THE GRAPH
 *   Vertices are pairs (i, x): a class i in 0..b-1 and an element x of a finite group G.
 *   So the graph has b * |G| vertices. The whole graph is described by a few small
 *   sets A[i][m] of group elements, one for each pair of classes:
 *
 *     type "diff" (a voltage lift):   (i, x) ~ (m, x*a)   for every a in A[i][m]
 *                                     A[m][i] holds the inverses, A[i][i] is closed under inverse
 *     type "sum"  (a polarity graph): (i, x) ~ (m, a - x) for every a in A[i][m]   (G abelian)
 *                                     A[m][i] = A[i][m], and A[i][i] can be any set
 *
 *   Every vertex of class i has degree sum_m |A[i][m]|. The sizes are fixed up front
 *   (the matrix K), so the degree never exceeds the target.
 *
 * THE SCORE
 *   Two vertices (i, x) and (j, y) have a common neighbour in class m exactly when
 *   their "difference" x^-1 y can be written a * c^-1 with a in A[i][m], c in A[j][m].
 *   So diameter 2 is a covering question: for every pair of classes i <= j, do the
 *   quotients a * c^-1 (plus the direct edges, for type diff) hit every group element?
 *   score = number of (i, j, element) triples NOT hit.   score 0  <=>  diameter 2.
 *   A move changes one element of one set, and only a few dozen counters change, so
 *   one move costs about a microsecond.
 *
 * THE CLIMB
 *   Simulated annealing: propose "swap one element for another", always accept if the
 *   score does not get worse, sometimes accept if it does (less often as it cools).
 *
 * The result is written as a plain edge list. It is NOT trusted until verify/verify
 * (which shares no code with this file) confirms degree and diameter from that file.
 *
 * Build: cc -O2 -o bin/cover2 cover2.c -lm
 * Usage: cover2 -G <group> -t diff|sum -K <row;row;...> [-s seed] [-m moves_per_run]
 *               [-r runs] [-T t_start] [-E t_end] [-S seconds] [-o out.edges] [-q]
 *   groups:  ab:n1,n2,...      abelian Z_n1 x Z_n2 x ...
 *            meta:n,m,a        Z_n x| Z_m, (u,v)(u',v') = (u+u', v*a^u' + v'), needs a^m = 1 mod n
 *   K:       "5,11;11,5" means |A00|=5, |A01|=11, |A11|=5
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>

#define MAXB 8
#define MAXG 1024
#define MAXK 40

static int b, g, type_sum;
static uint16_t *MUL, *DIV;          /* MUL[x*g+a] = x*a ; DIV[a*g+c] = a*c^-1 */
static uint16_t INV[MAXG];
static int K[MAXB][MAXB];
static int A[MAXB][MAXB][MAXK], nA[MAXB][MAXB];
static uint8_t in[MAXB][MAXB][MAXG];
static int32_t cov[MAXB][MAXB][MAXG];
static int unc;

/* xoshiro256** random numbers */
static uint64_t rs[4];
static inline uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static inline uint64_t rnd(void) {
    uint64_t r = rotl(rs[1] * 5, 7) * 9, t = rs[1] << 17;
    rs[2] ^= rs[0]; rs[3] ^= rs[1]; rs[1] ^= rs[2]; rs[0] ^= rs[3]; rs[2] ^= t; rs[3] = rotl(rs[3], 45);
    return r;
}
static void seed_rng(uint64_t s) {
    for (int i = 0; i < 4; i++) { s += 0x9e3779b97f4a7c15ull; uint64_t z = s; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull; z = (z ^ (z >> 27)) * 0x94d049bb133111ebull; rs[i] = z ^ (z >> 31); }
}
static inline int rint_(int n) { return (int)(rnd() % (uint64_t)n); }
static inline double rdbl(void) { return (double)(rnd() >> 11) * (1.0 / 9007199254740992.0); }

static inline void bump(int i, int j, int e, int s) {
    /* counter for the class pair i <= j and group element e changes by s */
    int32_t *c = &cov[i][j][e];
    if (i == j && e == 0) { *c += s; return; }       /* a vertex need not reach itself */
    if (s > 0) { if (*c == 0) unc--; *c += 1; }
    else { *c -= 1; if (*c == 0) unc++; }
}

/* add (s=+1) or remove (s=-1) element e of the directed set A[i][m]; update counters */
static void add_dir(int i, int m, int e, int s) {
    if (s < 0) {                                    /* take e out of the list first */
        int n = nA[i][m], p = 0;
        while (p < n && A[i][m][p] != e) p++;
        A[i][m][p] = A[i][m][n - 1]; nA[i][m] = n - 1; in[i][m][e] = 0;
    }
    for (int j = 0; j < b; j++) {
        int n = nA[j][m]; const int *L = A[j][m];
        if (j == i) {
            for (int q = 0; q < n; q++) { int c = L[q]; bump(i, i, DIV[e * g + c], s); bump(i, i, DIV[c * g + e], s); }
        } else if (i < j) {
            for (int q = 0; q < n; q++) bump(i, j, DIV[e * g + L[q]], s);
        } else {
            for (int q = 0; q < n; q++) bump(j, i, DIV[L[q] * g + e], s);
        }
    }
    if (!type_sum && i <= m) bump(i, m, e, s);      /* a direct edge also joins the pair */
    if (s > 0) { A[i][m][nA[i][m]++] = e; in[i][m][e] = 1; }
}
static inline int mirror(int e) { return type_sum ? e : INV[e]; }
/* add or remove e in the set for classes i <= m, keeping the mirrored copy consistent */
static void toggle(int i, int m, int e, int s) {
    if (i < m) { add_dir(i, m, e, s); add_dir(m, i, mirror(e), s); }
    else if (type_sum) add_dir(i, i, e, s);
    else { add_dir(i, i, e, s); if (INV[e] != e) add_dir(i, i, INV[e], s); }
}
static inline int orbit_size(int i, int m, int e) { return (i == m && !type_sum && INV[e] != e) ? 2 : 1; }

static void build_group(const char *spec) {
    int mulf_kind = 0, fac[8], nf = 0, mn = 0, mm = 0, ma = 0;
    if (!strncmp(spec, "ab:", 3)) {
        mulf_kind = 0; g = 1;
        const char *p = spec + 3;
        while (*p) { fac[nf] = (int)strtol(p, (char **)&p, 10); g *= fac[nf++]; if (*p == ',') p++; }
    } else if (!strncmp(spec, "meta:", 5)) {
        mulf_kind = 1; sscanf(spec + 5, "%d,%d,%d", &mn, &mm, &ma); g = mn * mm;
        long t = 1; for (int i = 0; i < mm; i++) t = t * ma % mn;
        if (t != 1 % mn) { fprintf(stderr, "meta:%d,%d,%d is not a group (a^m != 1 mod n)\n", mn, mm, ma); exit(2); }
    } else { fprintf(stderr, "unknown group spec %s\n", spec); exit(2); }
    if (g > MAXG) { fprintf(stderr, "group too large\n"); exit(2); }
    MUL = malloc(sizeof(uint16_t) * (size_t)g * g); DIV = malloc(sizeof(uint16_t) * (size_t)g * g);
    int *apow = NULL;
    if (mulf_kind == 1) { apow = malloc(sizeof(int) * mm); long t = 1; for (int i = 0; i < mm; i++) { apow[i] = (int)t; t = t * ma % mn; } }
    for (int x = 0; x < g; x++) for (int y = 0; y < g; y++) {
        int z;
        if (mulf_kind == 0) {
            z = 0; int rx = x, ry = y, mult = 1;
            for (int f = 0; f < nf; f++) { int cx = rx % fac[f], cy = ry % fac[f]; rx /= fac[f]; ry /= fac[f]; z += ((cx + cy) % fac[f]) * mult; mult *= fac[f]; }
        } else {
            int u = x / mn, v = x % mn, u2 = y / mn, v2 = y % mn;
            z = ((u + u2) % mm) * mn + (int)(((long)v * apow[u2] + v2) % mn);
        }
        MUL[x * g + y] = (uint16_t)z;
    }
    /* element 0 must be the identity; find inverses; check associativity on a sample */
    for (int x = 0; x < g; x++) if (MUL[x] != x || MUL[x * g] != x) { fprintf(stderr, "element 0 is not the identity\n"); exit(2); }
    for (int x = 0; x < g; x++) { int found = -1; for (int y = 0; y < g; y++) if (MUL[x * g + y] == 0) { found = y; break; } if (found < 0) { fprintf(stderr, "no inverse\n"); exit(2); } INV[x] = (uint16_t)found; }
    for (int t = 0; t < 20000; t++) { int x = rint_(g), y = rint_(g), z = rint_(g); if (MUL[MUL[x * g + y] * g + z] != MUL[x * g + MUL[y * g + z]]) { fprintf(stderr, "not associative\n"); exit(2); } }
    for (int a = 0; a < g; a++) for (int c = 0; c < g; c++) DIV[a * g + c] = MUL[a * g + INV[c]];
    if (type_sum) for (int x = 0; x < g; x++) for (int y = 0; y < g; y++) if (MUL[x * g + y] != MUL[y * g + x]) { fprintf(stderr, "type sum needs an abelian group\n"); exit(2); }
}

static void clear_state(void) {
    memset(nA, 0, sizeof nA); memset(in, 0, sizeof in); memset(cov, 0, sizeof cov);
    unc = 0;
    for (int i = 0; i < b; i++) for (int j = i; j < b; j++) unc += (i == j) ? g - 1 : g;
}
static void random_state(void) {
    clear_state();
    for (int i = 0; i < b; i++) for (int m = i; m < b; m++) {
        int guard = 0;
        while (nA[i][m] < K[i][m] && guard++ < 100000) {
            int e = rint_(g);
            if (in[i][m][e]) continue;
            if (i == m && !type_sum && e == 0) continue;            /* no loops in a lift */
            if (nA[i][m] + orbit_size(i, m, e) > K[i][m]) continue;
            toggle(i, m, e, +1);
        }
    }
}

static void write_edges(const char *path) {
    FILE *f = fopen(path, "w"); if (!f) { perror(path); return; }
    for (int i = 0; i < b; i++) for (int m = i; m < b; m++) for (int q = 0; q < nA[i][m]; q++) {
        int a = A[i][m][q];
        for (int x = 0; x < g; x++) {
            int y = type_sum ? DIV[a * g + x] : MUL[x * g + a];
            long u = (long)i * g + x, v = (long)m * g + y;
            if (u == v) continue;                    /* a loop is not an edge */
            if (i == m && u > v) continue;           /* inside a class each edge appears from both ends */
            fprintf(f, "%ld %ld\n", u, v);
        }
    }
    fclose(f);
}
static void print_sets(FILE *f) {
    for (int i = 0; i < b; i++) for (int m = i; m < b; m++) {
        if (!nA[i][m]) continue;
        fprintf(f, "  A[%d][%d] = {", i, m);
        for (int q = 0; q < nA[i][m]; q++) fprintf(f, "%s%d", q ? "," : "", A[i][m][q]);
        fprintf(f, "}\n");
    }
}

int main(int argc, char **argv) {
    const char *gspec = NULL, *kspec = NULL, *out = NULL, *tspec = "diff";
    uint64_t seed = 1; long moves = 2000000; int runs = 1000000; double T0 = 0.6, T1 = 0.08, seconds = 60; int quiet = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-G")) gspec = argv[++i]; else if (!strcmp(argv[i], "-K")) kspec = argv[++i];
        else if (!strcmp(argv[i], "-t")) tspec = argv[++i]; else if (!strcmp(argv[i], "-s")) seed = strtoull(argv[++i], NULL, 10);
        else if (!strcmp(argv[i], "-m")) moves = atol(argv[++i]); else if (!strcmp(argv[i], "-r")) runs = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-T")) T0 = atof(argv[++i]); else if (!strcmp(argv[i], "-E")) T1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-S")) seconds = atof(argv[++i]); else if (!strcmp(argv[i], "-o")) out = argv[++i];
        else if (!strcmp(argv[i], "-q")) quiet = 1;
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    if (!gspec || !kspec) { fprintf(stderr, "need -G and -K\n"); return 2; }
    type_sum = !strcmp(tspec, "sum");
    seed_rng(seed);
    build_group(gspec);
    /* K: rows separated by ';', entries by ','; only the upper triangle is read */
    { int i = 0, j = 0; const char *p = kspec; b = 0;
      while (*p) { K[i][j] = (int)strtol(p, (char **)&p, 10); j++; if (*p == ',') p++; else if (*p == ';') { p++; i++; j = 0; } }
      b = i + 1;
      for (int x = 0; x < b; x++) for (int y = 0; y < x; y++) K[x][y] = K[y][x];
    }
    int maxdeg = 0; for (int i = 0; i < b; i++) { int d = 0; for (int m = 0; m < b; m++) d += K[i][m]; if (d > maxdeg) maxdeg = d; }
    long total_targets = 0; for (int i = 0; i < b; i++) for (int j = i; j < b; j++) total_targets += (i == j) ? g - 1 : g;
    if (!quiet) printf("config: group %s (order %d), type %s, classes %d, K %s, vertices %d, max degree %d, seed %llu, targets %ld\n",
        gspec, g, tspec, b, kspec, b * g, maxdeg, (unsigned long long)seed, total_targets);

    /* the list of sets we may change, weighted by size */
    int si[MAXB * MAXB], sm[MAXB * MAXB], ns = 0, wsum = 0, w[MAXB * MAXB];
    for (int i = 0; i < b; i++) for (int m = i; m < b; m++) if (K[i][m] > 0) { si[ns] = i; sm[ns] = m; w[ns] = K[i][m]; wsum += K[i][m]; ns++; }

    clock_t t_begin = clock();
    int best_ever = 1 << 30; long total_moves = 0;
    for (int run = 0; run < runs; run++) {
        random_state();
        int best = unc;
        double T = T0, cool = pow(T1 / T0, 1.0 / (double)moves);
        for (long it = 0; it < moves && unc > 0; it++, T *= cool) {
            int r = rint_(wsum), s = 0; while (r >= w[s]) { r -= w[s]; s++; }
            int i = si[s], m = sm[s];
            if (nA[i][m] == 0) continue;
            int e = A[i][m][rint_(nA[i][m])];
            int f = rint_(g);
            if (in[i][m][f]) continue;
            if (i == m && !type_sum && f == 0) continue;
            if (orbit_size(i, m, f) != orbit_size(i, m, e)) continue;
            int before = unc;
            toggle(i, m, e, -1); toggle(i, m, f, +1);
            int delta = unc - before;
            if (delta > 0 && rdbl() >= exp(-delta / T)) { toggle(i, m, f, -1); toggle(i, m, e, +1); }
            else if (unc < best) best = unc;
            if ((it & 0xffff) == 0 && (double)(clock() - t_begin) / CLOCKS_PER_SEC > seconds) { total_moves += it; goto done; }
        }
        total_moves += moves;
        if (best < best_ever) { best_ever = best; if (!quiet) { printf("run %d: best score %d  (%.1fs)\n", run, best, (double)(clock() - t_begin) / CLOCKS_PER_SEC); fflush(stdout); } }
        if (unc == 0) {
            printf("FOUND score 0: group %s type %s K %s vertices %d max degree %d seed %llu run %d time %.1fs\n",
                gspec, tspec, kspec, b * g, maxdeg, (unsigned long long)seed, run, (double)(clock() - t_begin) / CLOCKS_PER_SEC);
            print_sets(stdout);
            if (out) { write_edges(out); printf("  edge list written to %s (unverified until verify/verify says so)\n", out); }
            return 0;
        }
        if ((double)(clock() - t_begin) / CLOCKS_PER_SEC > seconds) break;
    }
done:
    printf("NOTFOUND best score %d: group %s type %s K %s vertices %d max degree %d seed %llu moves %ld time %.1fs\n",
        best_ever, gspec, tspec, kspec, b * g, maxdeg, (unsigned long long)seed, total_moves, (double)(clock() - t_begin) / CLOCKS_PER_SEC);
    return 1;
}
