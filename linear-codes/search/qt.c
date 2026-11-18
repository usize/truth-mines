/*
 * qt.c: search for quasi-twisted codes that beat the table of best known linear codes.
 *
 * THE OBJECTS
 *   A linear [n, k, d] code over GF(q) is a k-dimensional subspace of GF(q)^n in which every nonzero
 *   word has at least d nonzero symbols. For each (q, n, k) codetables.de records the largest d anyone
 *   has achieved. We look for a larger one.
 *
 * THE FAMILY (symmetry as compression, as with the graphs)
 *   Take a polynomial h of degree k that divides x^p - lam (lam a nonzero constant), and g = (x^p - lam)/h.
 *   A message is a polynomial a of degree < k. Its codeword is m blocks of length p:
 *        ( a*f_1*g, a*f_2*g, ..., a*f_m*g )      each block reduced mod x^p - lam,
 *   where f_1 = 1 and f_2..f_m are polynomials mod h. This is a "1-generator quasi-twisted code" with
 *   n = m*p. The whole code is described by h, lam and m-1 polynomials.
 *
 * THE SCORE
 *   Multiplying a by x (mod h) or by a constant shifts or scales every block, so the weight does not
 *   change. Messages therefore fall into classes, and one representative per class is enough ("rows").
 *   The weight of block i for row r is a table lookup:  w0[ rep_r * f_i mod h ],  w0[b] = weight(b*g).
 *   So a candidate is scored by adding m byte vectors and looking at the smallest sum: that IS the
 *   minimum distance, exactly. The search score is the total shortfall below a target T
 *   (sum over rows of max(0, T - rowsum)); zero means d >= T.
 *
 * THE CLIMB
 *   Columns are drawn from a pool (powers of random units u: column c is the previous one with the
 *   rows permuted, so a pool of thousands costs almost nothing). Simulated annealing swaps one column
 *   at a time. On success the target is raised by one and the climb continues.
 *
 * Usage: qt -q Q -k K [-P maxblock] [-N maxlength] [-pool n] [-iters n] [-top n] [-slack s] [-seed s]
 *           [-bounds file] [-out dir] [-pmin p] [-part i/n]
 * Output lines:  RECORD / TIE / below, with everything needed to rebuild the code; a RECORD also
 * writes the generator matrix to <out>/q<Q>_n<N>_k<K>_d<D>.gen for the independent checker.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>

#define MAXK 12
#define MAXP 300
typedef uint8_t sym;
static int q, K, fp, fe; static long QK;
static sym ADD[16][16], MUL[16][16], NEG[16], INV[16];
static const char *field_note = "";

static void field_init(void) {
    static const int irr4[] = {1, 1}, irr8[] = {1, 1, 0}, irr9[] = {1, 0};   /* x^e = -(irr), low coefficient first */
    const int *irr = NULL;
    if (q == 4) { fp = 2; fe = 2; irr = irr4; field_note = "GF(4): element c0+2*c1 means c0 + c1*w, w^2 = w + 1"; }
    else if (q == 8) { fp = 2; fe = 3; irr = irr8; field_note = "GF(8): element c0+2*c1+4*c2 means c0 + c1*w + c2*w^2, w^3 = w + 1"; }
    else if (q == 9) { fp = 3; fe = 2; irr = irr9; field_note = "GF(9): element c0+3*c1 means c0 + c1*w, w^2 = 2"; }
    else { fp = q; fe = 1; field_note = "prime field: integers mod q"; }
    for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) {
        int da[3], db[3], s = 0, m = 1, pr[6] = {0};
        for (int i = 0, x = a, y = b; i < fe; i++) { da[i] = x % fp; x /= fp; db[i] = y % fp; y /= fp; }
        for (int i = 0; i < fe; i++) { s += ((da[i] + db[i]) % fp) * m; m *= fp; }
        ADD[a][b] = (sym)s;
        for (int i = 0; i < fe; i++) for (int j = 0; j < fe; j++) pr[i + j] = (pr[i + j] + da[i] * db[j]) % fp;
        for (int i = 2 * fe - 2; i >= fe; i--) if (pr[i]) { int c = pr[i]; pr[i] = 0;
            /* x^fe = -(irr[0] + irr[1] x + ...)  for GF(4), GF(8) (minus = plus);  GF(9): x^2 = 2 = -1 */
            for (int j = 0; j < fe; j++) pr[i - fe + j] = ((pr[i - fe + j] + c * (fe > 1 ? (q == 9 ? (j == 0 ? 2 : 0) : irr[j]) : 0)) % fp + fp) % fp; }
        s = 0; m = 1; for (int i = 0; i < fe; i++) { s += pr[i] * m; m *= fp; }
        MUL[a][b] = (sym)s;
    }
    if (fe == 1) for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) MUL[a][b] = (sym)((a * b) % q);
    for (int a = 0; a < q; a++) { for (int b = 0; b < q; b++) { if (ADD[a][b] == 0) NEG[a] = (sym)b; if (a && MUL[a][b] == 1) INV[a] = (sym)b; } }
    for (int a = 1; a < q; a++) { int ok = 0; for (int b = 1; b < q; b++) if (MUL[a][b] == 1) ok++; if (ok != 1) { fprintf(stderr, "field tables are wrong\n"); exit(2); } }
}

