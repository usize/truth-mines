#!/bin/bash
# args: m n seed lam init_file
cd /Users/Shared/eight-hours/1208-5a1794/work/zar
out=extra/best_$1_$2_p3s$3_l$4.txt
./sa $1 $2 300000000 $3 $4 0.3 0.05 $out $5 | sed "s/^/job3 $1 $2 s$3 l$4: /" >> logs/sweep3.log
