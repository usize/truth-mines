#!/bin/bash
# mq.sh listfile : lines "q n R mods K G=xxx # comment" ; exact K=2 / exhaustive K=3 with matk3m
while read q n R mods K Gf rest; do
  [ -z "$q" ] && continue
  G=${Gf#G=}
  if [ "$G" -le 10000 ]; then to=8; elif [ "$G" -le 100000 ]; then to=25; else to=60; fi
  tag=${q}_${n}_${R}_$(echo $mods | tr ',' 'x')_K${K}
  echo "=== q=$q n=$n R=$R mods=$mods K=$K G=$G $(date +%T) $rest"
  KK=$K HCLIMB=100 HBEST=2 FULL=1 timeout $to ../matk3m $q $n $R $mods $RANDOM 100000 5 mq_$tag.txt > mq_$tag.out 2> mq_$tag.err
  echo "  H=$(grep -c '^H ' mq_$tag.err) $(grep -o 'overlap=[0-9]*' mq_$tag.err | cut -d= -f2 | sort -n | head -n 1)"
  grep FOUND mq_$tag.out
done < $1
