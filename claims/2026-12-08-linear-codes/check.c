/* check.c -- independent checker for linear codes over GF(q), q in {2,3,4,5,7,8,9}.
 *
 * Input file format (plain text):
 *   lines starting with '#' are comments;
 *   first data line:  q n k d
 *   then k lines, each with n integers in 0..q-1 : a generator matrix.
 * Encoding of field elements as integers:
 *   q prime : the residue class mod q.
 *   q = 4   : c0 + 2*c1          means c0 + c1*w,            w^2 = w + 1      over GF(2)
 *   q = 8   : c0 + 2*c1 + 4*c2   means c0 + c1*w + c2*w^2,   w^3 = w + 1      over GF(2)
 *   q = 9   : c0 + 3*c1          means c0 + c1*w,            w^2 = w + 1      over GF(3)
 *             (i.e. w is a root of x^2 + 2x + 2, the Conway polynomial used by Magma/GAP)
 *
 * The program (1) checks that the matrix has rank k, (2) lists ALL nonzero codewords
 * up to scalar multiples and computes the exact minimum Hamming weight, and
 * (3) prints PASS iff rank = k and the minimum weight is >= d (it prints the exact value).
 *
 * Build:  cc -O2 -o check check.c        Run:  ./check file1 [file2 ...]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define QMAX 9
#define NMAX 300
#define KMAX 24

static int Q, P, E;
static int addt[QMAX][QMAX], mult[QMAX][QMAX];

/* multiply two elements given as base-P digit strings, reducing with w^E = sum red[i] w^i */
static int field_mul(int a, int b, const int *red) {
    int x[4] = {0, 0, 0, 0}, y[4] = {0, 0, 0, 0}, z[8] = {0, 0, 0, 0, 0, 0, 0, 0};
    int i, j, r, pw;
    for (i = 0; i < E; i++) { x[i] = a % P; a /= P; y[i] = b % P; b /= P; }
    for (i = 0; i < E; i++) for (j = 0; j < E; j++) z[i + j] += x[i] * y[j];
    for (i = 2 * E - 2; i >= E; i--) {
        for (j = 0; j < E; j++) z[i - E + j] += z[i] * red[j];
        z[i] = 0;
    }
    r = 0; pw = 1;
    for (i = 0; i < E; i++) { r += (z[i] % P) * pw; pw *= P; }
    return r;
}
static int field_add(int a, int b) {
    int r = 0, pw = 1, i;
    for (i = 0; i < E; i++) { r += ((a % P + b % P) % P) * pw; pw *= P; a /= P; b /= P; }
    return r;
}
static int setup_field(int q) {
    int red[4] = {0, 0, 0, 0}, a, b, c, ok;
    Q = q;
    switch (q) {
        case 2: case 3: case 5: case 7: P = q; E = 1; break;
        case 4: P = 2; E = 2; red[0] = 1; red[1] = 1; break;
        case 8: P = 2; E = 3; red[0] = 1; red[1] = 1; red[2] = 0; break;
        case 9: P = 3; E = 2; red[0] = 1; red[1] = 1; break;
        default: return 0;
    }
    for (a = 0; a < q; a++) for (b = 0; b < q; b++) {
        addt[a][b] = field_add(a, b);
        mult[a][b] = field_mul(a, b, red);
    }
    /* sanity: every nonzero element has an inverse, multiplication associative and distributive */
    for (a = 1; a < q; a++) { ok = 0; for (b = 1; b < q; b++) if (mult[a][b] == 1) ok = 1; if (!ok) return 0; }
    for (a = 0; a < q; a++) for (b = 0; b < q; b++) for (c = 0; c < q; c++) {
        if (mult[mult[a][b]][c] != mult[a][mult[b][c]]) return 0;
        if (mult[a][addt[b][c]] != addt[mult[a][b]][mult[a][c]]) return 0;
    }
    return 1;
}
static int inverse(int a) { int b; for (b = 1; b < Q; b++) if (mult[a][b] == 1) return b; return 0; }
static int negate(int a) { int b; for (b = 0; b < Q; b++) if (addt[a][b] == 0) return b; return 0; }

static int rank_of(int k, int n, unsigned char M[KMAX][NMAX]) {
    static unsigned char A[KMAX][NMAX];
    int r = 0, c, i, j;
    memcpy(A, M, sizeof(A));
    for (c = 0; c < n && r < k; c++) {
        int piv = -1, iv, f;
        for (i = r; i < k; i++) if (A[i][c]) { piv = i; break; }
        if (piv < 0) continue;
        if (piv != r) for (j = 0; j < n; j++) { unsigned char t = A[r][j]; A[r][j] = A[piv][j]; A[piv][j] = t; }
        iv = inverse(A[r][c]);
        for (j = 0; j < n; j++) A[r][j] = (unsigned char)mult[iv][A[r][j]];
        for (i = 0; i < k; i++) if (i != r && A[i][c]) {
            f = negate(A[i][c]);
            for (j = 0; j < n; j++) A[i][j] = (unsigned char)addt[A[i][j]][mult[f][A[r][j]]];
        }
        r++;
    }
    return r;
}

/* dst = src + row (field addition, coordinate by coordinate).
 * Characteristic 2 (q = 2, 4, 8): addition of the integer codes is XOR.  Prime q: addition mod q.
 * q = 9: table lookup.  setup_fast_add() checks the fast formulas against the addition table for
 * every pair of field elements before they are used. */
