# MPI slab code: validation at 64 x 64 x 64, 262 seeds (0.1 %), dt = 0.2 h, fac = 1

| code | arm | P | runs | T_conf (days) mean ± SD | vs P = 1 | Welch p | R | unaccounted cells | Up+Down share of divisions |
|---|---|---|---|---|---|---|---|---|---|
| fixed | leap | 1 | 10 | 8.742 ± 0.089 | +0.00% |  | 29.79 | 0 | 33.3% |
| fixed | leap | 4 | 10 | 8.761 ± 0.075 | +0.21% | 0.62 | 31.37 | 0 | 33.3% |
| fixed | leap | 8 | 10 | 8.719 ± 0.050 | -0.27% | 0.48 | 33.34 | 0 | 33.3% |
| fixed | block | 8 | 10 | 8.760 ± 0.064 | +0.20% | 0.62 | 33.43 | 0 | 33.3% |
| fixed | mrg | 8 | 10 | 8.713 ± 0.082 | -0.34% | 0.44 | 33.33 | 0 | 33.3% |
| fixed | leap | 16 | 10 | 8.711 ± 0.065 | -0.36% | 0.38 | 37.43 | 0 | 33.3% |
| fixed | block | 16 | 10 | 8.707 ± 0.045 | -0.41% | 0.28 | 37.41 | 0 | 33.3% |
| fixed | mrg | 16 | 10 | 8.705 ± 0.057 | -0.43% | 0.28 | 37.42 | 0 | 33.3% |
| old face protocol | leap | 8 | 2 | 9.108 ± 0.047 | +4.18% | 0.00 | 37.42 | -28063 to -28017 | 33.4% |

"unaccounted cells" = final cells − seeds − counted divisions; it must be 0.
The "old face protocol" rows are the code before the November 2026 change
(7-digit encoding and face-move fixes already applied, collision routines
still in use): about 28,000 cells are lost at slab faces in each run and
replaced by extra divisions, which delays confluence by about 4 %.

R rises with P only because every rank shuffles its own row, column and
plane order in every step: P (npx + npy + npz/P) draws per step instead of
npx + npy + npz for P = 1 (npz = global z size). The predicted increase,
steps × [P (npx + npy) + npz − (npx + npy + npz)] / sites, is +1.5, +3.6 and
+7.7 draws per site for P = 4, 8 and 16, which matches the table. The
random numbers drawn for cell events (R ≈ 29.8) do not depend on P.
