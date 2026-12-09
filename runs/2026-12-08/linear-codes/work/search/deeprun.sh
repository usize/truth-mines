#!/bin/sh
# deeprun.sh jobsfile : run punctg2 with large margins on collected bases
while read q k f n; do
  nmax=256; [ $q = 3 ] && nmax=243; [ $q = 5 ] && nmax=130; [ $q = 7 ] && nmax=100; [ $q = 8 ] && nmax=130; [ $q = 9 ] && nmax=130
  ./punctg2 $q $k $nmax master.txt $f 0 1 8 8 4000000 0 3 5 > logs/deepb_$(basename $f .txt).log 2>&1
done < $1
