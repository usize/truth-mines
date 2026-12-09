#!/bin/bash
# kill covlw processes whose args contain all given words (matching only processes named covlw*)
for pid in $(pgrep -x covlw4) $(pgrep -x covlw5) $(pgrep -x covlw3); do
  a=$(tr '\0' ' ' < /proc/$pid/cmdline)
  ok=1; for w in "$@"; do [[ "$a" == *"$w"* ]] || ok=0; done
  [ $ok = 1 ] && { echo "kill $pid $a"; kill $pid; }
done
