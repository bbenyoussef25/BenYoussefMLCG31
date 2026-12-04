#!/bin/bash
# ~10-second sanity check: must report exactly BirthdaySpacings and Collision as failed
cd "$(dirname "$0")"
export LD_LIBRARY_PATH="$HOME/testu01/lib"
./smallcrush_mlcg 123 1 1 > smallcrush_check.txt 2>&1
sed -n '/Summary results/,/All other tests/p' smallcrush_check.txt
