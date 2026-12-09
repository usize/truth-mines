#!/usr/bin/env python3
"""
Independent test of the general statement (item 13) and of related constructions.
Own finite-field arithmetic (GF(p^k) as polynomials mod a brute-force irreducible),
own ER_q construction, and the generic witness test of mycheck.route_A / numpy.

For each odd prime power q:
  * build ER_q (points of PG(2,q), x~y iff x.y=0, x!=y);
  * classify vertices: absolute (x.x=0) or not; for non-absolute a, is a^perp secant
    (contains absolute points) or external;
  * enumerate self-polar triangles T of non-absolute points (all of them for small q,
    a sample for large q) and test whether ER_q - T is a witness for n=q^2-q-1;
  * compare with the PROOF.md hypothesis "at most one polar line of T is secant".
"""
import sys, os, random, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mycheck as mc

def is_prime(p): return p > 1 and all(p % d for d in range(2, int(p**0.5)+1))
def prime_power(q):
    for p in range(2, q+1):
        if is_prime(p):
            k, t = 0, 1
            while t < q: t *= p; k += 1
            if t == q: return p, k
    return None

class GF:
    """GF(p^k); elements are ints 0..q-1 encoding base-p digit vectors."""
    def __init__(self, q):
        self.q = q; self.p, self.k = prime_power(q); p, k = self.p, self.k
        def digits(a): return [(a // p**i) % p for i in range(k)]
        def undig(d): return sum(c * p**i for i, c in enumerate(d))
        self.add = [[undig([(x+y) % p for x, y in zip(digits(a), digits(b))]) for b in range(q)] for a in range(q)]
        self.neg = [undig([(-x) % p for x in digits(a)]) for a in range(q)]
        if k == 1:
            self.mul = [[(a*b) % p for b in range(q)] for a in range(q)]
        else:
            def polymulmod(a, b, mod):          # digit lists, mod monic of degree k (list length k+1)
                res = [0]*(2*k-1)
                for i, x in enumerate(a):
                    for j, y in enumerate(b): res[i+j] = (res[i+j] + x*y) % p
                for d in range(2*k-2, k-1, -1):
                    c = res[d]
                    if c:
                        for i in range(k+1): res[d-k+i] = (res[d-k+i] - c*mod[i]) % p
                return res[:k]
            # find a monic irreducible of degree k by brute force: no field table gives zero divisors
            found = None
            for low in range(q):
                mod = digits(low) + [1]
                # irreducible iff multiplication table has no zero divisors
                ok = True
                for a in range(1, q):
                    da = digits(a)
                    for b in range(a, q):
                        if not any(polymulmod(da, digits(b), mod)): ok = False; break
                    if not ok: break
                if ok: found = mod; break
            assert found, "no irreducible polynomial found"
            self.modulus = found
            self.mul = [[undig(polymulmod(digits(a), digits(b), found)) for b in range(q)] for a in range(q)]
        # sanity: field axioms spot-checks
        for a in range(1, q): assert sorted(self.mul[a]) == list(range(q))   # a* is a bijection
        self.squares = set(self.mul[a][a] for a in range(1, q))
    def dot(self, x, y):
        m, ad = self.mul, self.add
        return ad[ad[m[x[0]][y[0]]][m[x[1]][y[1]]]][m[x[2]][y[2]]]

def build_ER(F):
    q = F.q
    pts = [(1, y, z) for y in range(q) for z in range(q)] + [(0, 1, z) for z in range(q)] + [(0, 0, 1)]
    assert len(pts) == q*q+q+1
    N = len(pts)
    adj = [0]*N
    for i in range(N):
        xi = pts[i]; b = 0
        for j in range(N):
            if j != i and F.dot(xi, pts[j]) == 0: b |= 1 << j
        adj[i] = b
    absolute = [F.dot(x, x) == 0 for x in pts]
    return pts, adj, absolute

def induced(adj, keep):
    """bitset adjacency of induced subgraph on 'keep' (list of old indices)."""
    pos = {v: i for i, v in enumerate(keep)}
    out = []
    for v in keep:
        b = 0; a = adj[v]
        for w in keep:
            if a >> w & 1: b |= 1 << pos[w]
        out.append(b)
    return out

def witness_ok(adj, n):
    """generic test on bitset adjacency: no C4 and complement has no K_{2,n}.  Returns (noC4, noK2n, max_cn, max_cc)."""
    N = len(adj); full = (1 << N) - 1
    cadj = [(~adj[i]) & full & ~(1 << i) for i in range(N)]
    mcn = mcc = 0
    for x in range(N):
        ax, cx = adj[x], cadj[x]
        for y in range(x+1, N):
            c = (ax & adj[y]).bit_count()
            if c > mcn: mcn = c
            d = (cx & cadj[y]).bit_count()
            if d > mcc: mcc = d
    return mcn <= 1, mcc <= n-1, mcn, mcc

def triangles(adj, absolute, limit=None, rng=None):
    N = len(adj); tris = []
    for a in range(N):
        if absolute[a]: continue
        for b in range(a+1, N):
            if absolute[b] or not (adj[a] >> b & 1): continue
            common = adj[a] & adj[b]
            c = common.bit_length() - 1          # unique common neighbour (ER_q property)
            assert common == 1 << c
            if c > b and not absolute[c]: tris.append((a, b, c))
    if limit and len(tris) > limit:
        tris = rng.sample(tris, limit)
    return tris

def main():
    qs = [int(a) for a in sys.argv[1].split(",")]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    rng = random.Random(7)
    for q in qs:
        t0 = time.time()
        F = GF(q); pts, adj, absolute = build_ER(F); N0 = len(pts)
        n = q*q - q - 1
        deg = [a.bit_count() for a in adj]
        assert sum(absolute) == q+1 and all(deg[i] == (q if absolute[i] else q+1) for i in range(N0))
        absmask = sum(1 << i for i in range(N0) if absolute[i])
        secant = [(not absolute[i]) and (adj[i] & absmask) != 0 for i in range(N0)]
        # for odd q a non-absolute polar has 0 or 2 absolute points
        if q % 2: assert all((adj[i] & absmask).bit_count() in (0, 2) for i in range(N0) if not absolute[i])
        tris = triangles(adj, absolute, limit or None, rng)
        stats = {}      # (#secant polars in T) -> [ok, bad]
        for T in tris:
            keep = [v for v in range(N0) if v not in T]
            g = induced(adj, keep)
            a, b, mcn, mcc = witness_ok(g, n)
            k = sum(secant[v] for v in T)
            stats.setdefault(k, [0, 0])[0 if (a and b) else 1] += 1
        print(f"q={q:3d} (q mod 4 = {q%4}) N0={N0} n={n}: triangles tested={len(tris)}"
              f"{' (sample)' if limit and len(tris)==limit else ' (ALL)'}; by #secant polars -> [witness, not witness]: "
              f"{dict(sorted(stats.items()))}   [{time.time()-t0:.0f}s]", flush=True)
        # hypothesis of PROOF.md: #secant <= 1  =>  witness
        for k, (ok, bad) in stats.items():
            if k <= 1: assert bad == 0, f"COUNTEREXAMPLE to PROOF.md theorem at q={q}"
        # existence of an admissible triangle
        if q % 2: assert any(k <= 1 and v[0] > 0 for k, v in stats.items()) or limit, f"no admissible triangle found q={q}"
if __name__ == "__main__":
    main()
