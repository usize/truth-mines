#!/bin/bash
# runjobs2.sh jobfile timeout_sec : each line "q n R r K iters hbest"
jf=$1; to=$2
while read q n R r K it hb; do
  [ -z "$q" ] && continue
  out=m_K${q}_${n}_${R}_r${r}_K${K}.txt
  echo "=== JOB q=$q n=$n R=$R r=$r K=$K it=$it $(date +%T)"
  HCLIMB=200 HBEST=$hb timeout $to ../matcov5 $q $n $R $r $K $RANDOM 100000 $it $out > out_$$.tmp 2> err_$$.tmp
  grep FOUND out_$$.tmp
  echo "tries=$(grep -c try err_$$.tmp) minunc=$(grep -o 'best_unc=[0-9]*' err_$$.tmp | cut -d= -f2 | sort -n | head -1)"
done < $jf
