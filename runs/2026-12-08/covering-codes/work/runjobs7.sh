#!/bin/bash
# runjobs7.sh jobfile : each line "q n R r K iters hbest timeout [T0]"
jf=$1
while read q n R r K it hb to t0; do
  [ -z "$q" ] && continue
  out=m_K${q}_${n}_${R}_r${r}_K${K}.txt
  echo "=== JOB q=$q n=$n R=$R r=$r K=$K it=$it to=$to $(date +%T)"
  T0=${t0:-2.0} HCLIMB=200 HBEST=$hb timeout $to ../matcov5 $q $n $R $r $K $RANDOM 100000 $it $out > o7_$$.out 2> e7_$$.tmp
  cat o7_$$.out; cp e7_$$.tmp last7_${q}_${n}_${R}_r${r}_K${K}.err
  echo "tries=$(grep -c try e7_$$.tmp) minunc=$(grep -o 'best_unc=[0-9]*' e7_$$.tmp | cut -d= -f2 | sort -n | head -1)"
done < $jf
