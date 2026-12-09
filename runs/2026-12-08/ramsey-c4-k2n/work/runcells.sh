#!/bin/bash
# usage: runcells.sh A B N timeout
A=$1;B=$2;N=$3;T=$4
f=out/k2_${A}_${B}_${N}.txt
timeout $T ./k2sa $N $A $B 20000000 0.4 $RANDOM > $f 2>/dev/null
if [ -s $f ]; then echo "FOUND $A $B $N"; else echo "none $A $B $N"; rm -f $f; fi
