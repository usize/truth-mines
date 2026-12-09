/* Second exact whole-space method, independent of covcheck.c's distance transform:
 * for every codeword c, enumerate every word within Hamming distance <= R of c
 * (choose a set of <= R positions, substitute every other symbol there) and set its bit.
 * Then count unset bits.  PASS iff no word is left uncovered.
 * usage: ballmark q n R file
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int q, n, R;
static uint64_t pw[32];
static uint8_t *bits;
static uint64_t marks = 0;
static int dig(int ch) { if (ch >= '0' && ch <= '9') return ch - '0'; if (ch >= 'a' && ch <= 'z') return ch - 'a' + 10; return -1; }
/* recursively choose positions pos < n in increasing order, up to 'left' more changes */
static void rec(const uint8_t *c, uint64_t idx, int start, int left) {
    bits[idx >> 3] |= (uint8_t)(1u << (idx & 7)); marks++;
    if (!left) return;
    for (int p = start; p < n; p++) {
        uint64_t base = idx - (uint64_t)c[p] * pw[p];
        for (int a = 0; a < q; a++) if (a != c[p]) rec(c, base + (uint64_t)a * pw[p], p + 1, left - 1);
    }
}
int main(int argc, char **argv) {
    if (argc < 5) return 2;
    q = atoi(argv[1]); n = atoi(argv[2]); R = atoi(argv[3]);
    uint64_t N = 1; for (int i = 0; i < n; i++) { pw[i] = N; N *= q; }
    bits = calloc(N / 8 + 1, 1);
    FILE *f = fopen(argv[4], "r"); if (!f) { perror("open"); return 2; }
    char buf[256]; uint8_t c[32]; size_t M = 0;
    while (fgets(buf, sizeof buf, f)) {
        size_t L = strcspn(buf, "\r\n"); buf[L] = 0; if (!L) continue;
        if ((int)L != n) { printf("FORMAT ERROR length\n"); return 3; }
        uint64_t idx = 0;
        for (int i = 0; i < n; i++) { int d = dig((unsigned char)buf[i]); if (d < 0 || d >= q) { printf("FORMAT ERROR symbol\n"); return 3; } c[i] = d; idx += (uint64_t)d * pw[i]; }
        rec(c, idx, 0, R); M++;
    }
    uint64_t unc = 0;
    for (uint64_t x = 0; x < N; x++) if (!(bits[x >> 3] >> (x & 7) & 1)) unc++;
    printf("ballmark q=%d n=%d R=%d words_read=%zu marks=%llu space=%llu uncovered=%llu => %s\n", q, n, R, M, (unsigned long long)marks, (unsigned long long)N, (unsigned long long)unc, unc ? "FAIL" : "PASS");
    return unc ? 1 : 0;
}
