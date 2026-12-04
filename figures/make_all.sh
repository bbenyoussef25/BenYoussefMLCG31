#!/bin/bash
# Regenerates the manuscript's schematic, flowchart, lattice and spectral figures into figures/out/.
# Needs Python 3 with numpy and matplotlib, and the TeX Gyre Pagella font (e.g. apt install tex-gyre).
# Figures 13, 14 and A3 come from ../period/make_fig13.py and the analysis scripts in ../stats/.
set -e
cd "$(dirname "$0")"; mkdir -p out; cd out
for s in make_fig01 make_fig02 make_fig03 make_fig04 make_fig05 make_figA1 make_figA2; do python3 ../$s.py; done
python3 ../make_fig06_07.py           # fig06 (Fig. 6), fig07 (Fig. 7)
python3 ../make_lattice.py .          # fig08-fig11 (Figs. 8-11)
python3 ../make_fig12.py              # fig12 (Fig. 12)
ls
