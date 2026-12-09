#!/bin/sh
# deep.sh: larger margins / longer runs on the productive parent codes
./punctg2 3 11 243 master.txt one_q3k11.txt 0 1 7 20 6000000 0 3 6 > logs/deep_q3k11.log 2>&1
./punctg2 4 11 256 master.txt one_q4k11.txt 0 1 7 20 6000000 0 3 6 > logs/deep_q4k11.log 2>&1
./punctg2 4 14 256 master.txt one_q4k14.txt 0 1 7 20 6000000 0 3 6 > logs/deep_q4k14.log 2>&1
