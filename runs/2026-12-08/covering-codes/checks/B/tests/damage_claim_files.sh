#!/bin/bash
# Damage each claimed file (a) drop the first word, (b) drop the last word, (c) check at radius R-1; my checker must FAIL each.
CL=/Users/Shared/eight-hours/c1209-1abde2/claim/codes; C=/Users/Shared/eight-hours/c1209-1abde2/check/checker/covcheck; D=/Users/Shared/eight-hours/c1209-1abde2/check/tests/damaged
for f in $CL/K*_M*.txt; do
  b=$(basename $f .txt); IFS=_ read -r Kq n R MM <<< "$b"; q=${Kq#K}
  tail -n +2 $f > $D/${b}_nofirst.txt; head -n -1 $f > $D/${b}_nolast.txt
  r1=$($C $q $n $R $D/${b}_nofirst.txt | grep -E "covering_radius|RESULT" | tr '\n' ' ')
  r2=$($C $q $n $R $D/${b}_nolast.txt | grep -E "covering_radius|RESULT" | tr '\n' ' ')
  r3=$($C $q $n $((R-1)) $f | grep -E "RESULT" | tr '\n' ' ')
  echo "$b | first word removed: $r1 | last word removed: $r2 | at radius R-1: $r3"
  rm -f $D/${b}_nofirst.txt $D/${b}_nolast.txt
done
