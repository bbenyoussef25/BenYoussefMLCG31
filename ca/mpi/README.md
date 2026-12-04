# Parallel (MPI) 3D tissue-growth cellular automaton

The MPI slab-decomposition code of the 3D tissue-growth model (Ben Youssef,
2007 and 2015), with three random-number stream constructions and the
November 2026 corrections. This is the code of the paper's Section 4.6,
Table 11 and Figure A3 (Appendix A.2).

## Parallel algorithm

The global array NPX x NPY x (NPZ * P) is divided into P slabs of NPZ planes
along z, one per MPI process. Each process keeps copies of the neighbouring
faces as ghost layers. Cells that move or divide across a slab face are
exchanged with the alternating ordering of Ben Youssef (2015): in every step
the processes take two roles, role = mod(rank + step, 2), so neighbouring
slabs always have opposite roles and the roles swap every step.

* **First role**: compute the motion (then, in the same way, the division)
  of the local cells, send the cells that cross a face, with the updated face
  layers, to both neighbours, then insert the cells received from them.
* **Second role**: first insert the cells received from the neighbours and
  take their new faces as ghost layers, then compute the local motion and
  send the crossing cells.

A crossing cell therefore always finds its target site empty: no cell is
lost, duplicated or displaced, and no random numbers are spent on
collisions. This is in `xchg.f` and in the main loop of `main3d.f`.

## Stream constructions (first line of `rng.data`)

| arm | streams |
|---|---|
| `leap`  | rank r starts at a^r y1 and uses A = a^P mod m (leaping; the original code) |
| `block` | rank r uses a, starting at a^(rL) y1 (block splitting) |
| `mrg`   | MRG32k3a, rank r uses RngStreams stream kP + r |

MLCG: m = 2^31 - 1, a = 62,089,911. With P = 1 the `leap` arm is the single
MLCG stream. Replicate k starts at y1(k) = a^(kPL) y1 (disjoint segments of
length PL). `rng.data`:

```
leap        arm
123         y1
0           k, replicate number
6500000     L, block length per rank
```

## Requirements

```
sudo apt install gfortran openmpi-bin libopenmpi-dev make python3-numpy python3-scipy python3-matplotlib
```

## Build and run

```
make clean && make NPX=128 NPY=128 NPZ=8      # slab per rank: global 128 x 128 x (8 P)
mpirun --oversubscribe -np 16 ./product        # in a folder with cell3d.data and rng.data
```

NPZ must be at least 2 when P > 1. `make clean` is needed after a size change.

Scripts:

* `run_growth.sh [NREP] [P]`: the three arms, NREP replicates, on P ranks
  (folders `runs/<arm>/rep<k>/`).
* `runall.sh`: the paper's set, 20 replicates of the three arms on 16 ranks
  and of the single stream on one rank (`runs/serial`). It expects
  `p16/product` (built with NPZ=8) and `p1/product` (built with NPZ=128) next
  to it; remove `--allow-run-as-root` if you do not run as root.
* `python3 ../../stats/analyze_growth_mpi.py .`: tests and Figure A3 in `results/`. `tests.txt`
  includes Kruskal-Wallis tests of the per-run direction fractions between the
  parallel arms (Bonferroni over the six directions) and two-sided Mann-Whitney
  tests of the single process against each parallel arm in each direction, with
  Bonferroni and Holm adjustment over the 18 tests per kind (6 directions x 3 arms).

`cell3d.data` has the parameters of the paper; `ncells` is the TOTAL number
of seed cells (210 = 0.01 % of 128^3), divided among the ranks: rank r seeds
floor(ncells/P) cells and the last mod(ncells, P) ranks one more, uniformly in
its own slab with its own stream.

## Output

* `growth.dat` (rank 0): step, days, cells, confluence, average speed;
* `run_summary.dat`: arm, rep, P, NPX, NPY, NPZ (global), steps, days,
  confluence, average speed, maximum / minimum / total draws per rank, R,
  block-overrun flag, CPU time, division counts E N W S U D, migration
  counts E N W S U D;
* `stdout.txt`, with `Crossers into occupied sites = 0` and the final number
  of cells, so that conservation (final cells = seeds + divisions) can be
  checked.

## Changes from the original code (marked in the source)

1. Portability: `implicit none` before `include 'mpif.h'`; build with
   `-std=legacy -fallow-argument-mismatch -ffixed-line-length-132` (several
   statements extend past column 72 and were silently truncated).
2. dt = 0.2 h: `part` = 90, `incr(90+1)`; days = step/120.
3. Cell-state encoding: dir x 10^6 + persistence x 10^4 + phase, as in the
   serial code (the original dir x 1000 + persistence x 100 + phase overflows
   when the phase counter exceeds 99 with dt = 0.2 h).
4. Face cells that move or divide inward (`moveft3d.f`, `growft3d.f`): such a
   cell matched no branch and froze, or its daughter was also sent to the
   neighbour (duplication); fixed.
5. Exchange across slab faces: the alternating protocol above (`xchg.f`)
   replaces the collision routines `lresmocol`, `lresmocol2`, `grorescol`
   and `grorescol2`, whose displacement scheme lost about 28,000 cells per
   run at 64^3 with P = 8.
6. Balanced seeding (above), the three stream arms (`rng_arms.f90`,
   `prng_streams.f90`, `power_mod.f`) and double-precision uniforms.
7. Outputs `growth.dat`, `run_summary.dat` and the conservation check.

## Validation

* Conservation is exact in every run (80 runs at 64^3 and 80 at 128^3).
* 64^3, 262 cells, 10 runs each: time to confluence for P = 4, 8, 16 within
  0.4 % of P = 1 (Welch p >= 0.28), in all three arms; isotropic division
  directions.
* 128^3, 210 cells, 20 runs each: P = 1 11.135 days (serial code 11.130);
  P = 16 leaping 11.109, block splitting 11.110, MRG32k3a 11.133 days; all
  equivalent within +-1 %.
* R is 29.3 with one rank; with P ranks it is higher by
  (P - 1)(NPX + NPY) draws per step, because each rank shuffles the rows and
  columns of its own slab (+2.4 draws per site at 128^3 with P = 16).

## Stream check

`rngcheck/` runs the seed initialization (`randmze`) and the leaped generator (`randmlc`) of `rng_arms.f90`
for one rank without starting MPI and compares the states with `rngcheck/expected.txt`; see its README.
