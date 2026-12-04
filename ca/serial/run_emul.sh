#!/bin/bash
# Growth comparison with emulated P-processor streams (serial code):
#   arms serial (one stream, global seeding), serialb (one stream, balanced
#   seeding over P slabs), leap, block, mrg; NREP replicates each.
#
#   make clean && make NPX=128 NPY=128 NPZ=128
#   ./run_emul.sh [NREP] [P] [JOBS]      defaults: 20, 16, cores-1
#
# Each run: runs/<arm>/rep<k>/ ; summary lines: results/summary_all.dat.
# Finished runs are skipped, so the script can be restarted.
set -u
NREP=${1:-20}; P=${2:-16}
JOBS=${3:-$(( $(nproc) > 1 ? $(nproc) - 1 : 1 ))}
L=6500000            # draws per virtual processor (1.56 x the pilot maximum); replicate spacing P*L
Y1=123
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HERE/results"
one() {   # arm k
  local arm=$1 k=$2 d="$HERE/runs/$1/rep$2" p=$P
  [ -s "$d/run_summary.dat" ] && return 0
  rm -rf "$d"; mkdir -p "$d"; cp "$HERE/cell3d.data" "$d/"
  printf '%s\n%s\n%s\n%s\n%s\n' "$arm" "$p" "$Y1" "$k" "$L" > "$d/rng.data"
  ( cd "$d" && "$HERE/product" > stdout.txt 2>&1 )
  if [ -s "$d/run_summary.dat" ]; then
    echo "$(date +%H:%M:%S) $arm rep$k: $(awk '{printf "%d steps, %.3f days, R = %.2f", $7, $8, $13}' "$d/run_summary.dat")"
  else
    echo "$(date +%H:%M:%S) $arm rep$k FAILED (see $d/stdout.txt)"
  fi
}
export -f one; export HERE P L Y1
for arm in serial serialb leap block mrg; do
  for ((k=0; k<NREP; k++)); do echo "$arm $k"; done
done | xargs -P "$JOBS" -n 2 bash -c 'one "$0" "$1"'
cat "$HERE"/runs/*/rep*/run_summary.dat > "$HERE/results/summary_all.dat"
grep -l "overran" "$HERE"/runs/block/rep*/stdout.txt 2>/dev/null && echo "WARNING: block overruns above"
echo "Done: $(wc -l < "$HERE/results/summary_all.dat") runs in results/summary_all.dat"
