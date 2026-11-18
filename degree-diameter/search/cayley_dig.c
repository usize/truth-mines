/*
 * cayley_dig.c: exhaustive search for large vertex-symmetric DIGRAPHS of out-degree 2 and small diameter.
 *
 * The table: "largest known vertex-symmetric digraphs" (out-degree d, diameter D), kept on the
 * Combinatorics Wiki and mirrored on Wikipedia; its out-degree-2 row dates from 1988 to 2008.
 *
 * The family: Cayley digraphs. Take a group G and two elements x, y. The vertices are the elements of
 * G and every vertex g has arcs to g*x and g*y. Such a digraph looks the same from every vertex, so
 * its diameter is the largest distance from the identity: ONE breadth-first search checks it.
 *
 * The groups: every split metacyclic group Z_n x| Z_m, elements (u, v), u in Z_m, v in Z_n,
 *        (u, v)(u', v') = (u + u' mod m,  v * a^u' + v' mod n),     a^m = 1 mod n,
 * which includes the cyclic groups (m = 1), products of two cycles (a = 1), dihedral groups and many
 * Frobenius groups. For each order N in a range, every factorisation N = n*m and every a is tried.
 *
 * Exhaustive: for each group, EVERY pair {x, y} is tested. So for these groups the answer is exact:
 * the largest N found for a diameter is the largest that any 2-generator Cayley digraph on a split
 * metacyclic group of order in the range can have.
 *
 * Usage: cayley_dig NMIN NMAX [DMAX] [-part i/n]     prints each new best per diameter with its recipe
 * Build: cc -O2 -o bin/cayley_dig cayley_dig.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 8192
static int n, m, a, N, apow[MAXN];
static int dist_[MAXN], queue_[MAXN];
static inline int mul(int g, int xu, int xv) {          /* g * (xu, xv) */
    int u = g / n, v = g % n;
    return ((u + xu) % m) * n + (int)(((long)v * apow[xu] + xv) % n);
}
/* eccentricity of the identity under generators x and y, or 0 if it exceeds limit or misses a vertex */
static int ecc(int x, int y, int limit) {
    int xu = x / n, xv = x % n, yu = y / n, yv = y % n, qh = 0, qt = 0, last = 0;
    memset(dist_, 0xff, (size_t)N * sizeof(int));
    dist_[0] = 0; queue_[qt++] = 0;
    while (qh < qt) {
        int g = queue_[qh++], dg = dist_[g];
        if (dg >= limit) break;
        int h = mul(g, xu, xv); if (dist_[h] < 0) { dist_[h] = dg + 1; queue_[qt++] = h; last = dg + 1; }
        h = mul(g, yu, yv);     if (dist_[h] < 0) { dist_[h] = dg + 1; queue_[qt++] = h; last = dg + 1; }
    }
    return qt == N ? last : 0;
}
static int gcd(int p, int q) { while (q) { int t = p % q; p = q; q = t; } return p; }

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: cayley_dig NMIN NMAX [DMAX] [-part i/n]\n"); return 2; }
    int nmin = atoi(argv[1]), nmax = atoi(argv[2]), dmax = 12, part = 0, parts = 1;
    for (int i = 3; i < argc; i++) { if (!strcmp(argv[i], "-part")) sscanf(argv[++i], "%d/%d", &part, &parts); else dmax = atoi(argv[i]); }
    int best[64], rn[64], rm[64], ra[64], rx[64], ry[64]; for (int i = 0; i < 64; i++) best[i] = 0;
    long groups = 0, pairs = 0;
    for (N = nmin; N <= nmax && N < MAXN; N++) {
        if ((N % parts) != part) continue;
        for (m = 1; m <= N; m++) {
            if (N % m) continue;
            n = N / m;
            for (a = 1; a < (n > 1 ? n : 2); a++) {
                if (n > 1 && gcd(a, n) != 1) continue;
                long p = 1; for (int i = 0; i < m; i++) p = p * a % n;
                if (n > 1 && p != 1) continue;
                if (m == 1 && a != 1) continue;
                /* skip a if a smaller generator of the same subgroup of units gives the same group */
                int dup = 0;
                if (n > 1) { long t = a; for (int j = 2; j < m && !dup; j++) { t = t * a % n; if (gcd(j, m) == 1 && t < a) dup = 1; } }
                if (dup) continue;
                apow[0] = 1 % n; for (int i = 1; i < m; i++) apow[i] = (int)((long)apow[i - 1] * a % n);
                groups++;
                int abelian = (a == 1 || m == 1 || n == 1);
                for (int x = 1; x < N; x++) {
                    if (!abelian) {                       /* x only needs one representative per conjugacy class */
                        int smallest = 1, xu = x / n, xv = x % n;
                        for (int g = 1; g < N && smallest; g++) {
                            int gu = g / n, gv = g % n, iu = (m - gu) % m, iv = (int)((long)(n - gv) % n * apow[iu] % n);
                            int t = mul(iu * n + iv, xu, xv);          /* g^-1 * x */
                            if (mul(t, gu, gv) < x) smallest = 0;      /* (g^-1 x) g */
                        }
                        if (!smallest) continue;
                    }
                    for (int y = abelian ? x + 1 : 1; y < N; y++) {
                        if (y == x) continue;
                        pairs++;
                        int e = ecc(x, y, dmax);
                        if (e && e < 64 && N > best[e]) { best[e] = N; rn[e] = n; rm[e] = m; ra[e] = a; rx[e] = x; ry[e] = y; }
                    }
                }
            }
        }
        if (N % 25 == 0) { fprintf(stderr, "order %d done;", N); for (int e = 5; e <= dmax; e++) if (best[e]) fprintf(stderr, " D%d:%d", e, best[e]); fprintf(stderr, "\n"); }
    }
    printf("done: orders %d..%d (part %d/%d), %ld groups, %ld generator pairs\n", nmin, nmax, part, parts, groups, pairs);
    for (int e = 1; e <= dmax; e++) if (best[e])
        printf("  diameter %d: largest order %d   group Z_%d x| Z_%d with a=%d, generators (%d,%d) and (%d,%d)\n",
               e, best[e], rn[e], rm[e], ra[e], rx[e] / rn[e], rx[e] % rn[e], ry[e] / rn[e], ry[e] % rn[e]);
    return 0;
}
