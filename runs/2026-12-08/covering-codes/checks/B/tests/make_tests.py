# Generates published example codes (should PASS) and damaged versions (should FAIL).
import itertools, os, sys
out = sys.argv[1]
D = "0123456789abcdefghijklmnopqrstuvwxyz"
def w(name, words):
    with open(os.path.join(out, name), "w") as f:
        for c in words: f.write("".join(D[v] for v in c) + "\n")
def span(G, q):
    k = len(G); n = len(G[0]); res = []
    for coef in itertools.product(range(q), repeat=k):
        res.append(tuple(sum(coef[i]*G[i][j] for i in range(k)) % q for j in range(n)))
    return res
# 1. Ternary Golay code [11,6,5]: perfect, covering radius 2, 729 words (K_3(11,2)=729).
#    Generator [I6 | A], A from the standard circulant form (MacWilliams-Sloane / Cohen et al.)
A = ["11111","01221","10122","21012","22101","12210"]
G = [[1 if i==j else 0 for j in range(6)] + [int(ch) for ch in A[i]] for i in range(6)]
golay = span(G, 3)
w("golay3_11_2_M729.txt", golay)
w("golay3_11_2_DAMAGED_missing1.txt", golay[:400] + golay[401:])
g2 = list(golay); c = list(g2[123]); c[4] = (c[4]+1) % 3; g2[123] = tuple(c)
w("golay3_11_2_DAMAGED_onesymbol.txt", g2)
# 2. Hamming code over F_5, length 6, 625 words, perfect, R=1 (K_5(6,1)=625).
#    Parity check H = [[1,1,1,1,1,0],[0,1,2,3,4,1]]
ham5 = [x for x in itertools.product(range(5), repeat=6)
        if sum(x[:5]) % 5 == 0 and (x[1]+2*x[2]+3*x[3]+4*x[4]+x[5]) % 5 == 0]
w("hamming5_6_1_M625.txt", ham5)
w("hamming5_6_1_DAMAGED_missing1.txt", ham5[1:])
# 3. Ternary Hamming code length 4 (football pool), 9 words, R=1 (K_3(4,1)=9).
ham3 = [x for x in itertools.product(range(3), repeat=4)
        if (x[0]+x[1]+x[2]) % 3 == 0 and (x[1]+2*x[2]+x[3]) % 3 == 0]
w("hamming3_4_1_M9.txt", ham3)
# 4. K_6(3,1)=18 (Kalbfleisch-Stanton, K_q(3,1)=ceil(q^2/2)): halves {0,1,2},{3,4,5},
#    words (a,b,c) in one half with a+b+c = 0 mod 3.
ks = []
for h in (0, 3):
    for a in range(3):
        for b in range(3):
            ks.append((h+a, h+b, h + (-a-b) % 3))
w("ks6_3_1_M18.txt", ks)
w("ks6_3_1_DAMAGED_missing1.txt", ks[:-1])
# 5. repetition code q=15, n=3: {aaa}: covering radius 2 (K_q(n,n-1)=q). Tests digits a..e.
w("rep15_3_2_M15.txt", [(a,a,a) for a in range(15)])
w("rep15_3_2_DAMAGED_missing1.txt", [(a,a,a) for a in range(14)])
# 6. format errors
with open(os.path.join(out, "BADFORMAT_symbol.txt"), "w") as f: f.write("000\n126\n")
with open(os.path.join(out, "BADFORMAT_length.txt"), "w") as f: f.write("000\n12\n")
print(len(golay), len(set(golay)), len(ham5), len(ham3), len(ks))
