#!/bin/bash
# Usage: ./run_bigcrush.sh [number_of_parallel_jobs]
# Runs the 7 BigCrush configurations, JOBS at a time (default: physical cores - 1).
cd "$(dirname "$0")"
export LD_LIBRARY_PATH="$HOME/testu01/lib"
PHYS=$(lscpu -p=Core,Socket | grep -v '^#' | sort -u | wc -l)
JOBS=${1:-$(( PHYS > 1 ? PHYS - 1 : 1 ))}
mkdir -p bc_out
echo "Starting 7 BigCrush runs, $JOBS at a time, at $(date)" | tee -a bc_out/progress.log
# order: most important first (seed y1, P, stream i, multiplier)
printf '%s\n' \
  "123 1 1 62089911" "123 16 16 62089911" "123 1 1 16807" "123 1 1 48271" \
  "123 4 4 62089911" "123 64 64 62089911" "123 256 256 62089911" |
xargs -P "$JOBS" -L 1 sh -c '
  f=bc_out/bc_$0_$1_$2_$3.txt
  if grep -q "Total CPU time" "$f" 2>/dev/null; then echo "skip (already done): $f" >> bc_out/progress.log; exit 0; fi
  echo "started  $0 $1 $2 $3  $(date)" >> bc_out/progress.log
  ./bigcrush $0 $1 $2 $3 > "$f" 2>&1
  echo "finished $0 $1 $2 $3  $(date)" >> bc_out/progress.log'
echo "All done at $(date)" | tee -a bc_out/progress.log
