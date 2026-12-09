#!/bin/sh
# very large margins on the two parents with huge word lists (one at a time: memory)
./punctv 4 15 256 master.txt one_q4k15.txt 0 1 12 25 28000000 0 3 3 -1 0 > logs/big_q4k15.log 2>&1
./punctv 4 14 256 master.txt one_q4k14.txt 0 1 16 25 28000000 0 3 3 -1 0 > logs/big_q4k14.log 2>&1
