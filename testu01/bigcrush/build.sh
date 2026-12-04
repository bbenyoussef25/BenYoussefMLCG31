#!/bin/bash
# Compiles the SmallCrush check and the BigCrush harness
set -e
cd "$(dirname "$0")"
T="$HOME/testu01"
gcc -O2 ../smallcrush/smallcrush_mlcg.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o smallcrush_mlcg
gcc -O2 bigcrush.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o bigcrush
echo "Built: ./smallcrush_mlcg and ./bigcrush"
