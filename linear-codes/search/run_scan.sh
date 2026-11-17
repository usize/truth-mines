#!/bin/sh
# One scan: every block length, the best few block codes, every number of blocks. Usage: run_scan.sh Q K MAXP [extra qt args]
cd "$(dirname "$0")/.."
q=$1; k=$2; maxp=$3; shift 3
mkdir -p results/found logs
nice -n 10 search/bin/qt -q $q -k $k -bounds data/bounds_q$q.tsv -P $maxp -top 2 -pool 1500 -iters 20000 -out results/found "$@" > logs/q${q}_k${k}.out 2> logs/q${q}_k${k}.err
touch logs/q${q}_k${k}.done
