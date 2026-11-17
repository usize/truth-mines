/*
 * verify.c: an exact, deliberately boring checker for the degree-diameter problem.
 *
 * It answers one question about a graph given as a file:
 *     how many vertices, what is the largest degree, and what is the diameter?
 *
 * No cleverness on purpose. It reads the edges, builds plain adjacency lists,
 * refuses loops and repeated edges, and runs one breadth-first search from
 * EVERY vertex. It shares no code with the search programs, so a bug in a
 * search cannot hide here.
 *
 * Input formats (chosen with -f):
 *   edges     each line "u v"                      (an edge list)
 *   adj       each line "u v1 v2 v3 ..."           (u is adjacent to every v_i;
 *                                                   an edge may be listed once or twice)
 *   implicit  line i lists the neighbours of vertex i-1 (0-based labels in the file)
 *   implicit1 same, but the labels in the file are 1-based
 * Vertex labels in "edges" and "adj" may be any non-negative integers; they are
 * renumbered 0..n-1 in order of first appearance. Lines starting with '#' or '%'
 * are comments. Commas, semicolons, colons and brackets count as spaces.
 *
 * Usage:  verify -f edges graph.txt [-d MAXDEG] [-k DIAM] [-n ORDER]
 *   With -d/-k/-n it exits 0 only if max degree <= MAXDEG, diameter <= DIAM,
 *   and the order is exactly ORDER (each test only if given).
 *
 * Build:  cc -O2 -o verify verify.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct { int *v; int len, cap; } Vec;
static void push(Vec *a, int x) {
    if (a->len == a->cap) {
        a->cap = a->cap ? a->cap * 2 : 8;
        a->v = realloc(a->v, sizeof(int) * (size_t)a->cap);
        if (!a->v) { fprintf(stderr, "out of memory\n"); exit(2); }
    }
    a->v[a->len++] = x;
}

/* label -> index map (open addressing hash) */
static long *hkey; static int *hval; static size_t hcap = 0, hcount = 0;
static void hinit(size_t cap) {
    hcap = cap; hcount = 0;
    hkey = malloc(sizeof(long) * hcap); hval = malloc(sizeof(int) * hcap);
    for (size_t i = 0; i < hcap; i++) hkey[i] = -1;
}
static int hget(long key, int create) {
    if ((hcount + 1) * 2 > hcap) {
        long *ok = hkey; int *ov = hval; size_t oc = hcap;
        hinit(hcap * 2);
        for (size_t i = 0; i < oc; i++) if (ok[i] >= 0) {
            size_t h = (size_t)(ok[i] * 11400714819323198485ull) % hcap;
            while (hkey[h] >= 0) h = (h + 1) % hcap;
            hkey[h] = ok[i]; hval[h] = ov[i]; hcount++;
        }
        free(ok); free(ov);
    }
    size_t h = (size_t)((unsigned long long)key * 11400714819323198485ull) % hcap;
    while (hkey[h] >= 0 && hkey[h] != key) h = (h + 1) % hcap;
    if (hkey[h] == key) return hval[h];
    if (!create) return -1;
    hkey[h] = key; hval[h] = (int)hcount; hcount++;
    return hval[h];
}

static int cmp_int(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b; return (x > y) - (x < y);
}

