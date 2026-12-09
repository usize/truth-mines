#!/bin/sh
# re-derive the construction stated in each submission file header (plain cyclic parents only)
cd /Users/Shared/eight-hours/1208-b4af33
for f in submission/codes/*.txt; do
  case $f in *gf4_*) python3 tools/verify_descr4.py $f | grep -c "same code as file: True" ;; *) python3 tools/verify_descr.py $f | grep -c "same code as file: True" ;; esac
done | sort | uniq -c
