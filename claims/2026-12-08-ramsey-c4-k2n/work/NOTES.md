# Notes (not part of the claim)
- Started by scanning Radziszowski DS1 rev.18 for open small cells. Built SA solver (k2sa.c) for R(K_{2,A},K_{2,B}); reproduced R(C4,K_{2,n}) for n=12..21; n=19 gave a 28-vertex graph (survey: 28/29).
- Failed attempts: SA/SAT on R(K_{2,8},K_{2,5}) N=22, R(K_{2,10},K_{2,6}) N=27, R(K_{2,10},K_{2,7}) N=29 (25 min SA each, 25 min SAT); R(K_{2,2},K_{3,11}) N=22 (3x15 min SA); K_{3,*} annealer (kst.c) did not even recover known K33/K33 N=17 graphs -> not trusted.
- ER_q vertex deletion for s<q-2 (q=7: k=4,5 exhaustive; q=9: k=4,5 exhaustive): no solutions. n=39,40 remain undecided (11 for q=4 matches known value 18).
- Wasted ~30 min on an infeasible SA instance run in foreground at the start (my mistake).
