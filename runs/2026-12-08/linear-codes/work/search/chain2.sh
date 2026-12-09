#!/bin/sh
# usage: chain2.sh "q:k q:k ..."   (waits for a running qt2 with the same first job? no: just runs sequentially)
for qk in $1; do q=${qk%%:*}; k=${qk##*:}
  nmax=130; [ $q = 7 ] && nmax=100; [ $q = 4 ] && nmax=256; [ $q = 3 ] && nmax=243
  ./qt2 $q $k $nmax master.txt h_q${q}k${k}_f.txt 0 1 100000 60000000 40 0 5 > logs/qt2_q${q}k${k}.log 2>&1
done
