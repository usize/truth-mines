#!/bin/sh
# usage: sweep2.sh tag secs ellmin ellmax maxR "q:k q:k ..."
tag=$1; secs=$2; ellmin=$3; ellmax=$4; maxR=$5; shift 5
for qk in $1; do q=${qk%%:*}; k=${qk##*:}
  nmax=130; [ $q = 7 ] && nmax=100; [ $q = 4 ] && nmax=256; [ $q = 3 ] && nmax=243; [ $q = 2 ] && nmax=256
  ./qtx $q $k $nmax master.txt $secs 9$q$k $k $((nmax/2)) $maxR $maxR 5 0 1 10 $ellmax 2000 $ellmin 0 > logs/sweep_${tag}_q${q}k${k}.log 2>&1
done
