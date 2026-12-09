#!/bin/bash
# usage: runkst.sh N s A t B timeout T0
N=$1;s=$2;A=$3;t=$4;B=$5;T=$6;T0=${7:-0.3}
f=out/kst_${s}_${A}_${t}_${B}_${N}.txt
timeout $T ./kst $N $s $A $t $B 20000000 $T0 $RANDOM > $f 2>/dev/null
if [ -s $f ]; then echo "FOUND N=$N K$s,$A K$t,$B"; else echo "none N=$N K$s,$A K$t,$B"; rm -f $f; fi
