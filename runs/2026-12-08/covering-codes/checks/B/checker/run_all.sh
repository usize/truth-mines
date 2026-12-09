#!/bin/bash
# Runs my checker on all 11 items. Arg1: codes dir. Brute-force cross-check: all points for small spaces, 20000 random points otherwise.
CODES="$1"; C="$(dirname "$0")/covcheck"
run() { echo "### item $1: K_$2($3,$4) <= $5   file $6"; sha256sum "$CODES/$6" | cut -c1-64; "$C" $2 $3 $4 "$CODES/$6" $7; echo "exit=$?"; echo; }
run 1 6 7 3 216 K6_7_3_M216.txt -1
run 2 6 8 3 864 K6_8_3_M864.txt -1
run 3 6 8 4 144 K6_8_4_M144.txt -1
run 4 6 9 3 3888 K6_9_3_M3888.txt 200000
run 5 6 9 4 648 K6_9_4_M648.txt -1
run 6 6 9 5 108 K6_9_5_M108.txt -1
run 7 6 10 4 2592 K6_10_4_M2592.txt 200000
run 8 6 10 5 432 K6_10_5_M432.txt 2000000
run 9 10 8 3 10000 K10_8_3_M10000.txt 100000
run 10 14 7 2 76832 K14_7_2_M76832.txt 20000
run 11 15 6 2 10125 K15_6_2_M10125.txt 100000