static sym H[MAXK + 1];                 /* current h: H[0..K-1], monic */
static int P, LAM; static sym G[MAXP + 1]; static int degG;
static inline void idx2poly(long idx, sym *a) { for (int i = 0; i < K; i++) { a[i] = (sym)(idx % q); idx /= q; } }
static inline long poly2idx(const sym *a) { long r = 0; for (int i = K - 1; i >= 0; i--) r = r * q + a[i]; return r; }
static inline void mulx(sym *a) {       /* a <- x*a mod h */
    sym top = a[K - 1];
    for (int i = K - 1; i > 0; i--) a[i] = a[i - 1];
    a[0] = 0;
    if (top) { sym nt = NEG[top]; for (int i = 0; i < K; i++) a[i] = ADD[a[i]][MUL[nt][H[i]]]; }
}
static void polymul(const sym *a, const sym *f, sym *out) {    /* out = a*f mod h */
    sym t[MAXK]; memcpy(t, f, K); memset(out, 0, K);
    for (int i = 0; i < K; i++) { if (a[i]) for (int j = 0; j < K; j++) out[j] = ADD[out[j]][MUL[a[i]][t[j]]]; mulx(t); }
}
/* smallest p <= maxp with x^p = constant mod h; returns 0 if none */
static int order_of_h(int maxp, int *lam) {
    sym r[MAXK]; memset(r, 0, K); r[0] = 1;
    for (int i = 1; i <= maxp; i++) {
        mulx(r);
        if (i < K) continue;
        int c = 1; for (int j = 1; j < K; j++) if (r[j]) { c = 0; break; }
        if (c && r[0]) { *lam = r[0]; return i; }
    }
    return 0;
}
static int make_g(void) {               /* G = (x^P - LAM)/h; returns 0 if h does not divide */
    sym num[MAXP + 1]; memset(num, 0, sizeof num); num[P] = 1; num[0] = NEG[LAM];
    degG = P - K;
    for (int i = P; i >= K; i--) { sym c = num[i]; G[i - K] = c; if (c) { sym nc = NEG[c]; for (int j = 0; j < K; j++) num[i - K + j] = ADD[num[i - K + j]][MUL[nc][H[j]]]; num[i] = 0; } }
    for (int j = 0; j < K; j++) if (num[j]) return 0;
    return 1;
}

