#!/bin/bash
# runjobs6.sh jobfile timeout : lines "q n R mods K iters hbest hclimb"
jf=$1; to=$2
while read q n R mods K it hb hc; do
  [ -z "$q" ] && continue
  tag=$(echo $mods | tr ',' 'x')
  out=m6_K${q}_${n}_${R}_${tag}_K${K}.txt
  echo "=== JOB q=$q n=$n R=$R mods=$mods K=$K it=$it $(date +%T)"
  HCLIMB=$hc HBEST=$hb timeout $to ../matcov6 $q $n $R $mods $K $RANDOM 100000 $it $out > o6_$$.out 2> e6_$$.tmp
  cat o6_$$.out; cp o6_$$.out last6_${q}_${n}_${R}_${tag}_${K}.out 2>/dev/null
  echo "tries=$(grep -c try e6_$$.tmp) minunc=$(grep -o 'best_unc=[0-9]*' e6_$$.tmp | cut -d= -f2 | sort -n | head -1)"
done < $jf
