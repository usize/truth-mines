/*
 * groups.h: build the multiplication table of a small group from a short description.
 * Shared by lift.c and exhaust.c (their -DGEN builds). The including file must already define
 * MAXG, mask_t, g, MULT[MAXG][MAXG], INVT[], INVOL[], n_invol, TAB, n_bytes.
 *
 *   cyc:n            cyclic                          dih:n     dihedral, order 2n
 *   dic:n            dicyclic, order 4n (dic:2 is the quaternion group)
 *   meta:n,m,a       Z_n x| Z_m: (u,v)(u2,v2) = (u+u2, v*a^u2 + v2), needs a^m = 1 mod n
 *   aff:q,m          F_q x| Z_m inside the affine group of the field with q elements
 *                    (q = 4, 8, 9, 16, 25, 27, 32, 49 or a prime; m divides q-1); aff:8,7 is AGL(1,8)
 *   he:p             Heisenberg group mod p, order p^3
 *   sl2:p            2x2 matrices of determinant 1 mod p        gl2:p  all invertible 2x2 matrices mod p
 *   sym:n, alt:n     all / even permutations of n points (n <= 5)
 *   A*B*C            direct product of any of the above
 * Element 0 is always the identity.
 */
static int gf_p, gf_k, gf_q, gf_irr[8];
static int gf_add(int x, int y) { int r = 0, m = 1; for (int i = 0; i < gf_k; i++) { r += ((x % gf_p + y % gf_p) % gf_p) * m; x /= gf_p; y /= gf_p; m *= gf_p; } return r; }
static int gf_mul(int x, int y) {
    int a[16] = {0}, bb[8], cc[8];
    for (int i = 0; i < gf_k; i++) { bb[i] = x % gf_p; x /= gf_p; cc[i] = y % gf_p; y /= gf_p; }
    for (int i = 0; i < gf_k; i++) for (int j = 0; j < gf_k; j++) a[i + j] = (a[i + j] + bb[i] * cc[j]) % gf_p;
    for (int i = 2 * gf_k - 2; i >= gf_k; i--) if (a[i]) { int c = a[i]; a[i] = 0; for (int j = 0; j < gf_k; j++) a[i - gf_k + j] = ((a[i - gf_k + j] - c * gf_irr[j]) % gf_p + gf_p) % gf_p; }
    int r = 0, m = 1; for (int i = 0; i < gf_k; i++) { r += a[i] * m; m *= gf_p; } return r;
}
static void gf_setup(int q) {
    /* monic irreducible polynomial x^k + irr[k-1] x^(k-1) + ... + irr[0], lowest coefficient first */
    static const int tab[][11] = { {4, 2, 2, 1, 1}, {8, 2, 3, 1, 1, 0}, {16, 2, 4, 1, 1, 0, 0}, {32, 2, 5, 1, 0, 1, 0, 0},
                                   {9, 3, 2, 1, 0}, {27, 3, 3, 1, 2, 0}, {25, 5, 2, 2, 0}, {49, 7, 2, 1, 0} };
    for (unsigned t = 0; t < sizeof tab / sizeof tab[0]; t++) if (tab[t][0] == q) { gf_p = tab[t][1]; gf_k = tab[t][2]; gf_q = q; for (int i = 0; i < gf_k; i++) gf_irr[i] = tab[t][3 + i]; return; }
    gf_p = q; gf_k = 1; gf_q = q; gf_irr[0] = 0;       /* prime field */
    for (int i = 2; i * i <= q; i++) if (q % i == 0) { fprintf(stderr, "no field table for q=%d\n", q); exit(2); }
}
static int build_one(const char *spec, uint16_t (*M)[MAXG]) {
    int n = 0, m = 0, a = 0;
    if (sscanf(spec, "cyc:%d", &n) == 1) { if (n > MAXG) goto big; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) M[x][y] = (uint16_t)((x + y) % n); return n; }
    if (sscanf(spec, "dih:%d", &n) == 1) {
        if (2 * n > MAXG) goto big;
        for (int e = 0; e < 2 * n; e++) for (int t = 0; t < 2 * n; t++) {
            int r;
            if (e < n) r = t < n ? (e + t) % n : n + (e + t - n) % n;
            else { int p = e - n; r = t < n ? n + ((p - t) % n + n) % n : ((p - (t - n)) % n + n) % n; }
            M[e][t] = (uint16_t)r;
        }
        return 2 * n;
    }
    if (sscanf(spec, "meta:%d,%d,%d", &n, &m, &a) == 3) {
        if (n * m > MAXG) goto big;
        long t = 1; int apow[MAXG]; for (int i = 0; i < m; i++) { apow[i] = (int)t; t = t * a % n; }
        if (t != 1 % n) { fprintf(stderr, "meta:%d,%d,%d is not a group\n", n, m, a); exit(2); }
        for (int x = 0; x < n * m; x++) for (int y = 0; y < n * m; y++) {
            int u = x / n, v = x % n, u2 = y / n, v2 = y % n;
            M[x][y] = (uint16_t)(((u + u2) % m) * n + (int)(((long)v * apow[u2] + v2) % n));
        }
        return n * m;
    }
    if (sscanf(spec, "dic:%d", &n) == 1) {
        int N2 = 2 * n; if (4 * n > MAXG) goto big;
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
    if (sscanf(spec, "aff:%d,%d", &n, &m) == 2) {
        gf_setup(n); int q = n;
        if (q * m > MAXG || (q - 1) % m) { if (q * m > MAXG) goto big; fprintf(stderr, "aff:%d,%d: m must divide q-1\n", q, m); exit(2); }
        int w = 0;                                   /* an element of multiplicative order exactly m */
        for (int c = 1; c < q && !w; c++) { int x = c, o = 1; while (x != 1) { x = gf_mul(x, c); o++; if (o > q) break; } if (o == m) w = c; }
        if (!w) { fprintf(stderr, "aff:%d,%d: no element of order %d\n", q, m, m); exit(2); }
        int wp[MAXG]; wp[0] = 1; for (int i = 1; i < m; i++) wp[i] = gf_mul(wp[i - 1], w);
        for (int x = 0; x < q * m; x++) for (int y = 0; y < q * m; y++) {
            int u = x / q, v = x % q, u2 = y / q, v2 = y % q;
            M[x][y] = (uint16_t)(((u + u2) % m) * q + gf_add(gf_mul(v, wp[u2]), v2));
        }
        return q * m;
    }
    if (sscanf(spec, "he:%d", &n) == 1) {
        int p = n; if (p * p * p > MAXG) goto big;
        for (int x = 0; x < p * p * p; x++) for (int y = 0; y < p * p * p; y++) {
            int a1 = x / (p * p), b1 = (x / p) % p, c1 = x % p, a2 = y / (p * p), b2 = (y / p) % p, c2 = y % p;
            M[x][y] = (uint16_t)(((a1 + a2) % p) * p * p + ((b1 + b2) % p) * p + (c1 + c2 + a1 * b2) % p);
        }
        return p * p * p;
    }
    if (sscanf(spec, "sl2:%d", &n) == 1 || sscanf(spec, "gl2:%d", &n) == 1) {
        int all = spec[0] == 'g';
        static int el[MAXG][4]; int cnt = 0, pp = n;
        el[cnt][0] = 1; el[cnt][1] = 0; el[cnt][2] = 0; el[cnt][3] = 1; cnt++;
        for (int A = 0; A < pp; A++) for (int B = 0; B < pp; B++) for (int C = 0; C < pp; C++) for (int Dd = 0; Dd < pp; Dd++) {
            int det = ((A * Dd - B * C) % pp + pp) % pp;
            if (all ? det == 0 : det != 1) continue;
            if (A == 1 && B == 0 && C == 0 && Dd == 1) continue;
            if (cnt >= MAXG) goto big;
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
    if (sscanf(spec, "sym:%d", &n) == 1 || sscanf(spec, "alt:%d", &n) == 1) {
        int even_only = spec[0] == 'a';
        if (n > 5) goto big;
        static int pm[MAXG][5]; int cnt = 0, p[5];
        for (int i = 0; i < n; i++) p[i] = i;
        for (;;) {                                   /* permutations in lexicographic order: identity first */
            int inv = 0; for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (p[i] > p[j]) inv++;
            if (!even_only || !(inv & 1)) { if (cnt >= MAXG) goto big; for (int i = 0; i < n; i++) pm[cnt][i] = p[i]; cnt++; }
            int i = n - 2; while (i >= 0 && p[i] > p[i + 1]) i--;
            if (i < 0) break;
            int j = n - 1; while (p[j] < p[i]) j--;
            int t = p[i]; p[i] = p[j]; p[j] = t;
            for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = p[l]; p[l] = p[r]; p[r] = t; }
        }
        for (int x = 0; x < cnt; x++) for (int y = 0; y < cnt; y++) {
            int c[5]; for (int i = 0; i < n; i++) c[i] = pm[y][pm[x][i]];      /* apply x, then y */
            int z = -1; for (int w = 0; w < cnt && z < 0; w++) { int same = 1; for (int i = 0; i < n; i++) if (pm[w][i] != c[i]) { same = 0; break; } if (same) z = w; }
            M[x][y] = (uint16_t)z;
        }
        return cnt;
    }
    fprintf(stderr, "unknown group description %s\n", spec); exit(2);
big:
    fprintf(stderr, "group %s is too large for this build (limit %d)\n", spec, MAXG); exit(2);
}
static void build_group(const char *spec) {
    char buf[256]; strncpy(buf, spec, 255); buf[255] = 0;
    static uint16_t M1[MAXG][MAXG], M2[MAXG][MAXG];
    int g1 = 0;
    for (char *part = strtok(buf, "*"); part; part = strtok(NULL, "*")) {
        if (!g1) { g1 = build_one(part, M1); continue; }
        int g2 = build_one(part, M2);
        if (g1 * g2 > MAXG) { fprintf(stderr, "group too large for this build\n"); exit(2); }
        for (int x = 0; x < g1 * g2; x++) for (int y = 0; y < g1 * g2; y++) MULT[x][y] = (uint16_t)(M1[x / g2][y / g2] * g2 + M2[x % g2][y % g2]);
        g1 *= g2; memcpy(M1, MULT, sizeof M1);
    }
    g = g1; memcpy(MULT, M1, sizeof M1);
    for (int x = 0; x < g; x++) if (MULT[0][x] != x || MULT[x][0] != x) { fprintf(stderr, "element 0 is not the identity\n"); exit(2); }
    for (int x = 0; x < g; x++) { int f = -1; for (int y = 0; y < g; y++) if (MULT[x][y] == 0) { f = y; break; } if (f < 0) { fprintf(stderr, "no inverse\n"); exit(2); } INVT[x] = (uint16_t)f; }
    for (int x = 0; x < g; x++) for (int y = 0; y < g; y++) for (int z = 0; z < g; z++) if (MULT[MULT[x][y]][z] != MULT[x][MULT[y][z]]) { fprintf(stderr, "not associative\n"); exit(2); }
    n_invol = 0; for (int x = 1; x < g; x++) if (MULT[x][x] == 0) INVOL[n_invol++] = x;
    n_bytes = (g + 7) / 8;
    TAB = calloc((size_t)g * (size_t)n_bytes * 256, sizeof(mask_t));
    for (int t = 0; t < g; t++) for (int p = 0; p < n_bytes; p++) for (int v = 0; v < 256; v++) {
        mask_t r = 0;
        for (int i = 0; i < 8; i++) if ((v >> i) & 1) { int e = 8 * p + i; if (e < g) r |= ((mask_t)1) << MULT[e][t]; }
        TAB[((size_t)t * (size_t)n_bytes + (size_t)p) * 256 + (size_t)v] = r;
    }
}