static uint8_t *w0; static uint32_t *cls; static long *rep; static uint8_t *wcls; static long nrows;
static void encode(const sym *b, sym *c) {       /* c = b*g, length P */
    memset(c, 0, P);
    for (int i = 0; i < K; i++) if (b[i]) for (int j = 0; j <= degG; j++) c[i + j] = ADD[c[i + j]][MUL[b[i]][G[j]]];
}
static int build_w0(void) {             /* weights of all messages; returns the minimum distance of the block code */
    int K1 = K / 2, K2 = K - K1; long n1 = 1, n2 = 1;
    for (int i = 0; i < K1; i++) n1 *= q;
    for (int i = 0; i < K2; i++) n2 *= q;
    sym *c1 = malloc((size_t)n1 * P), *c2 = malloc((size_t)n2 * P), b[MAXK];
    for (long x = 0; x < n1; x++) { memset(b, 0, K); long y = x; for (int i = 0; i < K1; i++) { b[i] = (sym)(y % q); y /= q; } encode(b, c1 + x * P); }
    for (long x = 0; x < n2; x++) { memset(b, 0, K); long y = x; for (int i = 0; i < K2; i++) { b[K1 + i] = (sym)(y % q); y /= q; } encode(b, c2 + x * P); }
    int dmin = P + 1;
    for (long hi = 0; hi < n2; hi++) { const sym *ch = c2 + hi * P; uint8_t *row = w0 + hi * n1;
        for (long lo = 0; lo < n1; lo++) { const sym *cl = c1 + lo * P; int w = 0;
            for (int j = 0; j < P; j++) w += ADD[cl[j]][ch[j]] != 0;
            row[lo] = (uint8_t)w; if (w < dmin && (hi || lo)) dmin = w; } }
    free(c1); free(c2);
    return dmin;
}
static void build_rows(void) {          /* classes of messages under multiplying by x and by constants */
    memset(cls, 0xff, (size_t)QK * sizeof(uint32_t));
    nrows = 0; sym cur[MAXK], t[MAXK];
    for (long b = 1; b < QK; b++) {
        if (cls[b] != 0xffffffffu) continue;
        idx2poly(b, cur);
        for (int j = 0; j < P; j++) {
            if (cls[poly2idx(cur)] == (uint32_t)nrows) break;
            for (int c = 1; c < q; c++) { for (int i = 0; i < K; i++) t[i] = MUL[c][cur[i]]; cls[poly2idx(t)] = (uint32_t)nrows; }
            mulx(cur);
        }
        rep[nrows] = b; wcls[nrows] = w0[b]; nrows++;
    }
}

