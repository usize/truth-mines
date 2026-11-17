#!/bin/sh
# Calibration of the scorer: run the search on small cases over six fields, write every code that ties
# the table, and ask the independent checker (verify/mindist.py) for the true minimum distance of a sample.
# The two must agree exactly. Usage: sh verify/crosscheck.sh
cd "$(dirname "$0")/.."
rm -rf results/test; mkdir -p results/test
while read q k maxp; do
  search/bin/qt -q $q -k $k -bounds data/bounds_q$q.tsv -P $maxp -N 90 -top 1 -pool 400 -iters 15000 -out results/test -ties 2>/dev/null |
    awk -v q=$q -v k=$k '{c[$1]++} END{printf "q=%s k=%s: blocks %d, ties %d, below %d, records %d\n", q, k, c["block"], c["TIE"], c["below"], c["RECORD"]+c["RECORD-BLOCK"]}'
done <<LIST
7 4 30
8 3 20
9 3 20
4 5 25
5 5 30
3 6 30
LIST
bad=0; n=0
for f in $(ls results/test/*.gen | awk 'NR%7==1'); do
  d=$(echo $f | sed -E 's/.*_d([0-9]+)\.gen/\1/'); n=$((n+1))
  r=$(python3 verify/mindist.py $f -d $d | tail -1)
  case "$r" in *PASS*) ;; *) bad=$((bad+1)); echo "$f $r";; esac
done
echo "$(ls results/test/*.gen | wc -l | tr -d ' ') codes written; $n checked independently; $bad disagreements"
