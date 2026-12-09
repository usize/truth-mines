#!/usr/bin/env python3
"""Regression of satub.py against Tan's published exact values (Table 3 of arXiv:2203.02283): for each cell,
E = z must be SAT in some profile (and the model must pass mycheck), E = z+1 must be UNSAT in all profiles."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import satub, mycheck
tan = {6: (6, "26 29 32 36 39 42 45 48 50 53 56 58 61 64 66"), 7: (7, "33 37 40 44 47 50 53 56 60 63 66 69 72 75"),
       8: (8, "42 45 50 53 57 60 64 67 70 74 77 81 84"), 9: (9, "49 54 59 64 67 70 73 77 81 85 89 93"),
       10: (10, "60 64 68 73 77 81 85 90 94 98 102"), 11: (11, "69 74 80 84 88 92 96 101")}
cells = []
for m, (n0, s) in tan.items():
    for i, v in enumerate(map(int, s.split())):
        cells.append((m, n0 + i, v))
part, nparts = int(sys.argv[1]), int(sys.argv[2])
cells = [c for k, c in enumerate(sorted(cells, key=lambda c: c[0] * c[1])) if k % nparts == part]
tmp = '/tmp/_reg_%d.txt' % part
for m, n, z in cells:
    sat_ok = False; tsat = 0
    for p in satub.profiles(m, n, z, 0):
        r, dt, model, nc, nv = satub.solve(m, n, p, 0); tsat += dt
        if r:
            open(tmp, 'w').write('\n'.join(model) + '\n')
            ok, msg = mycheck.check(m, n, z, tmp, brute=False)
            sat_ok = ok; break
    unsat_ok = True; tun = 0; P = satub.profiles(m, n, z + 1, 0)
    for p in P:
        r, dt, model, nc, nv = satub.solve(m, n, p, 0); tun += dt
        if r: unsat_ok = False; break
    print('%2dx%2d z=%3d  SAT@z:%s (%.0fs)  UNSAT@z+1:%s (%d profiles, %.0fs)  %s' % (m, n, z, sat_ok, tsat, unsat_ok, len(P), tun, 'OK' if sat_ok and unsat_ok else 'MISMATCH'), flush=True)
