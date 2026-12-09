#!/bin/bash
# Verify every code listed in codes/: file name K{q}_{n}_{R}_M{M}.txt
cd "$(dirname "$0")"
for f in codes/K*_M*.txt; do
  b=$(basename $f .txt); IFS=_ read -r Kq n R MM <<< "$b"; q=${Kq#K}; M=${MM#M}
  python3 check_covering.py $q $n $R $f $M | tail -1
done
