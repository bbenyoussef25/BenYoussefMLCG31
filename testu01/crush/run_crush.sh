#!/bin/bash
# Build and run TestU01 Crush on the seven configurations of the article (two jobs in parallel).
cd "$(dirname "$0")"
# TestU01 installation (setup: ../bigcrush/setup_testu01.sh installs it in $HOME/testu01)
T=${TESTU01:-$HOME/testu01}; export LD_LIBRARY_PATH=$T/lib
[ -x crush ] || gcc -O2 crush.c -I$T/include -L$T/lib -ltestu01 -lprobdist -lmylib -lm -o crush
mkdir -p crush_out
# args: seed P i [multiplier]; output names c_seed_P_i_multiplier.txt
lane1(){ ./crush 123 1 1 > crush_out/c_123_1_1_62089911.txt 2>&1
         ./crush 123 1 1 16807 > crush_out/c_123_1_1_16807.txt 2>&1
         ./crush 123 4 4 > crush_out/c_123_4_4_62089911.txt 2>&1
         ./crush 123 256 256 > crush_out/c_123_256_256_62089911.txt 2>&1; }
lane2(){ ./crush 123 16 16 > crush_out/c_123_16_16_62089911.txt 2>&1
         ./crush 123 1 1 48271 > crush_out/c_123_1_1_48271.txt 2>&1
         ./crush 123 64 64 > crush_out/c_123_64_64_62089911.txt 2>&1; }
lane1 & lane2 & wait; echo ALLDONE > crush_out/DONE
