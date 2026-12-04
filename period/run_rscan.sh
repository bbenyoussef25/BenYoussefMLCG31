#!/bin/bash
# R scan: single MLCG stream (original serial algorithm), sizes x densities.
HERE=$(cd "$(dirname "$0")" && pwd)
one() {
  N=$1; dens=$2
  n=$(python3 -c "print(max(1, round($dens/100*$N**3)))")
  d="$HERE/runs/N${N}_d${dens}"
  [ -s "$d/run_summary.dat" ] && return 0
  rm -rf "$d"; mkdir -p "$d"
  sed "s/^210\t\t! ncells.*/$n\t\t! ncells/" "$HERE/base.data" > "$d/cell3d.data"
  printf 'serial\n1\n123\n0\n0\n' > "$d/rng.data"
  ( cd "$d" && "$HERE/bin/product_$N" > stdout.txt 2>&1 )
  echo "$(date +%H:%M:%S) N=$N dens=$dens% cells=$n: $(awk '{printf "%d steps, %.3f days, R = %.3f", $7, $8, $13}' "$d/run_summary.dat" 2>/dev/null || echo FAILED)"
}
export -f one; export HERE
for N in 415 400 320 256 200 160 128 100; do for dens in 10 1 0.1 0.01; do echo "$N $dens"; done; done \
  | xargs -P 2 -n 2 bash -c 'one "$0" "$1"'
echo "All done"
