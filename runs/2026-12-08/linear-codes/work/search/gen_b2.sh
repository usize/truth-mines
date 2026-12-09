#!/bin/sh
# dense base lists (constacyclic codes) for the puncturing search
for spec in "5 10 130 100 190" "7 8 100 75 160" "5 11 130 100 190" "7 9 100 75 160" "8 8 130 100 190" "9 7 130 100 190" "5 12 130 100 190" "7 10 100 75 160" "8 9 130 100 190" "9 8 130 100 190" "5 8 130 100 190" "7 7 100 75 160" "8 7 130 100 190" "9 6 130 100 190" "5 13 130 100 190" "8 10 130 100 190" "9 9 130 100 190" "7 11 100 75 160"; do
  set -- $spec
  python3 hlist.py $1 $2 $3 4000 $4 $5 2>/dev/null | sort -k1,1nr -s > b2_q$1k$2.part
  mv b2_q$1k$2.part b2_q$1k$2.txt
done
