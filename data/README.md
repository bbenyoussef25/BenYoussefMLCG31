# data — run records of the replicate studies (128^3, 20 replicates per configuration)

summary.csv                 one line per study and configuration: largest and smallest per-processor maximum
                            over the 20 replicates, the segment each stream may use, the smallest margin
<study>/max_draws.csv       one line per run (arm, rep, P, steps, days, max/min draws per processor, total draws,
                            R, L, segment, overrun flag, margin = segment - max draws)
<study>/runs/<arm>/rep<k>/  the run's own growth.dat (growth curve), run_summary.dat and rng.data (emul210, mpi210)
mpi210/rerun_rep0/          original and rerun files of the MPI single-process replicate 0 (see below)

Studies: emul210 (serial emulation, P = 16, 210 seed cells, 100 runs), emul2097 (2097 seed cells, 100 runs),
mpi210 (MPI on 16 ranks and the single-process reference, 210 seed cells, 80 runs).

run_summary.dat fields (one line per run)
  emulation: arm rep P nx ny nz iter days confluence maxdraw mindraw totdraw R overrun cpu div(E N W S U D) mig(E N W S U D)
  MPI:       arm rep P nx ny nz iter days confluence avgspeed maxdraw mindraw totdraw R overrun wall div(6) mig(6)
  maxdraw/mindraw: largest/smallest number of draws of any (virtual) processor; R = totdraw / 128^3.

Segment per stream
  leap and block arms: L = 6.5e6 numbers per processor (rng.data, last line).
  single-stream arms (serial, serialb): one stream per replicate, replicates spaced
    P L = 16 x 6.5e6 = 1.04e8 apart (MPI serial run at P = 1: L = 1.04e8 in rng.data).
  mrg: RngStreams streams 2^127 numbers apart; no limit applies.

Notes
  emul2097: the individual run folders are not available, but their run_summary.dat lines are, collected in
  ../stats/results/emul2097/summary_all.dat (one line per run, same fields as run_summary.dat);
  emul2097/max_draws.csv is built from it. For every study, summary_all.dat agrees with the draw tables, and for
  emul210 and mpi210 with every raw run_summary.dat apart from the CPU or wall-clock time.
  For the two studies with run folders, the per-run maximum draws match the published per_run.csv in all 180 runs.
  growth.dat: one line per time step (iter, days, cells, confluence); the analysis scripts read it.
  Running ../stats/analyze_growth.py data/emul210 and ../stats/analyze_growth_mpi.py data/mpi210 from the repository
  root on these folders reproduces per_run.csv, tests.txt, arm_summary.csv and table_growth.tex of
  ../stats/results/emul210 and mpi210 byte for byte (summary_all.dat differs only in the CPU/wall-clock times).
  emul2097 has no run folders and no growth curves.
  No run overran its segment (overrun flag F / False in every run). Largest per-processor consumption:
  leap/block arms 4,321,719 (emul210, block, rep 15; margin 2.18e6 below L);
  single-stream arms 61,619,683 (mpi210, serial, rep 17; margin 4.24e7).

Separate rerun of the MPI single-process reference, replicate 0 (3 Dec 2026)
  In the original run of mpi210/serial/rep0, rng.data held L = 6500000 instead of the intended L = 104000000
  used by the other 19 single-process replicates. This replicate was therefore rerun separately with
  L = 104000000 and the same code, cell3d.data, and seed (y1 = 123, k = 0).
  The rerun did not change any result: growth.dat is byte-identical, and run_summary.dat agrees in every field
  except the wall-clock time (steps 1333, T_conf 11.1083 days, 61,380,175 draws, R = 29.2683, identical
  division and migration counts). The published per-run statistics (per_run.csv, row serial,0) and all results
  of the paper are unaffected. This is expected: in the leap construction L enters only through the replicate
  offset a^(k P L) y1, which equals y1 for k = 0.
  mpi210/runs/serial/rep0/ holds the rerun's rng.data and run_summary.dat (its growth.dat is byte-identical); the original and rerun files are kept
  side by side in mpi210/rerun_rep0/.