int main(int argc, char **argv) {
    const char *fmt = "edges", *path = NULL;
    long want_d = -1, want_k = -1, want_n = -1;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-f") && i + 1 < argc) fmt = argv[++i];
        else if (!strcmp(argv[i], "-d") && i + 1 < argc) want_d = atol(argv[++i]);
        else if (!strcmp(argv[i], "-k") && i + 1 < argc) want_k = atol(argv[++i]);
        else if (!strcmp(argv[i], "-n") && i + 1 < argc) want_n = atol(argv[++i]);
        else path = argv[i];
    }
    if (!path) { fprintf(stderr, "usage: verify -f edges|adj|implicit|implicit1 FILE [-d D] [-k K] [-n N]\n"); return 2; }
    int f_edges = !strcmp(fmt, "edges"), f_adj = !strcmp(fmt, "adj");
    int f_imp = !strcmp(fmt, "implicit"), f_imp1 = !strcmp(fmt, "implicit1");
    if (!f_edges && !f_adj && !f_imp && !f_imp1) { fprintf(stderr, "unknown format %s\n", fmt); return 2; }

    FILE *fp = fopen(path, "r");
    if (!fp) { perror(path); return 2; }
    hinit(1 << 16);
    Vec eu = {0}, ev = {0};          /* every edge as read, both endpoints as indices */
    size_t cap = 1 << 20; char *line = malloc(cap);
    long row = 0; int implicit_n = 0;
    Vec toks = {0};
    for (;;) {
        /* read one whole line of any length */
        size_t len = 0; int c;
        while ((c = fgetc(fp)) != EOF && c != '\n') {
            if (len + 2 > cap) { cap *= 2; line = realloc(line, cap); }
            line[len++] = (char)c;
        }
        if (c == EOF && len == 0) break;
        line[len] = 0;
        char *p = line; while (*p && isspace((unsigned char)*p)) p++;
        if (*p == '#' || *p == '%') continue;
        for (char *q = p; *q; q++) if (strchr(",;:[](){}", *q)) *q = ' ';
        toks.len = 0;
        long vals_cap = 0; (void)vals_cap;
        Vec raw = {0};
        while (*p) {
            while (*p && isspace((unsigned char)*p)) p++;
            if (!*p) break;
            if (!isdigit((unsigned char)*p)) { fprintf(stderr, "line %ld: unexpected text: %.20s\n", row + 1, p); return 2; }
            char *end; long x = strtol(p, &end, 10); p = end;
            push(&raw, (int)x);
        }
        if (f_imp || f_imp1) {
            /* an empty line is a vertex with no neighbours listed (still a vertex) */
            int u = (int)row; row++;
            if (u + 1 > implicit_n) implicit_n = u + 1;
            for (int i = 0; i < raw.len; i++) {
                int v = raw.v[i] - (f_imp1 ? 1 : 0);
                if (v < 0) { fprintf(stderr, "line %ld: bad label\n", row); return 2; }
                if (v + 1 > implicit_n) implicit_n = v + 1;
                push(&eu, u); push(&ev, v);
            }
        } else {
            row++;
            if (raw.len == 0) { free(raw.v); continue; }
            if (f_edges) {
                if (raw.len != 2) { fprintf(stderr, "line %ld: an edge needs exactly 2 numbers, got %d\n", row, raw.len); return 2; }
                int a = hget(raw.v[0], 1), b = hget(raw.v[1], 1);
                push(&eu, a); push(&ev, b);
            } else {
                int a = hget(raw.v[0], 1);
                for (int i = 1; i < raw.len; i++) { int b = hget(raw.v[i], 1); push(&eu, a); push(&ev, b); }
            }
        }
        free(raw.v);
        if (c == EOF) break;
    }
    fclose(fp);
    int n = (f_imp || f_imp1) ? implicit_n : (int)hcount;
    if (n <= 0) { fprintf(stderr, "no vertices\n"); return 2; }

    /* First the listings exactly as the file gives them (u lists v), so we can say
       whether the file is symmetric. An "implicit" file must list every edge from
       both ends; if it does not, the label base (0 or 1) is probably wrong. */
    Vec *out = calloc((size_t)n, sizeof(Vec));
    long loops = 0;
    for (int i = 0; i < eu.len; i++) {
        int a = eu.v[i], b = ev.v[i];
        if (a == b) { loops++; continue; }
        push(&out[a], b);
    }
    long repeated_listings = 0, one_way = 0;
    for (int u = 0; u < n; u++) {
        qsort(out[u].v, (size_t)out[u].len, sizeof(int), cmp_int);
        int w = 0;
        for (int i = 0; i < out[u].len; i++) {
            if (w > 0 && out[u].v[w - 1] == out[u].v[i]) { repeated_listings++; continue; }
            out[u].v[w++] = out[u].v[i];
        }
        out[u].len = w;
    }
    for (int u = 0; u < n; u++)
        for (int i = 0; i < out[u].len; i++) {
            int v = out[u].v[i];
            if (!bsearch(&u, out[v].v, (size_t)out[v].len, sizeof(int), cmp_int)) one_way++;
        }

    /* adjacency lists; each edge stored in both directions, then de-duplicated */
    Vec *adj = calloc((size_t)n, sizeof(Vec));
    for (int u = 0; u < n; u++)
        for (int i = 0; i < out[u].len; i++) { push(&adj[u], out[u].v[i]); push(&adj[out[u].v[i]], u); }
    long m2 = 0; int maxdeg = 0, mindeg = n;
    for (int u = 0; u < n; u++) {
        qsort(adj[u].v, (size_t)adj[u].len, sizeof(int), cmp_int);
        int w = 0;
        for (int i = 0; i < adj[u].len; i++) {
            if (w > 0 && adj[u].v[w - 1] == adj[u].v[i]) continue;
            adj[u].v[w++] = adj[u].v[i];
        }
        adj[u].len = w; m2 += w;
        if (w > maxdeg) maxdeg = w;
        if (w < mindeg) mindeg = w;
    }
    long *degcount = calloc((size_t)maxdeg + 1, sizeof(long));
    for (int u = 0; u < n; u++) degcount[adj[u].len]++;

    /* breadth-first search from every vertex */
    int *dist = malloc(sizeof(int) * (size_t)n), *queue = malloc(sizeof(int) * (size_t)n);
    int diameter = 0; int connected = 1;
    long *ecc_count = calloc((size_t)n + 1, sizeof(long));
    double total_dist = 0;
    for (int s = 0; s < n; s++) {
        for (int i = 0; i < n; i++) dist[i] = -1;
        int qh = 0, qt = 0; dist[s] = 0; queue[qt++] = s;
        int ecc = 0;
        while (qh < qt) {
            int u = queue[qh++];
            for (int i = 0; i < adj[u].len; i++) {
                int v = adj[u].v[i];
                if (dist[v] < 0) { dist[v] = dist[u] + 1; if (dist[v] > ecc) ecc = dist[v]; total_dist += dist[v]; queue[qt++] = v; }
            }
        }
        if (qt != n) { connected = 0; break; }
        if (ecc > diameter) diameter = ecc;
        ecc_count[ecc]++;
    }

    printf("file:        %s (format %s)\n", path, fmt);
    printf("vertices:    %d\n", n);
    printf("edges:       %ld\n", m2 / 2);
    printf("loops in file (ignored for degree, reported): %ld\n", loops);
    printf("listings:    %ld edges given from one end only, %ld repeated within a line\n", one_way, repeated_listings);
    if ((f_imp || f_imp1) && one_way)
        printf("WARNING: an implicit file should list each edge from both ends; %ld are one-way. Wrong label base?\n", one_way);
    printf("degrees:     min %d, max %d   distribution:", mindeg, maxdeg);
    for (int d = 0; d <= maxdeg; d++) if (degcount[d]) printf(" %d:%ld", d, degcount[d]);
    printf("\n");
    if (!connected) { printf("connected:   NO (diameter is infinite)\n"); printf("RESULT: FAIL\n"); return 1; }
    printf("connected:   yes\n");
    printf("diameter:    %d   (eccentricities:", diameter);
    for (int e = 0; e <= diameter; e++) if (ecc_count[e]) printf(" %d:%ld", e, ecc_count[e]);
    printf(")\n");
    printf("mean distance: %.6f\n", total_dist / ((double)n * (n - 1)));
    long moore = -1;
    if (maxdeg >= 3 && diameter >= 1) {
        /* Moore bound 1 + d * ((d-1)^k - 1) / (d-2) */
        long long p = 1; int ok = 1;
        for (int i = 0; i < diameter; i++) { p *= (maxdeg - 1); if (p > 4000000000000000LL) { ok = 0; break; } }
        if (ok) moore = (long)(1 + (long long)maxdeg * (p - 1) / (maxdeg - 2));
    }
    if (moore > 0) printf("Moore bound for (degree %d, diameter %d): %ld   this graph: %.1f%%\n", maxdeg, diameter, moore, 100.0 * n / moore);
    int pass = 1;
    if (loops) { printf("NOTE: the file contains loops; a simple graph has none.\n"); pass = 0; }
    if (want_d >= 0 && maxdeg > want_d) { printf("CHECK: max degree %d > %ld\n", maxdeg, want_d); pass = 0; }
    if (want_k >= 0 && diameter > want_k) { printf("CHECK: diameter %d > %ld\n", diameter, want_k); pass = 0; }
    if (want_n >= 0 && n != want_n) { printf("CHECK: order %d != %ld\n", n, want_n); pass = 0; }
    printf("RESULT: %s\n", pass ? "PASS" : "FAIL");
    return pass ? 0 : 1;
}
