#!/bin/bash
# args: m n seed lam iters
cd /Users/Shared/eight-hours/1208-5a1794/work/zar
out=runs/best_$1_$2_p2s$3_l$4.txt
./sa $1 $2 $5 $3 $4 0.5 0.04 $out | sed "s/^/job2 $1 $2 s$3 l$4: /" >> logs/sweep2.log