static uint64_t rs[4];
static inline uint64_t rotl64(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static inline uint64_t rnd(void) { uint64_t r = rotl64(rs[1] * 5, 7) * 9, t = rs[1] << 17; rs[2] ^= rs[0]; rs[3] ^= rs[1]; rs[1] ^= rs[2]; rs[0] ^= rs[3]; rs[2] ^= t; rs[3] = rotl64(rs[3], 45); return r; }
static void seed_rng(uint64_t s) { for (int i = 0; i < 4; i++) { s += 0x9E3779B97F4A7C15ULL; uint64_t z = s; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; rs[i] = z ^ (z >> 31); } }
static inline double rdbl(void) { return ((double)(rnd() >> 11) + 0.5) * (1.0 / 9007199254740992.0); }

/* the pool: column c has weights Wp[c*nrows + r] and is the polynomial pool_f[c] */
static uint8_t *Wp; static long *pool_f; static int npool;
static int build_pool(int want) {
    npool = 0; uint32_t *perm = malloc((size_t)nrows * sizeof(uint32_t)), *cur = malloc((size_t)nrows * sizeof(uint32_t));
    uint8_t *seen = calloc((size_t)nrows, 1); sym u[MAXK], a[MAXK], o[MAXK], fpoly[MAXK];
    memcpy(Wp, wcls, (size_t)nrows); pool_f[0] = 1; npool = 1;        /* column 0 is f = 1 */
    int tries = 0;
    while (npool < want && tries++ < 40) {
        long ui = 2 + (long)(rnd() % (uint64_t)(QK - 2)); idx2poly(ui, u);
        int bij = 1; memset(seen, 0, (size_t)nrows);
        for (long r = 0; r < nrows; r++) { idx2poly(rep[r], a); polymul(a, u, o); long x = poly2idx(o); if (!x) { bij = 0; break; } uint32_t c = cls[x]; if (seen[c]) { bij = 0; break; } seen[c] = 1; perm[r] = c; }
        if (!bij) continue;                                             /* u is not a unit mod h */
        for (long r = 0; r < nrows; r++) cur[r] = (uint32_t)r;
        memset(fpoly, 0, K); fpoly[0] = 1;
        int chunk = (want - npool < want / 3 + 1) ? want - npool : want / 3 + 1;
        for (int c = 0; c < chunk && npool < want; c++) {
            for (long r = 0; r < nrows; r++) cur[r] = perm[cur[r]];
            polymul(fpoly, u, o); memcpy(fpoly, o, K);
            if (c && fpoly[0] == 1) { int one = 1; for (int j = 1; j < K; j++) if (fpoly[j]) one = 0; if (one) break; }   /* cycled back to 1 */
            uint8_t *col = Wp + (size_t)npool * nrows;
            for (long r = 0; r < nrows; r++) col[r] = wcls[cur[r]];
            pool_f[npool++] = poly2idx(fpoly);
        }
    }
    free(perm); free(cur); free(seen);
    return npool;
}

static int *LB, *UB, NMAX = 0;          /* bounds table, index n*(MAXK+1)+k */
static void read_bounds(const char *path) {
    FILE *f = fopen(path, "r"); if (!f) { perror(path); exit(2); }
    int n, k, lo, hi; NMAX = 0;
    LB = calloc(400 * (MAXK + 1), sizeof(int)); UB = calloc(400 * (MAXK + 1), sizeof(int));
    while (fscanf(f, "%d %d %d %d", &n, &k, &lo, &hi) == 4) if (n < 400 && k <= MAXK) { LB[n * (MAXK + 1) + k] = lo; UB[n * (MAXK + 1) + k] = hi; if (n > NMAX) NMAX = n; }
    fclose(f);
}

static uint16_t *S; static int cols[64];
static long score_now(int m, int T, int *dmin) {
    long sc = 0; int mn = 1 << 30;
    for (long r = 0; r < nrows; r++) { int s = 0; for (int i = 0; i < m; i++) s += Wp[(size_t)cols[i] * nrows + r]; S[r] = (uint16_t)s; if (s < mn) mn = s; if (s < T) sc += T - s; }
    *dmin = mn; return sc;
}
/* anneal m columns towards min row sum >= T; returns the best minimum reached (cols holds that state).
   Proposals are scored only on the "active" rows, those within MARGIN of the target: far rows cannot
   become violations by one swap in practice, and if one does, the full pass on acceptance sees it. */
#define MARGIN 14
static uint32_t *act; static long nact;
static long full_pass(int m, int T, int *dmin) {       /* exact sums, exact score, fresh active set */
    long sc = score_now(m, T, dmin); nact = 0;
    for (long r = 0; r < nrows; r++) if (S[r] < T + MARGIN) act[nact++] = (uint32_t)r;
    return sc;
}
static int climb(int m, int *Tp, int Tstop, long iters) {
    int T = *Tp, dmin, best_d = 0, bestcols[64];
    for (int i = 1; i < m; i++) cols[i] = 1 + (int)(rnd() % (uint64_t)(npool - 1));
    cols[0] = 0;
    long cur = full_pass(m, T, &dmin); best_d = dmin; memcpy(bestcols, cols, sizeof cols);
    double t0 = 1.2, t1 = 0.15;
    for (long it = 0; it < iters; it++) {
        while (cur == 0) {                         /* reached T: remember, raise the bar */
            if (dmin > best_d) { best_d = dmin; memcpy(bestcols, cols, sizeof cols); }
            if (dmin >= Tstop) goto done;
            T = dmin + 1; cur = full_pass(m, T, &dmin);
        }
        double temp = t0 * pow(t1 / t0, (double)it / (double)iters);
        int j = 1 + (int)(rnd() % (uint64_t)(m - 1)), cn = (int)(rnd() % (uint64_t)npool), co = cols[j];
        if (cn == co) continue;
        const uint8_t *wo = Wp + (size_t)co * nrows, *wn = Wp + (size_t)cn * nrows;
        long sc = 0;
        for (long a = 0; a < nact; a++) { long r = act[a]; int v = (int)S[r] - wo[r] + wn[r]; sc += v < T ? T - v : 0; }
        if (sc <= cur || rdbl() < exp((double)(cur - sc) / temp)) {
            cols[j] = cn; long exact = full_pass(m, T, &dmin);
            if (exact > sc && exact > cur && rdbl() >= exp((double)(cur - exact) / temp)) { cols[j] = co; cur = full_pass(m, T, &dmin); }   /* a far row fell: judge again with the truth */
            else cur = exact;
        }
    }
    cur = full_pass(m, T, &dmin); if (dmin > best_d) { best_d = dmin; memcpy(bestcols, cols, sizeof cols); }
done:
    memcpy(cols, bestcols, sizeof cols); *Tp = T;
    return best_d;
}

static void print_poly(FILE *f, long idx) { sym a[MAXK]; idx2poly(idx, a); for (int i = 0; i < K; i++) fprintf(f, "%s%d", i ? "," : "", a[i]); }
static void write_gen(const char *dir, int m, int d) {
    char path[512]; snprintf(path, sizeof path, "%s/q%d_n%d_k%d_d%d.gen", dir, q, m * P, K, d);
    FILE *f = fopen(path, "w"); if (!f) { perror(path); return; }
    fprintf(f, "# linear code over GF(%d): n=%d k=%d, claimed minimum distance %d\n# %s\n", q, m * P, K, d, field_note);
    fprintf(f, "# quasi-twisted: %d blocks of length %d, x^%d = %d; h = ", m, P, P, LAM); for (int i = 0; i < K; i++) fprintf(f, "%d,", H[i]); fprintf(f, "1 (low degree first)\n");
    for (int i = 0; i < m; i++) { fprintf(f, "# f_%d = ", i + 1); print_poly(f, pool_f[cols[i]]); fprintf(f, "\n"); }
    fprintf(f, "%d %d %d\n", q, m * P, K);
    sym a[MAXK], fi[MAXK], o[MAXK], c[MAXP];
    for (int row = 0; row < K; row++) {
        memset(a, 0, K); a[row] = 1;
        for (int i = 0; i < m; i++) { idx2poly(pool_f[cols[i]], fi); polymul(a, fi, o); encode(o, c); for (int j = 0; j < P; j++) fprintf(f, "%d ", c[j]); }
        fprintf(f, "\n");
    }
    fclose(f);
}

static int write_ties = 0;
typedef struct { long h; int p, lam, d0; } Cand;
static int cmp_cand(const void *x, const void *y) { const Cand *a = x, *b = y; if (a->p != b->p) return a->p - b->p; return b->d0 - a->d0; }

int main(int argc, char **argv) {
    int maxp = 60, maxn = 0, want_pool = 3000, top = 3, slack = 1, pmin = 0, part = 0, parts = 1; long iters = 40000; uint64_t seed = 1;
    const char *bounds = NULL, *outdir = "."; q = 0; K = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-q")) q = atoi(argv[++i]); else if (!strcmp(argv[i], "-k")) K = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-P")) maxp = atoi(argv[++i]); else if (!strcmp(argv[i], "-N")) maxn = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-pool")) want_pool = atoi(argv[++i]); else if (!strcmp(argv[i], "-iters")) iters = atol(argv[++i]);
        else if (!strcmp(argv[i], "-top")) top = atoi(argv[++i]); else if (!strcmp(argv[i], "-slack")) slack = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-seed")) seed = (uint64_t)atoll(argv[++i]); else if (!strcmp(argv[i], "-bounds")) bounds = argv[++i];
        else if (!strcmp(argv[i], "-out")) outdir = argv[++i]; else if (!strcmp(argv[i], "-pmin")) pmin = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-part")) sscanf(argv[++i], "%d/%d", &part, &parts);
        else if (!strcmp(argv[i], "-ties")) write_ties = 1;      /* testing: also write the codes that only tie the table */
    }
    if (!q || K < 2 || K > MAXK || !bounds) { fprintf(stderr, "usage: qt -q Q -k K -bounds file [-P maxblock] [-N maxlength] [-pool n] [-iters n] [-top n] [-slack s] [-seed s] [-out dir] [-pmin p] [-part i/n]\n"); return 2; }
    field_init(); read_bounds(bounds); seed_rng(seed);
    if (!maxn || maxn > NMAX) maxn = NMAX;
    if (maxp > 255) maxp = 255;                 /* block weights are stored in one byte */
    QK = 1; for (int i = 0; i < K; i++) QK *= q;
    /* 1. every monic h of degree K (h(0) != 0) whose powers of x hit a constant within maxp steps */
    long ncand = 0, cap = 1 << 16; Cand *cand = malloc((size_t)cap * sizeof(Cand));
    for (long hi = 0; hi < QK; hi++) {
        if (hi % q == 0) continue;
        idx2poly(hi, H);
        int lam, p = order_of_h(maxp, &lam);
        if (!p || p <= K || p < pmin || 2 * p > maxn) continue;
        if (ncand == cap) { cap *= 2; cand = realloc(cand, (size_t)cap * sizeof(Cand)); }
        cand[ncand].h = hi; cand[ncand].p = p; cand[ncand].lam = lam; cand[ncand].d0 = 0; ncand++;
    }
    fprintf(stderr, "q=%d k=%d: %ld polynomials h divide some x^p - lam with %d < p <= %d\n", q, K, ncand, K, maxp);
    /* 2. minimum distance of each block code (sampled first, exact for the survivors) */
    w0 = malloc((size_t)QK); cls = malloc((size_t)QK * sizeof(uint32_t));
    sym b[MAXK], c[MAXP];
    for (long t = 0; t < ncand; t++) {
        idx2poly(cand[t].h, H); P = cand[t].p; LAM = cand[t].lam;
        if (!make_g()) { cand[t].d0 = -1; continue; }
        int lb = LB[P * (MAXK + 1) + K], est = P + 1;
        for (int s = 0; s < 3000 && est >= lb - slack; s++) { long x = 1 + (long)(rnd() % (uint64_t)(QK - 1)); idx2poly(x, b); encode(b, c); int w = 0; for (int j = 0; j < P; j++) w += c[j] != 0; if (w < est) est = w; }
        cand[t].d0 = est >= lb - slack ? est : -1;          /* upper estimate; exact value comes later */
    }
    qsort(cand, (size_t)ncand, sizeof(Cand), cmp_cand);
    /* 3. for the best few h of each block length: rows, pool, and a climb for every number of blocks */
    long maxrows = QK / (q - 1) + 2;
    rep = malloc((size_t)maxrows * sizeof(long)); wcls = malloc((size_t)maxrows); S = malloc((size_t)maxrows * sizeof(uint16_t)); act = malloc((size_t)maxrows * sizeof(uint32_t));
    pool_f = malloc((size_t)(want_pool + 1) * sizeof(long)); Wp = NULL; size_t Wp_cap = 0;
    int used_at_p = 0, lastp = -1; long job = 0;
    for (long t = 0; t < ncand; t++) {
        if (cand[t].d0 < 0) continue;
        if (cand[t].p != lastp) { lastp = cand[t].p; used_at_p = 0; }
        if (used_at_p >= top) continue;
        idx2poly(cand[t].h, H); P = cand[t].p; LAM = cand[t].lam; make_g();
        int lbp = LB[P * (MAXK + 1) + K];
        int d0 = build_w0();
        if (d0 < lbp - slack) continue;
        used_at_p++;
        if ((job++ % parts) != part) continue;
        build_rows();
        size_t need = (size_t)(want_pool + 1) * (size_t)nrows;
        if (need > Wp_cap) { free(Wp); Wp = malloc(need); Wp_cap = need; }
        build_pool(want_pool);
        printf("block q=%d k=%d p=%d lam=%d h=", q, K, P, LAM); for (int i = 0; i < K; i++) printf("%d,", H[i]);
        printf("1 d0=%d (table %d) rows=%ld pool=%d\n", d0, lbp, nrows, npool); fflush(stdout);
        if (npool < 2) continue;
        if (d0 > lbp) printf("RECORD-BLOCK q=%d n=%d k=%d d=%d table=%d\n", q, P, K, d0, lbp);
        for (int m = 2; m * P <= maxn && m < 64; m++) {
            int n = m * P, lb = LB[n * (MAXK + 1) + K], ub = UB[n * (MAXK + 1) + K];
            if (!lb) continue;
            int T = lb, d = 0, keep[64];
            for (int attempt = 0; attempt < 3 && d <= lb; attempt++) { int T2 = T; int dd = climb(m, &T2, ub, iters); if (dd > d) { d = dd; memcpy(keep, cols, sizeof cols); } if (d >= lb) T = d + 1; }
            memcpy(cols, keep, sizeof cols);
            const char *tag = d > lb ? "RECORD" : d == lb ? "TIE" : "below";
            printf("%s q=%d n=%d k=%d d=%d table=%d-%d  p=%d lam=%d blocks=%d", tag, q, n, K, d, lb, ub, P, LAM, m);
            if (d >= lb) { printf(" f="); for (int i = 0; i < m; i++) { printf("%s[", i ? " " : ""); print_poly(stdout, pool_f[cols[i]]); printf("]"); } }
            printf("\n"); fflush(stdout);
            if (d > lb || (write_ties && d == lb)) write_gen(outdir, m, d);
        }
    }
    return 0;
}