static int add_mode;   /* 0 = table, 1 = xor, 2 = add mod q */
static int setup_fast_add(void) {
    int a, b;
    add_mode = 0;
    if (P == 2) { for (a = 0; a < Q; a++) for (b = 0; b < Q; b++) if ((a ^ b) != addt[a][b]) return 0; add_mode = 1; }
    else if (E == 1) { for (a = 0; a < Q; a++) for (b = 0; b < Q; b++) { int c = a + b; if (c >= Q) c -= Q; if (c != addt[a][b]) return 0; } add_mode = 2; }
    return 1;
}
static void add_row(unsigned char *restrict dst, const unsigned char *restrict src, const unsigned char *restrict row, int n) {
    int j;
    if (add_mode == 1) { for (j = 0; j < n; j++) dst[j] = (unsigned char)(src[j] ^ row[j]); }
    else if (add_mode == 2) { unsigned char q = (unsigned char)Q; for (j = 0; j < n; j++) { unsigned char c = (unsigned char)(src[j] + row[j]); dst[j] = (unsigned char)(c >= q ? c - q : c); } }
    else { for (j = 0; j < n; j++) dst[j] = (unsigned char)addt[src[j]][row[j]]; }
}

static unsigned char G[KMAX][NMAX];
static unsigned char multiples[KMAX][QMAX][NMAX];   /* multiples[i][a] = a * row i */
static unsigned char partial[KMAX + 1][NMAX];
static long long wcount[NMAX + 1];
static int N, K;

/* enumerate all words  row[lead] + sum_{i>lead} a_i row[i]  (normalised: first nonzero message symbol is 1) */
static void enumerate(int lead) {
    int digit[KMAX], i, j, a, lvl;
    /* levels: rows K-1 down to lead+1 are free; partial[t] = row[lead] + sum_{i>=t} a_i row[i] for t>lead */
    for (i = 0; i < K; i++) digit[i] = 0;
    memcpy(partial[K], G[lead], N);
    for (i = K - 1; i > lead; i--) memcpy(partial[i], partial[i + 1], N);
    for (;;) {
        /* the current word is partial[lead+1] */
        int w = 0; const unsigned char *c = partial[lead + 1];
        for (j = 0; j < N; j++) w += (c[j] != 0);
        wcount[w]++;
        /* odometer over digits lead+1 .. K-1, digit lead+1 fastest */
        lvl = lead + 1;
        while (lvl < K && digit[lvl] == Q - 1) { digit[lvl] = 0; lvl++; }
        if (lvl >= K) break;
        digit[lvl]++;
        a = digit[lvl];
        add_row(partial[lvl], partial[lvl + 1], multiples[lvl][a], N);
        for (i = lvl - 1; i > lead; i--) memcpy(partial[i], partial[i + 1], N);
    }
}

static int check_file(const char *fn) {
    FILE *f = fopen(fn, "r");
    char line[8192];
    int q = 0, n = 0, k = 0, d = 0, row = 0, i, j, a, r, mind;
    long long total = 0;
    if (!f) { printf("%s: cannot open\n", fn); return 0; }
    while (fgets(line, sizeof line, f)) {
        char *s = line; int col = 0, val, used;
        while (*s == ' ' || *s == '\t') s++;
        if (*s == '#' || *s == '\n' || *s == '\r' || *s == 0) continue;
        if (!q) {
            if (sscanf(s, "%d %d %d %d", &q, &n, &k, &d) != 4) { printf("%s: bad header\n", fn); fclose(f); return 0; }
            if (n < 1 || n > NMAX || k < 1 || k > KMAX || k > n || !setup_field(q) || !setup_fast_add()) { printf("%s: unsupported parameters\n", fn); fclose(f); return 0; }
            continue;
        }
        if (row >= k) { printf("%s: too many rows\n", fn); fclose(f); return 0; }
        while (sscanf(s, "%d%n", &val, &used) == 1) {
            if (val < 0 || val >= q || col >= n) { printf("%s: bad entry in row %d\n", fn, row + 1); fclose(f); return 0; }
            G[row][col++] = (unsigned char)val; s += used;
        }
        if (col != n) { printf("%s: row %d has %d entries, expected %d\n", fn, row + 1, col, n); fclose(f); return 0; }
        row++;
    }
    fclose(f);
    if (row != k) { printf("%s: found %d rows, expected %d\n", fn, row, k); return 0; }
    N = n; K = k;
    r = rank_of(k, n, G);
    for (i = 0; i < k; i++) for (a = 0; a < q; a++) for (j = 0; j < n; j++) multiples[i][a][j] = (unsigned char)mult[a][G[i][j]];
    for (i = 0; i <= n; i++) wcount[i] = 0;
    for (i = 0; i < k; i++) enumerate(i);
    for (i = 0; i <= n; i++) total += wcount[i];
    mind = -1;
    for (i = 0; i <= n; i++) if (wcount[i]) { mind = i; break; }
    printf("%s: q=%d n=%d k=%d rank=%d  words checked (up to scalars)=%lld  minimum weight=%d  (words of minimum weight incl. scalar multiples: %lld)  claimed d=%d  => %s\n",
           fn, q, n, k, r, total, mind, wcount[mind] * (long long)(q - 1), d,
           (r == k && mind >= d && mind > 0) ? "PASS" : "FAIL");
    return (r == k && mind >= d && mind > 0);
}

int main(int argc, char **argv) {
    int i, ok = 1;
    if (argc < 2) { fprintf(stderr, "usage: %s codefile...\n", argv[0]); return 2; }
    for (i = 1; i < argc; i++) ok &= check_file(argv[i]);
    printf(ok ? "ALL PASS\n" : "SOME FAILED\n");
    return ok ? 0 : 1;
}
