#!/bin/bash
# runK.sh tag timeout q n R r K iters  (env passed through: ICAND T0 HBEST HCLIMB)
tag=$1; to=$2; shift 2
timeout $to ../matcov5 $1 $2 $3 $4 $5 $RANDOM 100000 $6 m_K$1_$2_$3_r$4_K$5_$tag.txt > o_$tag.out 2> e_$tag.tmp
