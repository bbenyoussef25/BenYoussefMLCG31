# Serial CA with emulated P-processor random-number streams

The serial 3D tissue-growth program (the original sequential code) with a new
random-number layer that reproduces the streams a P-processor slab
decomposition would use. This is the code of the paper's main
growth-statistics comparison (Section 3.8, Table 10, Figure 14) and of the
random-number consumption scan (Section 4.4, arm `serial`).

## Idea

The array is divided into P slabs of NPZ/P planes along z, as in the MPI code.
Every random number drawn on behalf of a cell (division, choice of division
site, change of direction) is taken from the stream of the slab ("virtual
processor") that owns the cell: `growft3d` sets the owner from the cell's z,
`moveft3d` from the plane being processed, and `movdir3d` inherits it. The
random ordering of rows, columns and planes uses virtual processor 1.
Seeding is balanced: processor r = 1..P seeds floor(ncells/P) cells and the
last mod(ncells, P) processors one more, uniformly within its own slab with
its own stream. The CA update rules are those of the serial program in every
arm, so only the random-number streams differ between arms.

## Arms (first line of `rng.data`)

| arm | streams |
|---|---|
| `serial`  | one MLCG stream, global seeding: identical to the serial program |
| `serialb` | one MLCG stream, balanced seeding over the P slabs |
| `leap`    | processor r starts at a^r y1 and uses A = a^P mod m (leaping) |
| `block`   | processor r uses a, starting at a^(rL) y1 (block splitting) |
| `mrg`     | MRG32k3a, processor r uses RngStreams stream kP + r |

MLCG: m = 2^31 - 1, a = 62,089,911. Replicate k of every MLCG arm starts at
y1(k) = a^(kPL) y1, so the replicates use disjoint consecutive segments of
length PL of the MLCG cycle (the same segments in all MLCG arms).
Uniforms are x/m in double precision; MRG32k3a returns its double output.

`rng.data` (written by `run_emul.sh`):

```
leap        arm
16          P (must divide NPZ)
123         y1, base seed of the MLCG arms
0           k, replicate number
6500000     L, block length per processor (replicate spacing P*L)
```

## Requirements

```
sudo apt install gfortran make python3-numpy python3-scipy python3-matplotlib
```

## Build and run

```
make clean && make NPX=128 NPY=128 NPZ=128
./run_emul.sh 20 16          # NREP, P [, parallel jobs]; about 25 s per run at 128^3
python3 ../../stats/analyze_growth.py .   # writes results/
```

A single run: put `cell3d.data` and an `rng.data` in a folder and start
`./product` there. `cell3d.data` has the parameters of the paper (as in
`serial_code`; 210 seed cells; set `ncells` = 2097 for the 0.1 % runs).

## Output

Per run (`runs/<arm>/rep<k>/`): the serial program's usual files, plus

* `growth.dat`: step, days, cells, confluence;
* `run_summary.dat`: arm, rep, P, NPX, NPY, NPZ, steps, days, confluence,
  maximum / minimum / total draws per virtual processor, R, block-overrun
  flag (T/F), CPU time, division counts E N W S U D, migration counts E N W S U D;
* `stdout.txt`, which also prints `Uniforms outside (0,1) (must be 0): 0`.

`../../stats/analyze_growth.py` writes to `results/`: `per_run.csv`, `arm_summary.csv`,
`tests.txt` (Welch, Kolmogorov-Smirnov and TOST equivalence tests, isotropy
tests, and Kruskal-Wallis tests of the per-run direction fractions between the
arms with balanced seeding, Bonferroni-adjusted over the six directions), `table_growth.tex` and `fig14_growth.pdf/.png` (Figure 14;
`LAYOUT=row python3 ../../stats/analyze_growth.py .` gives a one-row version).

## Files

`rng_emul.f90` (stream layer; replaces `randmze.f` / `randmlc.f`),
`prng_streams.f90` (MLCG jump-ahead and MRG32k3a RngStreams), and the serial
program's routines, with the owner bookkeeping and the balanced seeding added
to `main3d.f`, `spr3d.f`, `growft3d.f` and `moveft3d.f`.

## Validation

With the arm `serial` the code reproduces the serial program exactly (64^3,
262 cells, seed 123: 1060 steps and 7,854,304 draws in both). The paper's
128^3 results (20 replicates per arm) are in `../../stats/results/`.
