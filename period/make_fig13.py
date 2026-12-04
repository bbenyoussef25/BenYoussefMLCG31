#!/usr/bin/env python3
"""Figure 13 (R versus array size for four seeding densities) and the
data for Table 8 (max R per array size), from runs/N<N>_d<dens>/run_summary.dat."""
import glob, os, re, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in glob.glob(os.path.join(HERE, "runs", "N*_d*", "run_summary.dat")):
    m = re.search(r"N(\d+)_d([\d.]+)", f)
    N, dens = int(m.group(1)), float(m.group(2))
    s = open(f).read().split()
    ncells = int(open(os.path.join(os.path.dirname(f), "cell3d.data")).read().splitlines()[7].split()[0])
    rows.append(dict(N=N, dens=dens, cells=ncells, steps=int(s[6]), days=float(s[7]),
                     conf=float(s[8]), draws=int(s[11]), R=float(s[12])))
rows.sort(key=lambda r: (r["N"], -r["dens"]))
if not rows:                                   # no runs/ folder (as distributed): plot the saved results
    rows = json.load(open(os.path.join(HERE, "rscan.json")))
    print("no runs/ found: plotting the saved rscan.json (rscan.json and rscan_table.txt left unchanged)")
else:                                          # fresh runs: rewrite rscan.json and rscan_table.txt
    json.dump(rows, open(os.path.join(HERE, "rscan.json"), "w"), indent=1)
    with open(os.path.join(HERE, "rscan_table.txt"), "w") as fh:
      fh.write("N      density  cells       steps  days    draws          R\n")
      for r in rows:
          fh.write(f"{r['N']:<6d} {r['dens']:<8g} {r['cells']:<11d} {r['steps']:<6d} {r['days']:<7.3f} "
                   f"{r['draws']:<14d} {r['R']:.3f}\n")
      fh.write("\nmax R per size:\n")
      for N in sorted({r["N"] for r in rows}):
          best = max((r for r in rows if r["N"] == N), key=lambda r: r["R"])
          fh.write(f"{N}^3: R_max = {best['R']:.2f} at {best['dens']:g}% ({best['cells']} cells)\n")
print(open(os.path.join(HERE, "rscan_table.txt")).read())

plt.rcParams.update({"font.family": "TeX Gyre Pagella", "mathtext.fontset": "custom", "mathtext.rm": "TeX Gyre Pagella", "mathtext.it": "TeX Gyre Pagella:italic", "mathtext.bf": "TeX Gyre Pagella:bold", "mathtext.sf": "TeX Gyre Pagella", "font.size": 9, "axes.linewidth": 0.6})
INK, MUTED, GRIDC = "#1f2933", "#5f6b7a", "#e3e7eb"
# ordinal densities: one blue hue, light -> dark, plus distinct markers
STY = {10: ("#9cc3ee", "o", "10%"), 1: ("#5b9be3", "s", "1%"),
       0.1: ("#2a78d6", "^", "0.1%"), 0.01: ("#164a8a", "D", "0.01%")}
fig, ax = plt.subplots(figsize=(5.6, 3.6))
PLOT_EXCLUDE = {400}   # in Table 8 but not plotted (too close to 415)
prow = [r for r in rows if r["N"] not in PLOT_EXCLUDE]
Ns = sorted({r["N"] for r in prow})
for dens in [10, 1, 0.1, 0.01]:
    pts = sorted((r["N"], r["R"]) for r in prow if r["dens"] == dens)
    if not pts:
        continue
    c, mk, lab = STY[dens]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, marker=mk, ms=5.5, lw=1.6,
            mec="white", mew=0.8, label=f"{lab} seeding density")
ax.set_xlabel("One dimension of the 3D cellular array, $N$ (array $N^3$)", color=INK)
ax.set_ylabel("Random draws per site, $R$", color=INK)
ax.set_xticks(Ns); ax.set_xticklabels([str(n) for n in Ns], fontsize=8)
ax.grid(True, color=GRIDC, lw=0.5); ax.set_axisbelow(True)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.tick_params(colors=MUTED, labelcolor=INK)
Rs = [r["R"] for r in rows]
ax.set_ylim(min(Rs) - 1.0, max(Rs) + 1.0)
ax.legend(frameon=False, fontsize=8, loc="best")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "fig13.pdf")); fig.savefig(os.path.join(HERE, "fig13.png"), dpi=300)
