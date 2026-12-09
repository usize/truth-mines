#!/bin/bash
# grep a directory tree for any mention of the 11 claimed cells in common notations
dir="$1"
for c in "6 7 3" "6 8 3" "6 8 4" "6 9 3" "6 9 4" "6 9 5" "6 10 4" "6 10 5" "10 8 3" "14 7 2" "15 6 2"; do
  set -- $c; q=$1; n=$2; R=$3
  pat="K_?\{?$q\}?\(? ?$n, ?$R ?\)|K${q}_${n}_${R}([^0-9]|$)|q_?=?${q}[_, ]+n_?=?${n}[_, ]+[Rr]_?=?${R}([^0-9]|$)|\"q\": ?$q, ?\"n\": ?$n, ?\"[Rr]\": ?$R([^0-9]|$)|^$q,$n,$R,|[^0-9]$q,$n,$R,[0-9]"
  echo "=== cell K_$q($n,$R)"
  grep -rIEn --exclude-dir=.git --exclude-dir=.lake "$pat" "$dir" 2>/dev/null | cut -c1-260 | head -${2:-12}
done
