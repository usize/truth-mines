#!/bin/sh
# complete (up to equivalence) constacyclic base lists: gen_f2.sh q mmin mmax "k list"
q=$1; mmin=$2; mmax=$3; ks=$4
for k in $ks; do
  : > f2_q${q}k$k.part
  m=$mmax
  while [ $m -ge $mmin ]; do
    timeout 300 python3 hfull.py $q $k $m 300000 2>/dev/null >> f2_q${q}k$k.part
    m=$((m-1))
  done
  mv f2_q${q}k$k.part f2_q${q}k$k.txt
  echo "$q $k f2_q${q}k$k.txt" >> queue.txt
done
