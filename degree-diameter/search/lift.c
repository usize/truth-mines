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
 * Build: cc -O2 -o bin/lift lift.c -lm      (-DWIDE: 128-bit words;  -DDIH: dihedral group)
 * Usage: lift -d DEG -b BASE -g CYCLE -k DIAM [-s seed] [-m moves_per_run] [-T t0] [-E t1]
 *             [-S seconds] [-o out.edges] [-q] [-R restarts] [-p prob_shift_move]
 *             [-w W]   score = W*(pairs beyond k) + (pairs at exactly k); default 0 = first count only
 *             [-H n]   kicks: after a descent, return to the run's best state, make 1..J random
 *                      changes, descend again; stop after n kicks in a row without progress (default 0)
 *             [-J j]   largest kick (default 2)   [-n moves] length of a kick's descent (default 4000000)
 *             [-h t]   starting temperature of a kick's descent (default 1.0)
 *             [-D p]   chance a move changes two things (default 0.25)   [-P s] heartbeat every s seconds
 *             [-C n]   every n-th move is a compound step (rewire two pairs, then try all g*g shift
 *                      combinations for the new pairs before judging); default 0 = never
 *             [-c t]   temperature for judging compound steps (default 1.5)
 *             [-B t]   basin hopping: accept a worse local optimum after a kick with probability
 *                      exp(-rise/t); default 0 = only accept one that is at least as good
 *             [-I file] start the first run from a saved state   [-O file] save the best state seen
 *             [-L file] append one line per climb: d b g k seed run final_score cpu_seconds
 *   Build with -DGEN and pass -G <group> for any small group (see build_group for the list).
 *   Build with -DDIH for the dihedral group of order g instead of the cyclic group
 *   (binary "liftd"); -x dih / -x cyc just asserts which build you are running.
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

/* THE GROUP. Three builds of this file:
     default   positions on a cycle Z_g; a pair's label s means "add s" (one bit rotation)
     -DDIH     the dihedral group of order g (rotations and reflections), two half-words
     -DGEN     ANY group of order <= the word size, given with -G; "multiply by s on the right"
               is a permutation of the bits, done with one table lookup per byte of the word.
   Groups whose elements do not commute avoid a waste that commuting shifts force: two walks
   that use the same edges in a different order no longer have to end at the same vertex. */
#ifdef DIH
#define dih 1
#else
#define dih 0
#endif
static int hn = 0;                           /* hn = g/2 when dihedral */
static mask_t HM;                            /* low hn bits */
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
#else
static inline mask_t rot(mask_t x, int s) {
    if (!dih) return s ? (((x << s) | (x >> (g - s))) & GM) : x;
    mask_t A = x & HM, B = (x >> hn) & HM;
    if (s < hn) {                            /* rotation: r^p -> r^(p+s),  r^p f -> r^(p-s) f */
        int t = s ? hn - s : 0;
        if (s) { A = ((A << s) | (A >> (hn - s))) & HM; B = ((B << t) | (B >> (hn - t))) & HM; }
        return A | (B << hn);
    } else {                                 /* reflection r^t f: r^p -> r^(p+t) f,  r^p f -> r^(p-t) */
        int t = s - hn, u = t ? hn - t : 0;
        mask_t A2 = t ? (((B << u) | (B >> (hn - u))) & HM) : B;
        mask_t B2 = t ? (((A << t) | (A >> (hn - t))) & HM) : A;
        return A2 | (B2 << hn);
    }
}
static inline int ginv(int s) { if (!dih) return (g - s) % g; return s < hn ? (hn - s) % hn : s; }
static inline int gmul(int e, int s) {       /* product e*s as an element index (used to write the edge list) */
    if (!dih) return (e + s) % g;
    if (e < hn) return s < hn ? (e + s) % hn : hn + (e + s - hn) % hn;
    int p = e - hn;
    return s < hn ? hn + ((p - s) % hn + hn) % hn : ((p - (s - hn)) % hn + hn) % hn;
}
#endif
static inline int random_involution(void);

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

