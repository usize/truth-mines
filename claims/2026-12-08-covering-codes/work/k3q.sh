#!/bin/bash
# k3q.sh jobfile : lines "q n R r timeout nH"  -- exhaustive K=3 (matk3x FULL)
while read q n R r to nh; do
  [ -z "$q" ] && continue
  echo "=== K3 q=$q n=$n R=$R r=$r $(date +%T)"
  HCLIMB=200 HBEST=3 FULL=1 timeout $to ../matk3x $q $n $R $r $RANDOM $nh 5 mk3_K${q}_${n}_${R}_r${r}.txt > mk3_${q}_${n}_${R}_${r}.out 2> mk3_${q}_${n}_${R}_${r}.err
  cat mk3_${q}_${n}_${R}_${r}.out; grep "^H " mk3_${q}_${n}_${R}_${r}.err | cut -c1-80 | sort | uniq -c | head -n 5
done < $1
