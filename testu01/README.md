# testu01 — empirical test batteries (TestU01 1.2.3)

Install TestU01 once with `bigcrush/setup_testu01.sh` (into `$HOME/testu01`; set `TESTU01=/path` to use
another installation). The drivers wrap the generator with `unif01_CreateExternGen01` (u_n = x_n/m).
Arguments of the MLCG drivers: `seed P i [multiplier]` — P = 1 is the serial generator; for P > 1 the
driver tests stream i of the leaped decomposition (multiplier a^P mod m, start a^(i−1) y1).

| Folder | Battery | Runs (reports included) | Article |
|---|---|---|---|
| `smallcrush/` | SmallCrush (15 statistics) | 10 seeds for a; leaped streams i = 1 and i = P for P = 4, 16, 64, 256; 16,807 and 48,271 (`r_seed_P_i_mult.txt`, summary `SmallCrush_results.tsv`) | Sections 4.2–4.3 |
| `crush/` | Crush (144 statistics) | a, leaped streams i = P for P = 4, 16, 64, 256, 16,807, 48,271 (`c_*.txt`; `parse_crush.py` counts clear and suspicious failures) | Tables 4, 6 |
| `bigcrush/` | BigCrush (160 statistics) | the same seven configurations (`reports/bc_*.txt`, `reports/parse_bc.py`, `reports/bc_summary.json`); `README.txt` gives step-by-step instructions for Windows + WSL | Tables 4, 6, 7 |
| `mrgcrush/` | Crush on MRG32k3a | `mrg_crush.c`, `mrg_crush_report.txt` (all 144 statistics passed) | Section 3.4.3 |

Failure counts follow L'Ecuyer and Simard (2007): a statistic with p < 10^−10 or p > 1 − 10^−10 is a
clear failure; other values outside [0.001, 0.999] are suspicious. TestU01 reports 140 (Crush) and
153–155 (BigCrush) statistics for these generators because some ClosePairs statistics are undefined.

Quick check (seconds): `cd smallcrush && ./run_smallcrush.sh` — the serial generator fails exactly
BirthdaySpacings and Collision.
