#!/bin/sh
# What has been found and verified so far, and how far along the sweeps are.
cd "$(dirname "$0")/.."
echo "Verified graphs in results/ (each passed verify/verify when it was found):"
ls results | grep -E '^d[0-9]+_k[0-9]+_n[0-9]+_.*\.edges$' | sed -E 's/^d([0-9]+)_k([0-9]+)_n([0-9]+)_.*/  degree \1  diameter \2  vertices \3/' | sort | uniq -c
echo
echo "Sweep logs (jobs finished / verified finds):"
for f in logs/*.out; do [ -f "$f" ] && printf '  %-12s %4s jobs, %s finds\n' "$(basename "$f" .out)" "$(grep -c '^\[' "$f")" "$(grep -c 'FOUND  verify=PASS' "$f")"; done
echo
echo "Still running: $(pgrep -f 'search/bin/lift' | wc -l | tr -d ' ') search processes"
