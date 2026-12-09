#!/bin/bash
# k2q.sh jobfile : lines "q n R r timeout hclimb"
while read q n R r to hc; do
  [ -z "$q" ] && continue
  echo "=== K2 q=$q n=$n R=$R r=$r $(date +%T)"
  HCLIMB=$hc HBEST=1 timeout $to ../matk2 $q $n $R $r 2 $RANDOM 2000000 1 mk2_K${q}_${n}_${R}_r${r}.txt > mk2_${q}_${n}_${R}_${r}.out 2> mk2_${q}_${n}_${R}_${r}.err
  cat mk2_${q}_${n}_${R}_${r}.out; echo "tries=$(grep -c try mk2_${q}_${n}_${R}_${r}.err) $(grep -o 'compl=[0-9]*' mk2_${q}_${n}_${R}_${r}.err | sort -t= -k2 -n | head -n 1)"
done < $1
