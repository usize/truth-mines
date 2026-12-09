#!/bin/sh
# worker: repeatedly pop the first line "q k" of queue.txt and run punct on b2_q{q}k{k}.txt
while :; do
  until mkdir qlock 2>/dev/null; do sleep 1; done
  line=$(head -1 queue.txt); tail -n +2 queue.txt > queue.tmp; mv queue.tmp queue.txt; rmdir qlock
  [ -z "$line" ] && { sleep 30; continue; }
  set -- $line; q=$1; k=$2; hf=${3:-b2_q${q}k${k}.txt}; secs=${4:-2}
  nmax=130; [ $q = 7 ] && nmax=100; [ $q = 4 ] && nmax=256; [ $q = 3 ] && nmax=243; [ $q = 2 ] && nmax=256
  [ -f $hf ] || continue
  ./punct $q $k $nmax master.txt $hf 0 1 3 $secs 1500000 0 3 10 > logs/pq_$(basename $hf .txt).log 2>&1
done
