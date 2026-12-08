#!/bin/sh
# generic job worker: pops the first line of jobs.txt and runs it with sh -c
while :; do
  until mkdir jlock 2>/dev/null; do sleep 1; done
  line=$(head -1 jobs.txt 2>/dev/null); tail -n +2 jobs.txt > jobs.tmp 2>/dev/null; mv jobs.tmp jobs.txt; rmdir jlock
  [ -z "$line" ] && { sleep 20; continue; }
  sh -c "$line"
done
