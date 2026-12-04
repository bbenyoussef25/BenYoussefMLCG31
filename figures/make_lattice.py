"""Figures 10-13: lattice structure of linear congruential generators.
fig08: first 1400 pairs (u_n, u_n+1) of the MLCG m = 2^31 - 1, a = 62089911
fig09: first 1400 triples of the same generator
fig10: first 1400 triples for m = 61, a = 31
fig11: first 1400 triples for m = 61, a = 7
All with seed x_1 = 123; u_n = x_n / m. Points are small open diamonds, as in
the original gnuplot figures. Vector output, Pagella font."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "TeX Gyre Pagella", "mathtext.fontset": "custom",
                     "mathtext.rm": "TeX Gyre Pagella", "mathtext.it": "TeX Gyre Pagella:italic",
                     "font.size": 11})
INK = "#1f2a36"; GRID = "#c9ced4"


def seq(m, a, x1, n):
    out, x = [], x1
    for _ in range(n):
        x = (a * x) % m
        out.append(x / m)
    return np.array(out)


def pairs(m, a, out, n=1400, s=3.5):
    u = seq(m, a, 123, n + 1)
    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    ax.scatter(u[:-1], u[1:], s=s, marker="D", facecolors="none", edgecolors=INK, linewidths=0.45)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.set_xlabel("$u_n$"); ax.set_ylabel("$u_{n+1}$")
    ax.tick_params(labelsize=9.5)
    fig.tight_layout(); save(fig, out)


def triples(m, a, out, n=1400, s=3.0, elev=22, azim=-58, zoff=0.0):
    u = seq(m, a, 123, n + 2)
    fig = plt.figure(figsize=(4.8, 4.4))
    ax = fig.add_subplot(projection="3d")
    ax.scatter(u[:-2], u[1:-1], u[2:], s=s, marker="D", facecolors="none", edgecolors=INK,
               linewidths=0.45, depthshade=False)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    # zoff > 0 lowers the floor of the box below u_{n+2} = 0 (as gnuplot's
    # ticslevel), so the points appear lifted above the (u_n, u_{n+1}) plane
    ax.set_zlim(-zoff, 1)
    ax.set_xlabel("$u_n$", labelpad=3); ax.set_ylabel("$u_{n+1}$", labelpad=3)
    ax.set_zlabel("$u_{n+2}$", labelpad=1)
    ax.view_init(elev=elev, azim=azim)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((1, 1, 1, 0)); axis.pane.set_edgecolor("#9aa3ad")
        axis._axinfo["grid"].update(color=GRID, linestyle=":", linewidth=0.6)
        axis.set_ticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.tick_params(labelsize=8.5, pad=0)
    save(fig, out, tight=True)


def save(fig, out, tight=False):
    kw = dict(bbox_inches="tight", pad_inches=0.06) if tight else {}
    fig.savefig(out + ".pdf", **kw); fig.savefig(out + ".png", dpi=300, **kw)
    plt.close(fig); print("saved", out)


d = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "."
pairs(2**31 - 1, 62089911, f"{d}/fig08")
triples(2**31 - 1, 62089911, f"{d}/fig09", s=3.0, zoff=0.3)
triples(61, 31, f"{d}/fig10", s=8.0)
triples(61, 7, f"{d}/fig11", s=8.0)
if "--2100" in sys.argv:
    triples(2**31 - 1, 62089911, f"{d}/fig09_2100", n=2100, s=3.0, zoff=0.3)
