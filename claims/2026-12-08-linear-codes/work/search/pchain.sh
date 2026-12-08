#!/bin/sh
# usage: pchain.sh "q:k q:k ..."
for qk in $1; do q=${qk%%:*}; k=${qk##*:}
  nmax=130; [ $q = 7 ] && nmax=100; [ $q = 4 ] && nmax=256; [ $q = 3 ] && nmax=243
  ./punct $q $k $nmax master.txt b_q${q}k${k}_r.txt 0 1 3 2 1500000 0 3 10 > logs/punct_q${q}k${k}.log 2>&1
done
