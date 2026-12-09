#!/bin/bash
# args: m n seed lam
cd /Users/Shared/eight-hours/1208-5a1794/work/zar
out=runs/best_$1_$2_s$3_l$4.txt
./sa $1 $2 300000000 $3 $4 0.6 0.05 $out | sed "s/^/job $1 $2 s$3 l$4: /" >> logs/sweep1.log
