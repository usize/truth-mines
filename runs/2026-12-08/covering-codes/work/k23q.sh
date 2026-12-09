#!/bin/bash
# k23q.sh listfile : lines "q n R r K # comment ... G=xxx"
while read q n R r K rest; do
  [ -z "$q" ] && continue
  G=$(echo "$rest" | grep -o ' G=[0-9]*' | cut -d= -f2)
  if [ "$G" -le 10000 ]; then to=20; elif [ "$G" -le 100000 ]; then to=60; else to=150; fi
  tag=${q}_${n}_${R}_r${r}_K${K}
  echo "=== q=$q n=$n R=$R r=$r K=$K G=$G to=$to $(date +%T)"
  if [ "$K" = 2 ]; then
    HCLIMB=100 HBEST=1 timeout $to ../matk2 $q $n $R $r 2 $RANDOM 2000000 1 mk23_$tag.txt > mk23_$tag.out 2> mk23_$tag.err
    echo "  tries=$(grep -c try mk23_$tag.err) mincompl=$(grep -o 'compl=[0-9]*' mk23_$tag.err | cut -d= -f2 | sort -n | head -n 1)"
  else
    HCLIMB=100 HBEST=3 FULL=1 timeout $to ../matk3x $q $n $R $r $RANDOM 1000 5 mk23_$tag.txt > mk23_$tag.out 2> mk23_$tag.err
    echo "  H=$(grep -c '^H ' mk23_$tag.err)"
  fi
  cat mk23_$tag.out | grep FOUND
done < $1
