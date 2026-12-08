#!/bin/sh
# runk.sh q k mlo mhi tag maxmarg secs : complete lists for lengths mhi..mlo (descending), plain + extended, then puncturing search
q=$1; k=$2; mlo=$3; mhi=$4; tag=$5; mm=${6:-8}; secs=${7:-5}
nmax=256; [ $q = 3 ] && nmax=243; [ $q = 5 ] && nmax=130; [ $q = 7 ] && nmax=100; [ $q = 8 ] && nmax=130; [ $q = 9 ] && nmax=130
f=g_q${q}k${k}_$tag.txt
if [ ! -s $f ]; then : > $f.part; m=$mhi; while [ $m -ge $mlo ]; do timeout ${TMO:-400} python3 hfull.py $q $k $m 400000 2>/dev/null >> $f.part; m=$((m-1)); done; mv $f.part $f; fi
awk -v q=$q '{print; for(mu=1;mu<q;mu++)print "E",mu,$0}' $f > ge_q${q}k${k}_$tag.txt
./punctg3 $q $k $nmax master.txt ge_q${q}k${k}_$tag.txt 0 1 $mm $secs 4000000 0 3 5 > logs/rk_q${q}k${k}_$tag.log 2>&1
