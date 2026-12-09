#!/bin/bash
# Runs the claim's own checker (after mine had answered) on every file, for comparison.
CL=/Users/Shared/eight-hours/c1209-1abde2/claim
for f in $CL/codes/K*_M*.txt; do
  b=$(basename $f .txt); IFS=_ read -r Kq n R MM <<< "$b"; q=${Kq#K}; M=${MM#M}
  echo "### $b"; python3 $CL/check_covering.py $q $n $R $f $M; echo "exit=$?"
done
