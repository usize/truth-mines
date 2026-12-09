#!/usr/bin/env python3
"""Arithmetic of the Harborth-Mengersen upper-bound argument, specialised to n=19, p=29
(my own re-derivation; see REPORT.md section 1.3).  Every inequality used is recomputed here.

Setting: green graph G on p vertices with no C4; red = complement with no K_{2,n}.
For a vertex v of green degree d, with green neighbours u_1..u_d, let g_i = number of green
edges from u_i into N_r(v) (the p-1-d red neighbours of v).
 (1) sum_i g_i <= p-1-d          (a vertex of N_r(v) with 2 green nbrs in N_g(v) closes a C4 through v)
 (3) g_i >= p-n-d                (else u_i and v have >= n common red neighbours inside N_r(v))
 (2) g_i+g_j >= p-n-d+c_ij       (c_ij = #common red nbrs of u_i,u_j inside N_g(v);
                                  else u_i,u_j have >= n common red neighbours)
 Also each u_i has at most one green neighbour inside N_g(v) (else C4 through v), so
 g_i <= Delta-1-[0 or 1] <= Delta-1, and c_ij >= d-4 always.
"""
p, n = 29, 19
def possible_degree(d):
    # (3) summed over all d neighbours versus (1)
    return d * max(0, p - n - d) <= p - 1 - d
# Step A: Delta >= 6.  For a max-degree vertex v and a neighbour u: Delta-1 >= g(u) >= p-n-Delta.
A = [D for D in range(0, p) if D >= 1 and D - 1 >= p - n - D]
print('Step A: degrees D with D-1 >= p-n-D :', A[:3], '... so Delta >=', min(A))
# (Delta = 0 is impossible: two vertices would have p-2 = 27 >= 19 common red neighbours.)
# Step B: Delta <= 7.  Sort g_1<=...<=g_D.  (2) with c_12 >= D-4 gives g_1+g_2 >= p-n-4 = 6,
# hence g_2 >= 3 and g_i >= 3 for i>=2, so sum g_i >= 6 + 3(D-2) = 3D; (1) gives sum <= p-1-D.
B = [D for D in range(2, p) if (p - n - 4) + (D - 2) * -(-(p - n - 4) // 2) <= p - 1 - D]
print('Step B: degrees D compatible with 3D <= 28-D :', B, '... so Delta <=', max(B))
# Step C: no vertex of degree 5 or 6 (d(10-d) <= 28-d fails).
C = [d for d in range(1, p - n) if not possible_degree(d)]
print('Step C: impossible degrees among 1..9 :', C)
assert min(A) == 6 and max(B) == 7 and 6 in C
# Step D: so Delta = 7.  v of degree 7: g_i >= p-n-7 = 3 for all i and sum g_i <= 21, so all g_i = 3.
d = 7
gmin = p - n - d
assert d * gmin == p - 1 - d, 'forced equality g_i = 3'
print('Step D: Delta = 7; each g_i >= %d and sum <= %d  => all g_i = %d' % (gmin, p - 1 - d, gmin))
# The green graph inside N_g(v) is a matching on 7 vertices.  If it has an edge u_i u_j, then the
# other 5 vertices are red to both; if it has no edge, any two u_i,u_j have the other 5 as common
# red neighbours.  Either way c_ij = 5, and (2) demands g_i+g_j >= p-n-d+5 = 8, but g_i+g_j = 6.
c = d - 2
need = p - n - d + c
print('Step E: a pair with c_ij = %d exists; (2) needs g_i+g_j >= %d but g_i+g_j = %d  => contradiction: %s'
      % (c, need, 2 * gmin, need > 2 * gmin))
# Direct count of the red K_{2,19}: common red neighbours of u_i,u_j = (21 - 3 - 3) + 5 = 20 >= 19.
print('        common red neighbours of that pair >= %d >= n = %d' % ((p - 1 - d) - 2 * gmin + c, n))
assert need > 2 * gmin and (p - 1 - d) - 2 * gmin + c >= n
print('=> no (C4,K_{2,19})-colouring of K_29 exists, i.e. R(C4,K_{2,19}) <= 29.')
