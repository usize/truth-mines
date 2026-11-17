/*
 * lift.c: hill-climbing for "cyclic lifts", graphs with a built-in rotation symmetry.
 *
 * THE SHAPE OF THE GRAPH
 *   Pick a small "base" of b vertices and a cycle length g (at most 64).
 *   The real graph has b * g vertices, written (i, x): base vertex i, position x on the cycle.
 *   Every base vertex has d "darts" (half-edges). Darts are joined in pairs, and each pair
 *   carries a shift s:   a pair joining base vertices i and j with shift s means
 *        (i, x) ~ (j, x + s mod g)      for every x.
 *   A dart may also be joined to itself (a "semi-edge", only when g is even):
 *        (i, x) ~ (i, x + g/2).
 *   So a handful of numbers (who is paired with whom, and the shifts) describes the whole
 *   graph, every vertex has degree at most d, and rotating x by one is always a symmetry.
 *
 * THE SCORE
 *   score = number of ordered pairs (u, v) with distance(u, v) > k.    score 0 <=> diameter <= k.
 *   Because of the rotation symmetry it is enough to search from the b vertices (i, 0).
 *   The set of positions reached in base vertex j is ONE 64-bit word, and following a pair
 *   with shift s is ONE bit rotation. A full evaluation is about 3*k*b*b such operations:
 *   a few microseconds. That speed is the whole reason this family is good to climb in.
 *
 * THE CLIMB (simulated annealing)
 *   Moves: change one shift, or re-pair two pairs of darts. Accept if the score does not
 *   rise; accept a rise sometimes, less often as the temperature falls. Evaluation stops
 *   early as soon as a move is certain to be rejected.
 *
 * Output: a plain edge list. It counts only after verify/verify confirms it.
 *
 * Build: cc -O2 -o bin/lift lift.c -lm
 * Usage: lift -d DEG -b BASE -g CYCLE -k DIAM [-s seed] [-m moves_per_run] [-T t0] [-E t1]
 *             [-S seconds] [-o out.edges] [-q] [-R restarts] [-p prob_shift_move]
 *             [-w W]   score = W*(pairs beyond k) + (pairs at exactly k); default 0 = first count only
 *             [-H n]   reheats per start: go back to the run's best state and cool again (default 0)
 *             [-h t]   reheat temperature (default 1.0)      [-D p] chance a move changes two things (default 0.25)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>

#define MAXB 256
#define MAXD (MAXB * 16)

/* One word per base vertex holds the cycle positions reached so far.
   Normal build: 64-bit words (cycle <= 64). Build with -DWIDE for 128-bit words (cycle <= 128). */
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
static int order[MAXB];          /* sources, worst first, so bad moves are rejected early */
static long src_unreached[MAXB];

