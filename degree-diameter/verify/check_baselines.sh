#!/bin/sh
# Milestone 1: both verifiers must reproduce the published numbers for records
# other people found, before we trust them on anything we find.
set -eu
cd "$(dirname "$0")/.."
[ -x verify/verify ] || cc -O2 -Wall -o verify/verify verify/verify.c
fail=0
grep -v '^#' data/baselines.manifest | while IFS='|' read -r name path fmt d k n; do
  [ -z "$name" ] && continue
  c=$(./verify/verify -f "$fmt" "data/baselines/$name" -d "$d" -k "$k" -n "$n" | grep RESULT || true)
  p=$(python3 verify/verify.py "$fmt" "data/baselines/$name")
  want="vertices $n "
  case "$p" in "$want"*"max degree $d  diameter $k") py=PASS;; *) py="FAIL ($p)";; esac
  printf '%-34s claimed (degree %2s, diameter %s, order %4s)   C: %s   Python: %s\n' "$name" "$d" "$k" "$n" "$c" "$py"
done
