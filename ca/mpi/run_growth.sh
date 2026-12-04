#!/bin/bash
# Three-arm growth comparison: leaping vs block splitting (MLCG) vs MRG32k3a.
#
#   ./run_growth.sh [NREP] [P]        defaults: NREP = 20, P = 16
#
# Build first with the slab size you want, e.g. for a 128^3 array on 16 ranks:
#   make clean && make NPX=128 NPY=128 NPZ=8
#
# Each run gets its own folder runs/<arm>/rep<k>/ (growth.dat, stdout.txt,
# run_summary.dat).  All summary lines are collected in results/summary_all.dat.
# Runs already finished are skipped, so the script can be restarted.
set -u
NREP=${1:-20}
NP=${2:-16}
L=6500000          # block length per rank; replicate spacing = P*L (check max/L in stdout)
Y1=123             # base MLCG seed
MPIRUN=${MPIRUN:-"mpirun --oversubscribe -np $NP"}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HERE/results"
for arm in leap block mrg; do
  for ((k=0; k<NREP; k++)); do
    d="$HERE/runs/$arm/rep$k"
    if [ -s "$d/run_summary.dat" ]; then continue; fi
    mkdir -p "$d"
    cp "$HERE/cell3d.data" "$d/"
    printf '%s\n%s\n%s\n%s\n' "$arm" "$Y1" "$k" "$L" > "$d/rng.data"
    ( cd "$d" && $MPIRUN "$HERE/product" > stdout.txt 2>&1 )
    if [ -s "$d/run_summary.dat" ]; then
      cat "$d/run_summary.dat" >> "$HERE/results/summary_all.dat"
      echo "$(date '+%H:%M:%S')  $arm rep$k done: $(awk '{printf "%d steps, %.3f days", $7, $8}' "$d/run_summary.dat")"
    else
      echo "$(date '+%H:%M:%S')  $arm rep$k FAILED (see $d/stdout.txt)"
    fi
  done
done
grep -l "overran" "$HERE"/runs/block/rep*/stdout.txt 2>/dev/null && echo "WARNING: block overruns above"
echo "All done. Send back the folders results/ and runs/ (zip them)."
