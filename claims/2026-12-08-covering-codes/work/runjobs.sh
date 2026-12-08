#!/bin/bash
# runjobs.sh jobfile timeout_sec : each line "q n R r K iters hbest"
jf=$1; to=$2
while read q n R r K it hb; do
  [ -z "$q" ] && continue
  out=m_K${q}_${n}_${R}_r${r}_K${K}.txt
  echo "=== JOB q=$q n=$n R=$R r=$r K=$K $(date +%T)"
  HBEST=$hb timeout $to ../matcov2 $q $n $R $r $K $RANDOM 100000 $it $out 2>&1 | grep -E "FOUND|try" | awk '/FOUND/{print; next} {split($0,a,"best_unc="); split(a[2],b," "); if(min==""||b[1]+0<min+0) min=b[1]} END{print "minunc=" min}'
done < $jf
