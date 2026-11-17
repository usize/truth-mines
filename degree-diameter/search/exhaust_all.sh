#!/bin/sh
# Exhaustive shift search for ONE saved wiring, split over N processes.
# Prints a definite answer: either a graph with diameter <= K (which is then
# checked by the independent verifier), or "this wiring cannot do it".
# Usage: exhaust_all.sh STATE K [N]
set -u
cd "$(dirname "$0")/.."
state=$1; k=$2; n=${3:-8}
name=$(basename "$state" .state)
mkdir -p logs/exhaust results
i=0
while [ $i -lt $n ]; do
  nice -n 5 ./search/bin/exhaust -k "$k" -I "$state" -full -part "$i/$n" -O "states/${name}_x$i.state" -o "results/tmp_${name}_x$i.edges" > "logs/exhaust/${name}_part$i.log" 2>&1 &
  i=$((i + 1))
done
wait
if grep -l "^FOUND" logs/exhaust/${name}_part*.log >/dev/null 2>&1; then
  for f in results/tmp_${name}_x*.edges; do
    [ -s "$f" ] && echo "FOUND: $f" && ./verify/verify -f edges "$f" -k "$k" | grep -E "vertices|degrees|diameter:|RESULT"
  done
else
  best=$(grep -h "NOTFOUND" logs/exhaust/${name}_part*.log | sed -E 's/.*best score ([0-9]+).*/\1/' | sort -n | head -1)
  cand=$(grep -h "NOTFOUND" logs/exhaust/${name}_part*.log | sed -E 's/.*after ([0-9]+) candidates.*/\1/' | paste -sd+ - | bc)
  echo "NOTFOUND: $name has no shift assignment with diameter <= $k (all $cand candidates tried; best score $best)"
fi
