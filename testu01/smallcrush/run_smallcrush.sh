#!/bin/bash
# Build and run TestU01 SmallCrush on the MLCG (m = 2^31-1, a = 62,089,911).
# usage: ./run_smallcrush.sh /path/to/testu01-install
T=${1:-$HOME/testu01}
gcc -O2 smallcrush_mlcg.c -I$T/include -L$T/lib -ltestu01 -lprobdist -lmylib -lm -o smallcrush_mlcg || exit 1
export LD_LIBRARY_PATH=$T/lib
# args: seed y1, number of processors P, stream index i (P=1 -> serial), [optional multiplier]
for seed in 123 1 42 2024 55555 1234567 31415926 271828182 987654321 1999999999; do
  ./smallcrush_mlcg $seed 1 1 > serial_seed$seed.txt
done
for P in 4 16 64 256; do
  ./smallcrush_mlcg 123 $P 1  > leap_P${P}_i1.txt
  ./smallcrush_mlcg 123 $P $P > leap_P${P}_i$P.txt
done
./smallcrush_mlcg 123 1 1 16807 > ref_minstd16807.txt
./smallcrush_mlcg 123 1 1 48271 > ref_minstd48271.txt
grep -H -A12 "Summary results" *.txt | grep -E "eps|^\S+-\s+[0-9]+ |passed"
