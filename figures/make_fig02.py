"""Figure 2: persistent random walks of a mother cell and its two daughter
cells inside a cube (oblique projection), with division and collision.
Redrawn as vector art from the authors' original figure."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, Polygon

plt.rcParams.update({"font.family": "TeX Gyre Pagella", "font.size": 11})
INK = "#1f2a36"; GREY = "#9aa3ad"
CELL_L = "#dbe6f5"; CELL = "#3f6fb5"
K = 0.45                      # oblique depth factor (back face offset up-right)
L = 10.0                      # cube side


def proj(p):
    x, y, z = p
    return np.array([x + K * z, y + K * z])


fig, ax = plt.subplots(figsize=(4.6, 4.6))
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-0.3, L + K * L + 0.3); ax.set_ylim(-0.3, L + K * L + 0.3)

# ------------------------------------------------------------------ cube
V = {n: proj(p) for n, p in {
    "000": (0, 0, 0), "100": (L, 0, 0), "010": (0, L, 0), "110": (L, L, 0),
    "001": (0, 0, L), "101": (L, 0, L), "011": (0, L, L), "111": (L, L, L)}.items()}
solid = [("000", "100"), ("100", "110"), ("110", "010"), ("010", "000"),     # front face
         ("010", "011"), ("110", "111"), ("100", "101"),                     # receding edges
         ("011", "111"), ("111", "101")]                                     # back top / right
hidden = [("000", "001"), ("001", "011"), ("001", "101")]
for a, b in solid:
    ax.plot(*zip(V[a], V[b]), color=INK, lw=1.6, solid_capstyle="round", zorder=1)
for a, b in hidden:
    ax.plot(*zip(V[a], V[b]), color=INK, lw=1.2, ls=(0, (5, 3)), zorder=1)


# ------------------------------------------------------------------ walks
def walk(start, moves):
    pts = [np.array(start, float)]
    for axis, d in moves:
        q = pts[-1].copy(); q["xyz".index(axis)] += d; pts.append(q)
    return pts


def head(p0, p1, size=0.30, z=4):
    a, b = proj(p0), proj(p1)
    u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]])
    tip = b; base = b - size * u
    ax.add_patch(Polygon([tip, base + 0.42 * size * n, base - 0.42 * size * n],
                         closed=True, fc=INK, ec=INK, lw=0.5, zorder=z))


def draw(pts, ls, lw=1.25, trim_last=0.0):
    for i, (p0, p1) in enumerate(zip(pts[:-1], pts[1:])):
        a, b = proj(p0), proj(p1)
        if i == len(pts) - 2 and trim_last:
            b = b - trim_last * (b - a) / np.linalg.norm(b - a)
            p1 = p0 + (p1 - p0) * (1 - trim_last / np.linalg.norm(proj(p1) - proj(p0)))
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=lw, ls=ls, zorder=3,
                dash_capstyle="butt", solid_capstyle="round")
        head(p0, p1)


S = (4.0, 9.2, 8.0)            # mother cell
D = (5.8, 2.6, 1.0)            # division site
C = (4.6, 5.8, 4.0)            # collision site
mother = walk(S, [("x", -1.1), ("y", -1.9), ("x", -1.6), ("y", -1.9), ("z", -4.5), ("x", 2.0),
                  ("y", -1.3), ("z", -2.5), ("x", 2.2), ("y", -1.5), ("x", 0.3)])
d1 = walk(D, [("y", -1.6), ("x", -1.4), ("z", 1.6), ("x", -1.6), ("z", -1.1), ("x", -1.8),
              ("y", 2.6), ("z", 2.5), ("y", 2.2), ("x", 3.6)])
d2 = walk(D, [("z", 3.5), ("y", 2.0), ("x", 1.75), ("y", 1.8), ("x", -2.15), ("z", 2.5),
              ("y", 1.6), ("z", -3.0), ("x", -0.8), ("y", -2.2)])
assert np.allclose(mother[-1], D) and np.allclose(d1[-1], C) and np.allclose(d2[-1], C)

mother[0] = mother[0] + np.array([-0.55, 0, 0])            # start at the cell's edge
draw(mother, "-", lw=1.35, trim_last=0.45)
draw(d1, (0, (1.1, 1.6)), lw=1.5, trim_last=0.75)
draw(d2, (0, (4.0, 2.6)), lw=1.25, trim_last=0.95)


# ------------------------------------------------------------------ cells and events
def cellshape(xy, w, h, angle=0, z=6, nuc=0.13):
    ax.add_patch(Ellipse(xy, w, h, angle=angle, fc=CELL_L, ec=INK, lw=1.2, zorder=z))
    ax.add_patch(Circle(xy, nuc, fc=INK, ec="none", zorder=z + 0.1))


s = proj(S); cellshape(s, 1.1, 0.62)
ax.text(s[0], s[1] + 0.55, "Mother Cell", ha="center", va="bottom", color=INK)

d = proj(D)
for off in (-0.26, 0.26):                                    # dividing cell (two lobes)
    ax.add_patch(Circle(d + np.array([off * 0.6, off]), 0.36, fc=CELL_L, ec=INK, lw=1.2, zorder=6))
for off in (-0.26, 0.26):
    ax.add_patch(Circle(d + np.array([off * 0.6, off]), 0.12, fc=INK, ec="none", zorder=6.2))
ax.add_patch(Ellipse(d, 0.32, 0.3, fc=CELL_L, ec="none", zorder=6.1))
ax.text(d[0] + 0.75, d[1] - 0.05, "DIVISION", ha="left", va="center", color=INK, fontsize=11)

c = proj(C)
for ang in np.linspace(0, np.pi, 9)[:-1]:                    # impact burst
    u = np.array([np.cos(ang), np.sin(ang)])
    ax.plot([c[0] - 1.05 * u[0], c[0] + 1.05 * u[0]], [c[1] - 1.05 * u[1], c[1] + 1.05 * u[1]],
            color=GREY, lw=0.7, zorder=5)
cellshape(c + np.array([-0.62, -0.02]), 1.05, 0.58)          # daughter 1 (arrived from the left)
cellshape(c + np.array([0.06, 0.62]), 0.58, 1.05)            # daughter 2 (arrived from above)
ax.text(c[0] + 0.30, c[1] - 1.85, "COLLISION", rotation=45, rotation_mode="anchor", ha="left", va="bottom", color=INK, fontsize=11)

ax.text(4.6, 0.45, "Daughter Cell 1", ha="center", va="center", color=INK)
ax.text(10.15, 6.9, "Daughter\nCell 2", ha="left", va="top", color=INK, linespacing=1.1)

out = sys.argv[1] if len(sys.argv) > 1 else "fig02"
fig.subplots_adjust(0, 0, 1, 1)
fig.savefig(out + ".pdf"); fig.savefig(out + ".png", dpi=300)
print("saved", out)
