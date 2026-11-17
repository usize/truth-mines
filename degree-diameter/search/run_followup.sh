#!/bin/sh
# Unattended follow-up, started 2026-11-17 13:00: wait for the diameter-10 sweep (T2) to end, then run
# jobs/N1_all.txt with 6 search processes at low priority. Every find is checked by verify/verify
# on the spot and copied to results/. Look at progress with search/summary.sh; stop with search/stop_all.sh.
cd "$(dirname "$0")/.."
while [ ! -f logs/T2.done ]; do sleep 20; done
python3 search/sweep_lift.py jobs/N1_all.txt -j 6 > logs/N1.out 2>&1
touch logs/N1.done
