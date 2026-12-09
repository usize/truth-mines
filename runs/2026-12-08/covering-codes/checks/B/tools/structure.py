# Structure of the claimed codes: is each code a union of cosets of a subgroup of Z_q^n (as CLAIM.md says)?
# Computes the stabiliser-like quantity: the largest set T of codewords t with C + (t - c0) = C  (translation
# invariance under componentwise addition mod q), i.e. the subgroup H = {h : C + h = C}; then |C|/|H| = number of cosets.
import sys
D = "0123456789abcdefghijklmnopqrstuvwxyz"
def load(p):
    return [tuple(D.index(ch) for ch in l.strip()) for l in open(p) if l.strip()]
for arg in sys.argv[1:]:
    q, n, R, path = arg.split(':')
    q = int(q); n = int(n)
    C = load(path); S = set(C); c0 = C[0]
    H = []
    for c in C:
        h = tuple((a - b) % q for a, b in zip(c, c0))
        if all(tuple((x + y) % q for x, y in zip(w, h)) in S for w in C):
            H.append(h)
    Hs = set(H)
    closed = all(tuple((x + y) % q for x, y in zip(a, b)) in Hs for a in H[:200] for b in H[:200])
    print('%s: |C|=%d, translation subgroup |H|=%d (closed under + on sample: %s), cosets=%s' % (path.split('/')[-1], len(C), len(H), closed, len(C) / max(1, len(H))))
