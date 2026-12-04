# Single-process MPI reference, replicate 0: rerun with the intended rng.data

The original run of replicate 0 of the single-process reference (P = 1) had L = 6500000 in rng.data; the other
19 replicates have the intended L = 104000000 (= 1.04e8 / P). The run was repeated on 3 Dec 2026 with
L = 104000000 and the same code (identical to the published package), cell3d.data, and seed (y1 = 123, k = 0).

Result: identical.
  growth.dat        byte-identical (1335 lines)
  run_summary.dat   all 28 fields identical except field 16, the wall-clock time (27.35 s vs 32.76 s)
  stdout.txt        identical except the two timing lines (CPU and communication time)

Reason: in the leap construction L enters only through the replicate offset a^(k P L) y1, which is y1 for
k = 0, and through the block length of the block construction, which this run does not use. The published
per-run statistics of this replicate (per_run.csv, row serial,0) are therefore unchanged.

../runs/serial/rep0/ holds the rerun's rng.data and run_summary.dat (its growth.dat is identical to both); both runs are kept here.

orig/: the original run (rng.data with L = 6500000); rerun/: the rerun (L = 104000000).
