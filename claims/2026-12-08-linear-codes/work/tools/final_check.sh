#!/bin/bash
cd /Users/Shared/eight-hours/1208-b4af33/submission
s=$(date +%s)
./check codes/*.txt > /tmp/final_all.txt 2>&1
e=$(date +%s)
echo "seconds=$((e-s))" > /tmp/final_time.txt
