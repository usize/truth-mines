#!/bin/sh
# usage: sweep.sh tag secs ellmax maxR "q:k q:k ..."
tag=$1; secs=$2; ellmax=$3; maxR=$4; shift 4
for qk in $1; do q=${qk%%:*}; k=${qk##*:}
  nmax=130; [ $q = 7 ] && nmax=100; [ $q = 4 ] && nmax=256; [ $q = 3 ] && nmax=243; [ $q = 2 ] && nmax=256
  ./qtlns2 $q $k $nmax master.txt $secs 7$q$k $k $((nmax/2)) $maxR $maxR 3 0 1 10 $ellmax > logs/sweep_${tag}_q${q}k${k}.log 2>&1
done
