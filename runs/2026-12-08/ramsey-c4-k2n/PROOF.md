# Why the construction works for every odd prime power q (supporting argument; the files are checked by `check.py` independently)

**Theorem.** Let q be an odd prime power, n = q²−q−1, N = q²+q−2. Let ER_q be the Erdős–Rényi polarity graph
(vertices: the q²+q+1 points of PG(2,q); x ~ y iff x·y = 0 for the standard dot product, x ≠ y). Let T = {a,b,c} be a
triangle of ER_q whose vertices are non-absolute (t·t ≠ 0) and such that at most one of a^⊥, b^⊥, c^⊥ is a secant of the conic {x·x=0}.
Then G = ER_q − T has N vertices, no C4, and its complement has no K_{2,n}. Hence R(C4,K_{2,n}) ≥ N+1 = n+2q, which equals the
Harborth–Mengersen upper bound (their Theorem 1, s = n−(q−1)² = q−2 ≤ q−1). So R(C4,K_{2,q²−q−1}) = q²+q−1.

**Proof.** Write L_x = x^⊥ (a line, q+1 points), N(x) = L_x∖{x}. Distinct x,y have exactly one common point of L_x∩L_y (the pole of xy),
so ER_q is C4-free, hence so is G. A complement K_{2,n} exists iff some pair x,y of G has ≥ n common non-neighbours; since G has N−2 = q²+q−4 other
vertices this means |U| ≤ q²+q−4−n = 2q−3 where U = (N_G(x) ∪ N_G(y))∖{x,y}. So we must show |U| ≥ 2q−2 for all pairs.
In ER_q put U₀ = (L_x∪L_y)∖{x,y}; |L_x∪L_y| = 2q+1 and |U₀| = 2q+1 − |{x,y}∩(L_x∪L_y)|, i.e.
2q−1 if x~y; 2q+1 if x≁y both non-absolute; 2q if exactly one is absolute; 2q−1 if x≁y both absolute. U = U₀∖T, and t ∈ L_x ⇔ t ~ x.
* No point outside T is adjacent to two points of T (a common neighbour of a,b is the pole of ab, which is c).
* x~y: need |U₀∩T| ≤ 1. A violation needs x~a, y~b (a≠b in T): then a,x,y,b is a 4-cycle of ER_q (a~b). Impossible.
* x≁y, both non-absolute: need |U₀∩T| ≤ 3: trivial. Exactly one absolute: need ≤ 2: true since x and y are each adjacent to ≤1 vertex of T.
* x≁y both absolute (for q odd two absolute points are never adjacent): need ≤ 1: a violation needs x~a, y~b (a≠b), i.e. two different vertices of T whose polar lines contain absolute points,
  excluded by the assumption on T.
Existence of T: pick an orthogonal basis a,b,c with norms (α,β,γ), a^⊥ secant ⇔ −α is a square. If q ≡ 3 (mod 4) take the standard basis e1,e2,e3 (all polar lines external).
If q ≡ 1 (mod 4) take a with a·a = ν (non-square; ternary forms represent everything), b ∈ a^⊥ with b·b = ν (binary forms represent every non-zero value), c = a×b (norm ν², non-absolute):
a^⊥, b^⊥ are external and only c^⊥ may be secant. ∎

(For even q, the same recipe fails: no suitable triangle exists for q=4, 8 — verified by exhaustive search — consistent with R(C4,K_{2,11}) = 18 = n+2q−1 for q=4.)
