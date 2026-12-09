#!/bin/sh
# gen_f3.sh q "m list" "k list" tag : complete lists for given lengths; then run punctg2 plain and extended
q=$1; ms=$2; ks=$3; tag=$4; nmax=256; [ $q = 3 ] && nmax=243; [ $q = 5 ] && nmax=130; [ $q = 7 ] && nmax=100; [ $q = 8 ] && nmax=130; [ $q = 9 ] && nmax=130
for k in $ks; do
  f=g_q${q}k${k}_$tag.txt; : > $f
  for m in $ms; do timeout 600 python3 hfull.py $q $k $m 400000 2>/dev/null >> $f; done
  awk -v q=$q '{print; for(mu=1;mu<q;mu++)print "E",mu,$0}' $f > ge_q${q}k${k}_$tag.txt
  ./punctg2 $q $k $nmax master.txt ge_q${q}k${k}_$tag.txt 0 1 3 4 1500000 0 4 10 > logs/ge_q${q}k${k}_$tag.log 2>&1
done
