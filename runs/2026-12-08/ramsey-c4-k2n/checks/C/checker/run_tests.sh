#!/bin/bash
# expected-result tests for mycheck.py ; usage: run_tests.sh TESTDIR
T=$1; C="python3 -I $(dirname $0)/mycheck.py"
exp() { # expected(0/1) file n label
  $C $T/$2 $3; r=$?
  if [ "$r" = "$1" ]; then echo "  [test OK: $4]"; else echo "  [TEST FAILED: $4]"; fi; echo
}
echo "== published examples that should PASS =="
exp 0 c5.txt 2 "C5 shows R(C4,C4) >= 6 (value 6, Chvatal-Harary)"
exp 0 petersen.txt 5 "Petersen shows R(C4,K_{2,5}) >= 11 (DS1 value 11)"
exp 0 er5.txt 21 "ER_5 shows R(C4,K_{2,21}) >= 32 (DS1 value 32; Harborth-Mengersen graph)"
echo "== cases that MUST FAIL because the Ramsey number is known to be smaller =="
exp 1 c5.txt 1 "C5 complement contains K_{2,1}=path"
exp 1 petersen.txt 4 "R(C4,K_{2,4}) = 9 <= 10"
exp 1 er5.txt 20 "R(C4,K_{2,20}) = 30 <= 31"
echo "== damaged copies of the claim's q5 file, n=19 =="
exp 1 claim_plus_edge.txt 19 "one edge added"
exp 1 claim_minus_edge.txt 19 "one edge removed"
exp 1 claim_asym.txt 19 "asymmetric"
exp 1 claim_loop.txt 19 "loop"
exp 1 claim_trunc.txt 19 "truncated row"
