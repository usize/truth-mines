#!/bin/sh
for k in 13 12 11; do
  ./punctg 4 $k 256 master.txt f_q4k${k}_m255.txt 0 1 3 4 1500000 0 4 10 > logs/f_q4k${k}_m255.log 2>&1
done
for k in 14 13 12 11; do
  awk '{for(mu=1;mu<4;mu++)print "E",mu,$0}' f_q4k${k}_m255.txt > e_q4k${k}_m255.txt
  ./punctg 4 $k 256 master.txt e_q4k${k}_m255.txt 0 1 3 4 1500000 0 4 10 > logs/e_q4k${k}_m255.log 2>&1
done
