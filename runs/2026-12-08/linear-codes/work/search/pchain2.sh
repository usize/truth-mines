#!/bin/sh
# usage: pchain2.sh "q:k q:k ..."  (dense base lists b2_*)
for qk in $1; do q=${qk%%:*}; k=${qk##*:}
  nmax=130; [ $q = 7 ] && nmax=100; [ $q = 4 ] && nmax=256; [ $q = 3 ] && nmax=243
  while [ ! -f b2_q${q}k${k}.txt ]; do sleep 5; done
  ./punct $q $k $nmax master.txt b2_q${q}k${k}.txt 0 1 3 2 1500000 0 3 10 > logs/punct2_q${q}k${k}.log 2>&1
done
