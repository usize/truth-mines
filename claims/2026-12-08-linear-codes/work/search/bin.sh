#!/bin/sh
for k in 16 17 18 19 20 21 22 23 24 25 12 13 14 15; do
  ./punctg3 2 $k 256 master.txt ge_q2k${k}_m255.txt 0 1 6 4 6000000 0 3 3 > logs/bin_q2k$k.log 2>&1
done
