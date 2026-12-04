#!/bin/bash
# 20 replicates: leap/block/mrg on P = 16 and the single stream on P = 1 (folder runs/serial).
# Every run uses replicate spacing P*L = 104,000,000 draws, so replicates never overlap (L = 6.5e6 on
# 16 ranks, 1.04e8 on one; a run uses about 6.2e7 draws).
# Needs p16/product (make NPX=128 NPY=128 NPZ=8) and p1/product (NPZ=128)
# next to this script, and cell3d.data (210 seeds). Drop --allow-run-as-root if not root.
H=$(cd "$(dirname "$0")" && pwd)
run(){ arm=$1; P=$2; tag=$3; k=$4; d=$H/runs/$tag/rep$k; [ -s $d/run_summary.dat ] && return; mkdir -p $d; cp $H/cell3d.data $d/
  printf '%s\n123\n%d\n%d\n' $arm $k $((104000000/P)) > $d/rng.data   # L = 6.5e6 on 16 ranks; replicate spacing P*L = 1.04e8 for every P
  (cd $d && mpirun --oversubscribe --allow-run-as-root -np $P $H/p$P/product > stdout.txt 2>&1); echo "$tag $k $(awk '{print $7,$8}' $d/run_summary.dat)"; }
for k in $(seq 0 19); do for a in leap block mrg; do run $a 16 $a $k; done; run leap 1 serial $k; done
echo ALLDONE
