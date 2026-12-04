# figures — scripts for the article's figures

`./make_all.sh` regenerates the vector figures into `out/` (needs numpy, matplotlib and the
TeX Gyre Pagella font). `flowlib.py` is a small helper for the flowcharts.

| Script | Output | Article |
|---|---|---|
| `make_fig01.py` | fig01 | Figure 1 (tissue-engineering strategy) |
| `make_fig02.py` | fig02 | Figure 2 (persistent random walks, division, collision) |
| `make_fig03.py` | fig03 | Figure 3 (uniform seeding, 64 cells in 40^3 = 0.1%, drawn with the MLCG) |
| `make_fig04.py`, `make_fig05.py` | fig04, fig05 | Figures 4–5 (main module flowchart) |
| `make_fig06_07.py` | fig06, fig07 (PDF, SVG, PNG 600 dpi) | Figures 6–7 (leaping and block splitting, P = 4); **revised 3 Dec 2026** |
| `make_lattice.py` | fig08–fig11 | Figures 8–11 (lattice structure) |
| `make_fig12.py` | fig12 | Figure 12 (lattice quality of the leap multipliers; reads `../spectral/scan.json`) |
| `make_figA1.py`, `make_figA2.py` | figA1, figA2 | Figures A1–A2 (division and direction-change routines) |

Every output is named after its figure in the article. Figure 13 (`fig13`) is drawn by
`../period/make_fig13.py` (`cd ../period && python3 make_fig13.py`); Figures 14 (`fig14_growth`) and A3
(`figA3_growth_mpi`) by `../stats/analyze_growth.py` and `../stats/analyze_growth_mpi.py`, whose outputs are in
`../stats/results/`. `out/` holds the outputs of `make_all.sh` and a copy of Figure 13.
The flowcharts (Figures 4, 5, A1, A2) follow the code as run (`moveft3d.f`, `stay3d.f`, `growft3d.f`,
`movdir3d.f`).

## Revision of 3 December 2026: Figures 6 and 7

`make_fig06_07.py` was rewritten so that the figures show exactly what the code does (rng_arms.f90: a
processor's seed is an initialized state and is not returned; each draw first multiplies the state, then
returns state/m). Dashed boxes are initialized states, solid boxes returned states.

* Figure 6 (leaping): top row y1-y16, y1-y4 dashed (processor initialization states, y1 the serial seed);
  processor i is initialized with y_i and returns y_(jP+i) = y5, y9, ... (multiplier A = a^P mod m on every
  arrow); headings "Initialized state (not returned)" and "Returned states".
* Figure 7 (block splitting, L = 4): top row y1-y17, y1 a neutral seed outside the blocks, blocks y2-y5,
  y6-y9, y10-y13, y14-y17; processor i is initialized with y_((i-1)L+1) and returns exactly the four states
  y_((i-1)L+2) ... y_((i-1)L+L+1) (multiplier a on every arrow; no ellipses); a note explains that y5, y9,
  y13 are the last returned state of one block and the (not returned) seed of the next.
The script asserts these index tables; the indices were also checked by running rng_arms.f90 (P = 4).
Replacement captions are in `captions_fig6_7.md`.