#ifdef GEN
/* A half-edge joined to itself needs a label of order 2. If the group has none, the label is the
   identity, which makes it an unused half-edge: that vertex simply has one neighbour fewer. The
   problem allows this (the degree only has to be AT MOST d), and it lets odd shapes exist. */
static inline int random_involution(void) { return n_invol ? INVOL[rint_(n_invol)] : 0; }
#define HAS_INVOL 1
#define MANY_INVOL (n_invol > 1)
#else
static inline int random_involution(void) { if (!dih) return g / 2; return (!(hn & 1) && rint_(hn + 1) == 0) ? hn / 2 : hn + rint_(hn); }
#define HAS_INVOL (dih || !(g & 1))
#define MANY_INVOL (dih)
#endif
static void random_state(void) {
    int perm[MAXD];
    for (int i = 0; i < D; i++) perm[i] = i;
    for (int i = D - 1; i > 0; i--) { int j = rint_(i + 1); int t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
    int i = 0;
    if (D & 1) { int a = perm[0]; mate[a] = a; volt[a] = random_involution(); i = 1; }
    for (; i + 1 < D; i += 2) {
        int a = perm[i], c = perm[i + 1], s = rint_(g);
        mate[a] = c; mate[c] = a; volt[a] = s; volt[c] = ginv(s);
    }
    for (int j = 0; j < b; j++) { order[j] = j; src_unreached[j] = 0; }
}

static void write_edges(const char *path) {
    FILE *f = fopen(path, "w"); if (!f) { perror(path); return; }
    for (int a = 0; a < D; a++) {
        int i = a / d, j = mate[a] / d, s = volt[a];
        for (int x = 0; x < g; x++) {
            long u = (long)i * g + x, v = (long)j * g + gmul(x, s);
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


#ifdef GEN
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
#endif

/* A state file is the whole description of a graph in this family:
   first line "d b g", then one line per dart: "mate shift". */
static void write_state(const char *path, const int *m, const int *v) {
    FILE *f = fopen(path, "w"); if (!f) { perror(path); return; }
    fprintf(f, "%d %d %d\n", d, b, g);
    for (int a = 0; a < D; a++) fprintf(f, "%d %d\n", m[a], v[a]);
    fclose(f);
}
static int read_state(const char *path) {
    FILE *f = fopen(path, "r"); if (!f) { perror(path); return 0; }
    int dd, bb, gg;
    if (fscanf(f, "%d %d %d", &dd, &bb, &gg) != 3 || dd != d || bb != b || gg != g) { fprintf(stderr, "state file %s is for a different shape\n", path); fclose(f); return 0; }
    for (int a = 0; a < D; a++) if (fscanf(f, "%d %d", &mate[a], &volt[a]) != 2) { fprintf(stderr, "state file too short\n"); fclose(f); return 0; }
    fclose(f);
    for (int a = 0; a < D; a++) {
        int c = mate[a];
        if (c < 0 || c >= D || mate[c] != a || volt[c] != ginv(volt[a])) { fprintf(stderr, "state file is inconsistent at dart %d\n", a); return 0; }
    }
    for (int j = 0; j < b; j++) { order[j] = j; src_unreached[j] = 0; }
    return 1;
}

typedef struct { int dart[12], m[12], v[12], n; } Undo;
static inline void save(Undo *u, int a) { u->dart[u->n] = a; u->m[u->n] = mate[a]; u->v[u->n] = volt[a]; u->n++; }
static inline void restore(Undo *u) { for (int i = u->n - 1; i >= 0; i--) { mate[u->dart[i]] = u->m[i]; volt[u->dart[i]] = u->v[i]; } }
static inline void join(int a, int c, int s) { mate[a] = c; mate[c] = a; volt[a] = s; volt[c] = ginv(s); }
static inline void semi(int a) { mate[a] = a; volt[a] = random_involution(); }

/* propose a random change; returns 0 if nothing was changed */
static double p_double = 0.25;
static int propose(Undo *u, double p_volt) {
    u->n = 0;
    if (rdbl() < p_volt) {                        /* change one shift (sometimes two at once) */
        int a = rint_(D);
        if (mate[a] == a) { if (!MANY_INVOL) return 0; int s2 = random_involution(); if (s2 == volt[a]) return 0; save(u, a); volt[a] = s2; return 1; }
        int c = mate[a], s = rint_(g); if (s == volt[a]) return 0;
        save(u, a); save(u, c); join(a, c, s);
        if (rdbl() < p_double) {
            int a3 = rint_(D), c3 = mate[a3];
            if (a3 != c3 && a3 != a && a3 != c) { save(u, a3); save(u, c3); join(a3, c3, rint_(g)); }
        }
        return 1;
    }
    int a = rint_(D), a2 = mate[a];
    if (HAS_INVOL && a != a2 && rdbl() < 0.02) {   /* split a pair into two semi-edges */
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

/* The compound step: "rewire, re-tune, then judge".
   A plain rewiring is judged with shifts that were tuned for the old wiring, so it nearly always
   looks terrible, and the climber ends up frozen in whatever wiring it had after the first minute.
   Here we swap the partners of two pairs and then try EVERY combination of shifts for the two new
   pairs (g*g candidates, each cut short as soon as it is no better than the best so far), and only
   then decide. Returns the new score, or -1 if the step was not taken. */
static long compound_step(long cur, long slack, long *far_out) {
    int a = rint_(D), a2 = mate[a]; if (a == a2) return -1;
    int c = rint_(D); if (c == a || c == a2) return -1;
    int c2 = mate[c]; if (c == c2) return -1;
    Undo u; u.n = 0;
    save(&u, a); save(&u, a2); save(&u, c); save(&u, c2);
    long bound = cur + slack + 1, bestv = bound, bestfar = 0; int b1 = -1, b2 = -1;
    for (int v1 = 0; v1 < g; v1++) {
        for (int v2 = 0; v2 < g; v2++) {
            join(a, c2, v1); join(c, a2, v2);
            long sc = eval(bestv - 1, 0);
            if (sc < bestv) { bestv = sc; bestfar = last_far; b1 = v1; b2 = v2; }
        }
    }
    if (b1 < 0) { restore(&u); return -1; }
    join(a, c2, b1); join(c, a2, b2);
    *far_out = bestfar;
    return bestv;
}

int main(int argc, char **argv) {
    const char *out = NULL; uint64_t seed = 1; long moves = 3000000; double T0 = 3.0, T1 = 0.25, Trh = 1.0, seconds = 60, p_volt = 0.5; const char *init_path = NULL, *dump_path = NULL, *runlog_path = NULL, *gspec = NULL; int quiet = 0, restarts = 1000000, reheats = 0, kick_size = 2; long kick_moves = 4000000; double progress = 0, next_report = 0, Tb = 0, Tc = 1.5; long comp_every = 0, comp_tried = 0, comp_taken = 0;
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
        else if (!strcmp(argv[i], "-P")) { progress = atof(argv[++i]); next_report = progress; }
        else if (!strcmp(argv[i], "-H")) reheats = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-J")) kick_size = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-B")) Tb = atof(argv[++i]);
        else if (!strcmp(argv[i], "-C")) comp_every = atol(argv[++i]);
        else if (!strcmp(argv[i], "-c")) Tc = atof(argv[++i]);
        else if (!strcmp(argv[i], "-I")) init_path = argv[++i];
        else if (!strcmp(argv[i], "-O")) dump_path = argv[++i];
        else if (!strcmp(argv[i], "-L")) runlog_path = argv[++i];
        else if (!strcmp(argv[i], "-G")) gspec = argv[++i];
        else if (!strcmp(argv[i], "-x")) { if (strcmp(argv[++i], dih ? "dih" : "cyc")) { fprintf(stderr, "this build is for the %s group\n", dih ? "dihedral (-x dih)" : "cyclic (-x cyc)"); return 2; } }
        else if (!strcmp(argv[i], "-n")) kick_moves = atol(argv[++i]);
        else if (!strcmp(argv[i], "-h")) Trh = atof(argv[++i]);
        else if (!strcmp(argv[i], "-D")) p_double = atof(argv[++i]);
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    D = d * b;
#ifdef GEN
    if (!gspec) { fprintf(stderr, "this build needs -G <group>\n"); return 2; }
    seed_rng(seed); build_group(gspec);
    if ((D & 1) && n_invol == 0 && !quiet) printf("note: odd number of half-edges and no element of order 2: one half-edge per start stays unused\n");
#else
    if (gspec) { fprintf(stderr, "-G needs the -DGEN build\n"); return 2; }
    if ((D & 1) && (g & 1)) { fprintf(stderr, "d*b is odd and g is odd: no such regular graph\n"); return 2; }
    if (dih && (g & 1)) { fprintf(stderr, "a dihedral group has even order\n"); return 2; }
#endif
    if (g < 1 || g > MAXCYCLE || b > MAXB || d > 16) { fprintf(stderr, "need 1 <= g <= %d, b <= %d, d <= 16\n", MAXCYCLE, MAXB); return 2; }
    GM = g == MAXCYCLE ? ~(mask_t)0 : ((((mask_t)1) << g) - 1);
    hn = g / 2; HM = (((mask_t)1) << hn) - 1;
    seed_rng(seed);
    if (!quiet) printf("config: degree %d, base %d, group %s of order %d, vertices %d, target diameter %d, seed %llu\n", d, b, gspec ? gspec : (dih ? "dihedral" : "cyclic"), g, b * g, kdiam, (unsigned long long)seed);
    clock_t t_begin = clock();
    long best_ever = -1, evals = 0;
    static int best_mate[MAXD], best_volt[MAXD], ever_mate[MAXD], ever_volt[MAXD];
    for (int run = 0; run < restarts; run++) {
        if (run == 0 && init_path) { if (!read_state(init_path)) return 2; } else random_state();
        long cur = eval(1L << 60, 1), far = last_far, best = far;
        if (run == 0 && init_path && !quiet) printf("loaded %s: score %ld\n", init_path, far);
        memcpy(best_mate, mate, sizeof(int) * (size_t)D); memcpy(best_volt, volt, sizeof(int) * (size_t)D);
        qsort(order, (size_t)b, sizeof(int), cmp_order);
        int out_of_time = 0, stale = 0;
        /* Cycle 0 is a descent from a random (or loaded) start. Every later cycle is a "kick":
           take the current basin state, make a few random changes whatever they cost, and descend
           again. The local optimum reached becomes the new basin state if it is at least as good,
           or, with probability exp(-rise/Tb), even if it is a little worse ("basin hopping": the
           climb is allowed to wander between nearby local optima instead of sitting in one).
           The best state of the run is kept separately. Give up on this start after `reheats`
           kicks in a row without a new best. */
        static int basin_mate[MAXD], basin_volt[MAXD], cyc_mate[MAXD], cyc_volt[MAXD];
        long basin_val = far;
        memcpy(basin_mate, mate, sizeof(int) * (size_t)D); memcpy(basin_volt, volt, sizeof(int) * (size_t)D);
        for (int cycle = 0; best > 0 && !out_of_time && (cycle == 0 || stale < reheats); cycle++) {
            double T = T0; long n_moves = moves;
            if (cycle > 0) {
                memcpy(mate, basin_mate, sizeof(int) * (size_t)D); memcpy(volt, basin_volt, sizeof(int) * (size_t)D);
                int kicks = 1 + rint_(kick_size);
                for (int q = 0; q < kicks; ) { Undo u; if (propose(&u, p_volt)) q++; }
                cur = eval(1L << 60, 1); far = last_far; qsort(order, (size_t)b, sizeof(int), cmp_order);
                T = Trh; n_moves = kick_moves;
            }
            double cool = pow(T1 / T, 1.0 / (double)n_moves);
            long cyc_val = far;
            memcpy(cyc_mate, mate, sizeof(int) * (size_t)D); memcpy(cyc_volt, volt, sizeof(int) * (size_t)D);
            for (long it = 0; it < n_moves && cyc_val > 0; it++, T *= cool) {
                Undo u;
                if (comp_every && it % comp_every == 0) {
                    long fo = 0, nw = compound_step(cur, (long)floor(-Tc * log(rdbl())), &fo);
                    evals += (long)g * g; comp_tried++;
                    if (nw >= 0) {
                        cur = nw; far = fo; comp_taken++;
                        if (far < cyc_val) { cyc_val = far; memcpy(cyc_mate, mate, sizeof(int) * (size_t)D); memcpy(cyc_volt, volt, sizeof(int) * (size_t)D); }
                        eval(1L << 60, 1); qsort(order, (size_t)b, sizeof(int), cmp_order);
                    }
                    continue;
                }
                if (!propose(&u, p_volt)) continue;
                long slack = (long)floor(-T * log(rdbl()));       /* largest rise we would accept this time */
                long nw = eval(cur + slack, 0); evals++;
                if (nw <= cur + slack) {
                    cur = nw; far = last_far;
                    if (far < cyc_val) { cyc_val = far; memcpy(cyc_mate, mate, sizeof(int) * (size_t)D); memcpy(cyc_volt, volt, sizeof(int) * (size_t)D); }
                    if ((it & 0x3ff) == 0) { eval(1L << 60, 1); qsort(order, (size_t)b, sizeof(int), cmp_order); }
                } else restore(&u);
                if ((it & 0xfff) == 0) {
                    double el = (double)(clock() - t_begin) / CLOCKS_PER_SEC;
                    if (el > seconds) { out_of_time = 1; break; }
                    if (progress > 0 && el >= next_report) {       /* a heartbeat for long runs */
                        printf("  t=%.0fs run %d cycle %d basin %ld this-descent %ld now %ld best-this-run %ld evals %ld compound %ld/%ld\n", el, run, cycle, basin_val, cyc_val, far, best, evals, comp_taken, comp_tried);
                        fflush(stdout); next_report = el + progress;
                    }
                }
            }
            if (cycle == 0 || cyc_val <= basin_val || (Tb > 0 && rdbl() < exp(-(double)(cyc_val - basin_val) / Tb))) {
                basin_val = cyc_val; memcpy(basin_mate, cyc_mate, sizeof(int) * (size_t)D); memcpy(basin_volt, cyc_volt, sizeof(int) * (size_t)D);
            }
            if (cyc_val < best) { best = cyc_val; stale = 0; memcpy(best_mate, cyc_mate, sizeof(int) * (size_t)D); memcpy(best_volt, cyc_volt, sizeof(int) * (size_t)D); if (dump_path && best < (best_ever < 0 ? (1L << 60) : best_ever)) write_state(dump_path, best_mate, best_volt); }
            else if (cycle > 0) stale++;
        }
        far = best;
        if (best == 0) { memcpy(mate, best_mate, sizeof(int) * (size_t)D); memcpy(volt, best_volt, sizeof(int) * (size_t)D); }
        if (runlog_path) {                        /* one line per climb: where did it end? */
            FILE *rl = fopen(runlog_path, "a");
            if (rl) { fprintf(rl, "%d %d %d %d %llu %d %ld %.1f\n", d, b, g, kdiam, (unsigned long long)seed, run, best, (double)(clock() - t_begin) / CLOCKS_PER_SEC); fclose(rl); }
        }
        if (best_ever < 0 || best < best_ever) { best_ever = best; memcpy(ever_mate, best_mate, sizeof(int) * (size_t)D); memcpy(ever_volt, best_volt, sizeof(int) * (size_t)D); if (dump_path) write_state(dump_path, ever_mate, ever_volt); if (!quiet) { printf("run %d: best score %ld  (%.1fs, %ld evals)\n", run, best, (double)(clock() - t_begin) / CLOCKS_PER_SEC, evals); fflush(stdout); } }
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
