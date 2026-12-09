# Generate published examples that must pass: perfect codes.
import itertools, sys, os
out = sys.argv[1]
def span(gens, q, n):
    k = len(gens)
    words = set()
    for coef in itertools.product(range(q), repeat=k):
        w = tuple(sum(c*g[i] for c, g in zip(coef, gens)) % q for i in range(n))
        words.add(w)
    return sorted(words)
def write(name, words):
    sym = '0123456789abcdefghijklmnopqrstuvwxyz'
    with open(os.path.join(out, name), 'w') as f:
        for w in words: f.write(''.join(sym[v] for v in w) + '\n')
# binary Hamming [7,4,3]: K_2(7,1)=16
H7 = [[1,0,0,0,0,1,1],[0,1,0,0,1,0,1],[0,0,1,0,1,1,0],[0,0,0,1,1,1,1]]
write('hamming_2_7_1_M16.txt', span(H7, 2, 7))
# ternary Hamming [4,2,3]: K_3(4,1)=9
write('hamming_3_4_1_M9.txt', span([[1,0,1,1],[0,1,1,2]], 3, 4))
# ternary Golay [11,6,5]: K_3(11,2)=729  (standard generator matrix I | A)
G = [[1,0,0,0,0,0,1,1,1,1,1],
     [0,1,0,0,0,0,0,1,2,2,1],
     [0,0,1,0,0,0,1,0,1,2,2],
     [0,0,0,1,0,0,2,1,0,1,2],
     [0,0,0,0,1,0,2,2,1,0,1],
     [0,0,0,0,0,1,1,2,2,1,0]]
write('golay_3_11_2_M729.txt', span(G, 3, 11))
# binary Golay [23,12,7]: K_2(23,3)=4096, cyclic with g(x)=x^11+x^9+x^7+x^6+x^5+x+1
g = [1,1,0,0,0,1,1,1,0,1,0,1]
gens = [[0]*i + g + [0]*(23-12-i) for i in range(12)]
write('golay_2_23_3_M4096.txt', span(gens, 2, 23))
# trivial: K_q(n,n-1)... repetition-like code {aaa: a in Z_6}, n=3 has covering radius 2 : K_6(3,2)=6
write('rep_6_3_2_M6.txt', [(a,a,a) for a in range(6)])
# K_6(2,1)=6 : {(a,a)}
write('diag_6_2_1_M6.txt', [(a,a) for a in range(6)])
# q=14 letter symbols test: K_14(2,1) = 14
write('diag_14_2_1_M14.txt', [(a,a) for a in range(14)])
