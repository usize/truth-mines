#!/bin/bash
# runs my checker on every item listed in PACK.md
cd /Users/Shared/eight-hours/c1209-9a475e/check
G=../claim/graphs
while read f n; do
  python3 -I mycheck.py $G/$f $n
done <<LIST
q5_n19_N28.txt 19
sa_n19_N28.txt 19
q7_n41_N54.txt 41
q9_n71_N88.txt 71
q11_n109_N130.txt 109
q13_n155_N180.txt 155
q17_n271_N304.txt 271
q19_n341_N378.txt 341
q23_n505_N550.txt 505
q25_n599_N648.txt 599
q27_n701_N754.txt 701
q29_n811_N868.txt 811
q31_n929_N990.txt 929
LIST
