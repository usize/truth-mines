/*
 * topup.c: try to add vertices to a finished graph without raising degree or diameter.
 *
 * In a graph where every vertex already has the maximum degree, the only way to add a vertex is
 * to SPLIT an edge u-v into u-w-v. The new vertex w has one free link. So:
 *
 *   mode 1 (default):  split two edges and join the two new vertices to each other   (+2 vertices)
 *   mode -single:      split one edge and leave the new vertex with degree 2         (+1 vertex)
 *
 * Every candidate is checked exactly: is every pair still within k steps? Nearly all candidates
 * fail at the first breadth-first search (from a new vertex), so the whole scan of all pairs of
 * edges takes seconds for a graph with a few hundred vertices.
 *
 * Usage: topup -k DIAM [-single] [-o out.edges] graph.edges
 * Build: cc -O2 -o bin/topup topup.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 20000
#define MAXDEG 20
static int n, m, deg[MAXN + 4], adj[MAXN + 4][MAXDEG];
static int eu[MAXN * MAXDEG / 2], ev[MAXN * MAXDEG / 2];
static int dist[MAXN + 4], queue[MAXN + 4];

/* eccentricity of s in the current graph on nn vertices, stopping early once it exceeds limit */
static int ecc(int s, int nn, int limit) {
    for (int i = 0; i < nn; i++) dist[i] = -1;
    int qh = 0, qt = 0; dist[s] = 0; queue[qt++] = s;
    while (qh < qt) {
        int u = queue[qh++], du = dist[u];
        if (du >= limit) break;
        for (int i = 0; i < deg[u]; i++) { int v = adj[u][i]; if (dist[v] < 0) { dist[v] = du + 1; queue[qt++] = v; } }
    }
    return qt == nn ? dist[queue[qt - 1]] : limit + 1;
}
static void replace(int u, int from, int to) { for (int i = 0; i < deg[u]; i++) if (adj[u][i] == from) { adj[u][i] = to; return; } }

int main(int argc, char **argv) {
    int k = 0, single = 0, verbose = 0; long best_far = 1L << 60; const char *path = NULL, *out = NULL;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-k")) k = atoi(argv[++i]); else if (!strcmp(argv[i], "-single")) single = 1;
        else if (!strcmp(argv[i], "-o")) out = argv[++i]; else if (!strcmp(argv[i], "-v")) verbose = 1; else path = argv[i];
    }
    if (!path || k <= 0) { fprintf(stderr, "usage: topup -k DIAM [-single] [-o out.edges] graph.edges\n"); return 2; }
    FILE *f = fopen(path, "r"); if (!f) { perror(path); return 2; }
    int a, b_;
    while (fscanf(f, "%d %d", &a, &b_) == 2) {
        if (a == b_) continue;
        if (a >= MAXN || b_ >= MAXN) { fprintf(stderr, "vertex label too large\n"); return 2; }
        int dup = 0; for (int i = 0; i < deg[a]; i++) if (adj[a][i] == b_) dup = 1;
        if (dup) continue;
        adj[a][deg[a]++] = b_; adj[b_][deg[b_]++] = a;
        eu[m] = a; ev[m] = b_; m++;
        if (a + 1 > n) n = a + 1;
        if (b_ + 1 > n) n = b_ + 1;
    }
    fclose(f);
    int d0 = 0; for (int s = 0; s < n; s++) { int e = ecc(s, n, k + 5); if (e > d0) d0 = e; }
    printf("graph: %d vertices, %d edges, diameter %d\n", n, m, d0);
    if (d0 > k) { printf("the starting graph already exceeds diameter %d\n", k); return 1; }

    long tried = 0, pass_first = 0, found = 0;
    for (int e1 = 0; e1 < m; e1++) {
        int u1 = eu[e1], v1 = ev[e1], w1 = n;
        /* split e1 */
        replace(u1, v1, w1); replace(v1, u1, w1); deg[w1] = 2; adj[w1][0] = u1; adj[w1][1] = v1;
        if (single) {
            tried++;
            int ok = ecc(w1, n + 1, k) <= k;
            if (ok) { pass_first++; for (int s = 0; s < n && ok; s++) if (ecc(s, n + 1, k) > k) ok = 0; }
            if (ok) {
                found++; printf("FOUND +1: split edge %d-%d\n", u1, v1);
                if (out) { FILE *o = fopen(out, "w"); for (int x = 0; x <= n; x++) for (int i = 0; i < deg[x]; i++) if (x < adj[x][i]) fprintf(o, "%d %d\n", x, adj[x][i]); fclose(o); printf("  written to %s\n", out); return 0; }
            }
        } else {
            for (int e2 = e1 + 1; e2 < m; e2++) {
                int u2 = eu[e2], v2 = ev[e2], w2 = n + 1;
                tried++;
                replace(u2, v2, w2); replace(v2, u2, w2); deg[w2] = 3; adj[w2][0] = u2; adj[w2][1] = v2; adj[w2][2] = w1;
                adj[w1][2] = w2; deg[w1] = 3;
                int ok = ecc(w1, n + 2, k) <= k;
                if (ok) ok = ecc(w2, n + 2, k) <= k;
                if (ok) {
                    pass_first++;
                    if (verbose) {                   /* how many pairs end up too far apart? */
                        long far = 0;
                        for (int s = 0; s < n + 2; s++) { ecc(s, n + 2, k + 6); for (int x = 0; x < n + 2; x++) if (dist[x] > k || dist[x] < 0) far++; }
                        if (far < best_far) { best_far = far; printf("  near miss: split %d-%d and %d-%d leaves %ld ordered pairs too far apart\n", u1, v1, u2, v2, far); }
                        ok = far == 0;
                    } else for (int s = 0; s < n && ok; s++) if (ecc(s, n + 2, k) > k) ok = 0;
                }
                if (ok) {
                    found++; printf("FOUND +2: split edges %d-%d and %d-%d, join the two new vertices\n", u1, v1, u2, v2);
                    if (out) { FILE *o = fopen(out, "w"); for (int x = 0; x < n + 2; x++) for (int i = 0; i < deg[x]; i++) if (x < adj[x][i]) fprintf(o, "%d %d\n", x, adj[x][i]); fclose(o); printf("  written to %s\n", out); return 0; }
                }
                deg[w1] = 2; replace(u2, w2, v2); replace(v2, w2, u2);
            }
        }
        replace(u1, w1, v1); replace(v1, w1, u1);
    }
    printf("%s: %ld candidates tried, %ld had both new vertices within %d of everything, %ld kept the diameter\n",
        found ? "FOUND" : "NOTFOUND", tried, pass_first, k, found);
    return found ? 0 : 1;
}