static uint64_t rs[4];
static inline uint64_t rotl64(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static inline uint64_t rnd(void) {
    uint64_t r = rotl64(rs[1] * 5, 7) * 9, t = rs[1] << 17;
    rs[2] ^= rs[0]; rs[3] ^= rs[1]; rs[1] ^= rs[2]; rs[0] ^= rs[3]; rs[2] ^= t; rs[3] = rotl64(rs[3], 45);
    return r;
}
static void seed_rng(uint64_t s) {
    for (int i = 0; i < 4; i++) { s += 0x9e3779b97f4a7c15ull; uint64_t z = s; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull; z = (z ^ (z >> 27)) * 0x94d049bb133111ebull; rs[i] = z ^ (z >> 31); }
}
static inline int rint_(int n) { return (int)(rnd() % (uint64_t)n); }
static inline double rdbl(void) { return ((double)(rnd() >> 11) + 0.5) * (1.0 / 9007199254740992.0); }

static inline mask_t rot(mask_t x, int s) { return s ? (((x << s) | (x >> (g - s))) & GM) : x; }

/* score = W * (ordered pairs farther apart than k) + (ordered pairs at distance exactly k).
   With W = 0 the score is just the first count. The second count is a tie-breaker that
   rewards graphs that spread out fast, which keeps the climb moving on plateaus.
   Stops early once the score exceeds limit. last_far holds the first count after a full run. */
static long W = 0, last_far = 0;
static long eval(long limit, int record) {
    long total = 0, far = 0;
    mask_t R[MAXB], F[MAXB], N[MAXB];
    for (int si = 0; si < b; si++) {
        int src = order[si];
        memset(R, 0, sizeof(mask_t) * (size_t)b); memset(F, 0, sizeof(mask_t) * (size_t)b);
        R[src] = F[src] = 1;
        int reached = 1, reached_before = 1;
        for (int t = 0; t < kdiam; t++) {
            reached_before = reached;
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
            if (!any) { reached_before = reached; break; }
        }
        long u = (long)b * g - reached;
        if (record) src_unreached[src] = u;
        far += u;
        total += W ? W * u + (reached - reached_before) : u;
        if (total > limit) return total;
    }
    last_far = far;
    return total;
}
static int cmp_order(const void *x, const void *y) {
    long a = src_unreached[*(const int *)x], c = src_unreached[*(const int *)y];
    return (a < c) - (a > c);
}

static void random_state(void) {
    int perm[MAXD];
    for (int i = 0; i < D; i++) perm[i] = i;
    for (int i = D - 1; i > 0; i--) { int j = rint_(i + 1); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
    int i = 0;
    if (D & 1) { int a = perm[0]; mate[a] = a; volt[a] = g / 2; i = 1; }
    for (; i + 1 < D; i += 2) {
        int a = perm[i], c = perm[i + 1], s = rint_(g);
        mate[a] = c; mate[c] = a; volt[a] = s; volt[c] = (g - s) % g;
    }
    for (int j = 0; j < b; j++) { order[j] = j; src_unreached[j] = 0; }
}

static void write_edges(const char *path) {
    FILE *f = fopen(path, "w"); if (!f) { perror(path); return; }
    for (int a = 0; a < D; a++) {
        int i = a / d, j = mate[a] / d, s = volt[a];
        for (int x = 0; x < g; x++) {
            long u = (long)i * g + x, v = (long)j * g + (x + s) % g;
            if (u < v) fprintf(f, "%ld %ld\n", u, v);     /* loops dropped; repeats are harmless to the checker */
        }
    }
    fclose(f);
}
static void print_state(FILE *f) {
    fprintf(f, "  pairs (base i, base j, shift): ");
    for (int a = 0; a < D; a++) if (mate[a] >= a) {
        if (mate[a] == a) fprintf(f, "(%d,%d,%d semi) ", a / d, a / d, volt[a]);
        else fprintf(f, "(%d,%d,%d) ", a / d, mate[a] / d, volt[a]);
    }
    fprintf(f, "\n");
}

typedef struct { int dart[12], m[12], v[12], n; } Undo;
static inline void save(Undo *u, int a) { u->dart[u->n] = a; u->m[u->n] = mate[a]; u->v[u->n] = volt[a]; u->n++; }
static inline void restore(Undo *u) { for (int i = u->n - 1; i >= 0; i--) { mate[u->dart[i]] = u->m[i]; volt[u->dart[i]] = u->v[i]; } }
static inline void join(int a, int c, int s) { mate[a] = c; mate[c] = a; volt[a] = s; volt[c] = (g - s) % g; }
static inline void semi(int a) { mate[a] = a; volt[a] = g / 2; }

/* propose a random change; returns 0 if nothing was changed */
static double p_double = 0.25;
static int propose(Undo *u, double p_volt) {
    u->n = 0;
    if (rdbl() < p_volt) {                        /* change one shift (sometimes two at once) */
        int a = rint_(D); if (mate[a] == a) return 0;
        int c = mate[a], s = rint_(g); if (s == volt[a]) return 0;
        save(u, a); save(u, c); join(a, c, s);
        if (rdbl() < p_double) {
            int a3 = rint_(D), c3 = mate[a3];
            if (a3 != c3 && a3 != a && a3 != c) { save(u, a3); save(u, c3); join(a3, c3, rint_(g)); }
        }
        return 1;
    }
    int a = rint_(D), a2 = mate[a];
    if (!(g & 1) && a != a2 && rdbl() < 0.02) {   /* split a pair into two semi-edges */
        save(u, a); save(u, a2); semi(a); semi(a2); return 1;
    }
    int c = rint_(D); if (c == a || c == a2) return 0;
    int c2 = mate[c];
    if (a != a2 && c != c2) {                     /* two ordinary pairs: swap partners, keep each dart's shift */
        int va = volt[a], vc = volt[c];
        save(u, a); save(u, a2); save(u, c); save(u, c2);
        if (rdbl() < p_double) va = rint_(g);     /* sometimes also give a new pair a fresh shift */
        if (rdbl() < p_double) vc = rint_(g);
        join(a, c2, va); join(c, a2, vc); return 1;
    }
    if (a == a2 && c == c2) {                     /* two semi-edges become one pair */
        save(u, a); save(u, c); join(a, c, rint_(g)); return 1;
    }
    if (a == a2) {                                /* semi-edge takes a partner; the jilted dart becomes a semi-edge */
        save(u, a); save(u, c); save(u, c2); join(a, c, rint_(g)); semi(c2); return 1;
    }
    save(u, c); save(u, a); save(u, a2); join(c, a, rint_(g)); semi(a2); return 1;
}

int main(int argc, char **argv) {
    const char *out = NULL; uint64_t seed = 1; long moves = 3000000; double T0 = 3.0, T1 = 0.25, Trh = 1.0, seconds = 60, p_volt = 0.5; int quiet = 0, restarts = 1000000, reheats = 0;
    d = 3; b = 13; g = 16; kdiam = 7;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-d")) d = atoi(argv[++i]); else if (!strcmp(argv[i], "-b")) b = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-g")) g = atoi(argv[++i]); else if (!strcmp(argv[i], "-k")) kdiam = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-s")) seed = strtoull(argv[++i], NULL, 10); else if (!strcmp(argv[i], "-m")) moves = atol(argv[++i]);
        else if (!strcmp(argv[i], "-T")) T0 = atof(argv[++i]); else if (!strcmp(argv[i], "-E")) T1 = atof(argv[++i]);
        else if (!strcmp(argv[i], "-S")) seconds = atof(argv[++i]); else if (!strcmp(argv[i], "-o")) out = argv[++i];
        else if (!strcmp(argv[i], "-q")) quiet = 1; else if (!strcmp(argv[i], "-R")) restarts = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-p")) p_volt = atof(argv[++i]);
        else if (!strcmp(argv[i], "-w")) W = atol(argv[++i]);
        else if (!strcmp(argv[i], "-H")) reheats = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-h")) Trh = atof(argv[++i]);
        else if (!strcmp(argv[i], "-D")) p_double = atof(argv[++i]);
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    D = d * b;
    if (g < 1 || g > MAXCYCLE || b > MAXB || d > 16) { fprintf(stderr, "need 1 <= g <= %d, b <= %d, d <= 16\n", MAXCYCLE, MAXB); return 2; }
    if ((D & 1) && (g & 1)) { fprintf(stderr, "d*b is odd and g is odd: no such regular graph\n"); return 2; }
    GM = g == MAXCYCLE ? ~(mask_t)0 : ((((mask_t)1) << g) - 1);
    seed_rng(seed);
    if (!quiet) printf("config: degree %d, base %d, cycle %d, vertices %d, target diameter %d, seed %llu\n", d, b, g, b * g, kdiam, (unsigned long long)seed);
    clock_t t_begin = clock();
    long best_ever = -1, evals = 0;
    static int best_mate[MAXD], best_volt[MAXD];
    for (int run = 0; run < restarts; run++) {
        random_state();
        long cur = eval(1L << 60, 1), far = last_far, best = far;
        memcpy(best_mate, mate, sizeof(int) * (size_t)D); memcpy(best_volt, volt, sizeof(int) * (size_t)D);
        qsort(order, (size_t)b, sizeof(int), cmp_order);
        int out_of_time = 0;
        for (int cycle = 0; cycle <= reheats && far > 0 && !out_of_time; cycle++) {
            double T = T0; long n_moves = moves;
            if (cycle > 0) {                     /* reheat: back to the best state of this run, warm it up a little */
                memcpy(mate, best_mate, sizeof(int) * (size_t)D); memcpy(volt, best_volt, sizeof(int) * (size_t)D);
                cur = eval(1L << 60, 1); far = last_far; qsort(order, (size_t)b, sizeof(int), cmp_order);
                T = Trh; n_moves = moves / 2;
            }
            double cool = pow(T1 / T, 1.0 / (double)n_moves);
            for (long it = 0; it < n_moves && far > 0; it++, T *= cool) {
                Undo u;
                if (!propose(&u, p_volt)) continue;
                long slack = (long)floor(-T * log(rdbl()));       /* largest rise we would accept this time */
                long nw = eval(cur + slack, 0); evals++;
                if (nw <= cur + slack) {
                    cur = nw; far = last_far;
                    if (far < best) { best = far; memcpy(best_mate, mate, sizeof(int) * (size_t)D); memcpy(best_volt, volt, sizeof(int) * (size_t)D); }
                    if ((it & 0x3ff) == 0) { eval(1L << 60, 1); qsort(order, (size_t)b, sizeof(int), cmp_order); }
                } else restore(&u);
                if ((it & 0xfff) == 0 && (double)(clock() - t_begin) / CLOCKS_PER_SEC > seconds) { out_of_time = 1; break; }
            }
        }
        if (best_ever < 0 || best < best_ever) { best_ever = best; if (!quiet) { printf("run %d: best score %ld  (%.1fs, %ld evals)\n", run, best, (double)(clock() - t_begin) / CLOCKS_PER_SEC, evals); fflush(stdout); } }
        if (far == 0) {
            printf("FOUND score 0: degree %d base %d cycle %d vertices %d diameter<=%d seed %llu run %d time %.1fs evals %ld\n",
                d, b, g, b * g, kdiam, (unsigned long long)seed, run, (double)(clock() - t_begin) / CLOCKS_PER_SEC, evals);
            print_state(stdout);
            if (out) { write_edges(out); printf("  edge list written to %s (unverified until verify/verify says so)\n", out); }
            return 0;
        }
        if (out_of_time || (double)(clock() - t_begin) / CLOCKS_PER_SEC > seconds) break;
    }
    printf("NOTFOUND best score %ld: degree %d base %d cycle %d vertices %d diameter<=%d seed %llu time %.1fs evals %ld\n",
        best_ever, d, b, g, b * g, kdiam, (unsigned long long)seed, (double)(clock() - t_begin) / CLOCKS_PER_SEC, evals);
    return 1;
}
