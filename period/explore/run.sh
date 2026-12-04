#!/bin/bash
R=$(cd "$(dirname "$0")/.." && pwd)
for n in p02 p1; do ( cd $R/explore/$n && $R/bin/product_128 > stdout.txt 2>&1; echo "$n: $(awk '{printf "%d steps, %.3f days, R = %.3f", $7, $8, $13}' run_summary.dat)" ) & done
wait; echo "All done"
