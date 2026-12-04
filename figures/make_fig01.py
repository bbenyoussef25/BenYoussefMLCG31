"""Figure 1 (version 2): original vector schematic of the tissue-engineering
strategy, laid out like the classic workflow: organ -> cell harvest, polymer
scaffold -> in vitro tissue culture -> implantation (line-art upper body)."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle, Ellipse, Polygon, Rectangle, PathPatch
from matplotlib.path import Path
from scipy.interpolate import splprep, splev

plt.rcParams.update({"font.family": "TeX Gyre Pagella", "mathtext.fontset": "custom",
                     "mathtext.rm": "TeX Gyre Pagella", "mathtext.it": "TeX Gyre Pagella:italic",
                     "font.size": 12.5})
INK = "#1f2a36"; MUTED = "#6b7480"
TISSUE = "#ecc2b2"; TISSUE_D = "#b9735c"
MEDIUM = "#f6e7c8"; MEDIUM_D = "#cdb27a"
CELL = "#3f6fb5"; CELL_L = "#dbe6f5"
FIBER = "#7d8794"; ACC = "#c0573a"
rng = np.random.default_rng(11)

fig, ax = plt.subplots(figsize=(7.2, 4.35))
ax.set_xlim(0, 14.4); ax.set_ylim(0, 8.7); ax.set_aspect("equal"); ax.axis("off")


def smooth(pts, closed=False, n=300):
    pts = np.asarray(pts, float)
    if closed:
        pts = np.vstack([pts, pts[:1]])
    tck, _ = splprep([pts[:, 0], pts[:, 1]], s=0, per=closed, k=min(3, len(pts) - 1))
    x, y = splev(np.linspace(0, 1, n), tck)
    return np.c_[x, y]


def line(pts, closed=False, lw=1.2, color=INK, z=3, fill=None):
    xy = smooth(pts, closed)
    if fill is not None and closed:
        ax.add_patch(Polygon(xy, closed=True, fc=fill, ec=color, lw=lw, zorder=z, joinstyle="round"))
    else:
        ax.plot(xy[:, 0], xy[:, 1], color=color, lw=lw, zorder=z, solid_capstyle="round",
                solid_joinstyle="round")


def cell(x, y, r=0.12, z=5):
    ax.add_patch(Ellipse((x, y), 2.3 * r, 1.6 * r, fc=CELL_L, ec=CELL, lw=0.8, zorder=z))
    ax.add_patch(Circle((x, y), r * 0.38, fc=CELL, ec="none", zorder=z + 0.1))


def arrow(p0, p1, rad=0.0, lw=1.5):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=14, lw=lw, color=INK,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0, zorder=2))


def label(x, y, s, ha="center", va="bottom", **kw):
    ax.text(x, y, s, ha=ha, va=va, color=INK, linespacing=1.12, fontweight="bold", **kw)


# ------------------------------------------------------------------ organ (top left)
ox, oy = 2.0, 6.55
organ = [(-1.55, 0.35), (-1.2, 1.0), (-0.3, 1.15), (0.6, 0.95), (1.35, 0.65), (1.55, 0.05),
         (1.1, -0.55), (0.2, -0.95), (-0.65, -0.95), (-1.35, -0.45)]
line([(ox + x, oy + y) for x, y in organ], closed=True, fill=TISSUE, color=TISSUE_D, lw=1.2)
line([(ox - 0.9, oy - 0.55), (ox - 0.35, oy - 0.1), (ox + 0.2, oy + 0.15), (ox + 0.75, oy + 0.55)],
     color=TISSUE_D, lw=1.0, z=3.5)
line([(ox - 0.35, oy - 0.1), (ox - 0.45, oy - 0.5), (ox - 0.4, oy - 0.85)], color=TISSUE_D, lw=0.9, z=3.5)
line([(ox + 0.2, oy + 0.15), (ox + 0.25, oy + 0.6), (ox + 0.1, oy + 0.95)], color=TISSUE_D, lw=0.9, z=3.5)
# region from which cells are taken
rx, ry = ox + 0.85, oy - 0.2
ax.add_patch(Ellipse((rx, ry), 0.95, 0.75, fc="#f7dfd5", ec=TISSUE_D, lw=0.8, ls=(0, (2, 1.4)), zorder=3.6))
for dx, dy in [(-0.22, -0.12), (0.12, -0.18), (-0.1, 0.16), (0.24, 0.1), (0.0, -0.01)]:
    cell(rx + dx, ry + dy, r=0.085)
label(ox - 0.3, oy + 1.35, "Organ")

# ------------------------------------------------------------------ test tube: cell harvest
tx, ty = 6.35, 5.2
tw, th = 0.62, 2.45
ax.add_patch(Rectangle((tx - tw / 2, ty), tw, th, fc="white", ec="none", zorder=2.9))
bottom = Path.arc(180, 360)
theta = np.linspace(np.pi, 2 * np.pi, 60)
tube = np.r_[[(tx - tw / 2, ty + th)],
             np.c_[tx + tw / 2 * np.cos(theta), ty + tw / 2 * np.sin(theta)],
             [(tx + tw / 2, ty + th)]]
ax.add_patch(Polygon(np.r_[np.c_[tx + tw / 2 * np.cos(theta), ty + tw / 2 * np.sin(theta)],
                           [(tx + tw / 2, ty + 1.35), (tx - tw / 2, ty + 1.35)]],
                     closed=True, fc=MEDIUM, ec="none", zorder=3))
ax.plot(tube[:, 0], tube[:, 1], color=INK, lw=1.2, zorder=3.2)
ax.plot([tx - tw / 2, tx + tw / 2], [ty + 1.35, ty + 1.35], color=MEDIUM_D, lw=0.8, zorder=3.1)
ax.add_patch(Ellipse((tx, ty + th), tw, 0.16, fc="white", ec=INK, lw=1.1, zorder=3.3))
for (dx, dy) in [(-0.12, -0.05), (0.1, 0.2), (-0.08, 0.5), (0.12, 0.78), (-0.1, 1.05), (0.06, -0.25)]:
    cell(tx + dx, ty + dy, r=0.09)
label(tx, ty + th + 0.3, "Cell harvest")
arrow((3.85, 6.55), (5.75, 6.55))

# ------------------------------------------------------------------ polymer scaffold (bottom left)
sx, sy = 2.6, 2.0
quad = np.array([(-1.6, -0.55), (0.9, -0.85), (1.75, 0.35), (-0.75, 0.65)])  # perspective sheet
def qpt(u, v):
    a, b, c, d = quad
    return (1 - u) * (1 - v) * a + u * (1 - v) * b + u * v * c + (1 - u) * v * d
for k in range(9):                      # fibres along u, gently curved
    v = (k + 0.5) / 9 + rng.uniform(-0.03, 0.03)
    pts = [qpt(u, v + 0.05 * np.sin(5 * u + k)) for u in np.linspace(-0.04, 1.04, 6)]
    line([(sx + x, sy + y) for x, y in pts], color=FIBER, lw=1.25, z=3)
for k in range(10):                     # fibres along v
    u = (k + 0.5) / 10 + rng.uniform(-0.03, 0.03)
    pts = [qpt(u + 0.04 * np.sin(4 * v + 2 * k), v) for v in np.linspace(-0.06, 1.06, 5)]
    line([(sx + x, sy + y) for x, y in pts], color=FIBER, lw=1.25, z=3)
label(sx - 1.55, sy + 0.95, "Polymer\nscaffold", ha="center")

# ------------------------------------------------------------------ dish: in vitro tissue culture
dx_, dy_ = 10.6, 4.35
dw, dh = 3.3, 0.62
ax.add_patch(Rectangle((dx_ - dw / 2, dy_), dw, dh, fc=MEDIUM, ec="none", zorder=3))
ax.add_patch(Ellipse((dx_, dy_), dw, 0.95, fc=MEDIUM, ec=INK, lw=1.2, zorder=2.9))
ax.plot([dx_ - dw / 2] * 2, [dy_, dy_ + dh], color=INK, lw=1.2, zorder=3.1)
ax.plot([dx_ + dw / 2] * 2, [dy_, dy_ + dh], color=INK, lw=1.2, zorder=3.1)
ax.add_patch(Ellipse((dx_, dy_ + dh), dw, 0.95, fc="#fbf3e1", ec=INK, lw=1.2, zorder=3.2))
ax.add_patch(Ellipse((dx_, dy_ + dh), dw - 0.22, 0.80, fc="none", ec=MEDIUM_D, lw=0.7, zorder=3.25))
# scaffold fibres with cells inside the dish (clipped to the inner ellipse)
clip = Ellipse((dx_, dy_ + dh), dw - 0.3, 0.74, transform=ax.transData)
for k in range(6):
    yy = dy_ + dh - 0.28 + k * 0.11
    xs = np.linspace(dx_ - 1.6, dx_ + 1.6, 7)
    pts = [(x, yy + 0.05 * np.sin(2.2 * x + k)) for x in xs]
    xy = smooth(pts)
    l, = ax.plot(xy[:, 0], xy[:, 1], color=FIBER, lw=0.9, zorder=3.3); l.set_clip_path(clip)
for k in range(9):
    xx = dx_ - 1.35 + k * 0.34
    pts = [(xx + 0.18 * t + 0.04 * np.sin(3 * t + k), dy_ + dh - 0.36 + 0.72 * t) for t in np.linspace(0, 1, 4)]
    xy = smooth(pts)
    l, = ax.plot(xy[:, 0], xy[:, 1], color=FIBER, lw=0.9, zorder=3.3); l.set_clip_path(clip)
for _ in range(14):
    t = rng.uniform(0, 2 * np.pi); rr = np.sqrt(rng.uniform(0.05, 0.85))
    cell(dx_ + rr * 1.35 * np.cos(t), dy_ + dh + rr * 0.27 * np.sin(t), r=0.085, z=3.6)
ax.text(dx_, dy_ + dh + 1.12, "In vitro", ha="center", va="bottom", color=INK,
        fontweight="bold", fontstyle="italic")
ax.text(dx_, dy_ + dh + 0.72, "tissue culture", ha="center", va="bottom", color=INK, fontweight="bold")
arrow((6.95, 5.6), (8.85, 5.05))
arrow((4.55, 2.45), (8.9, 4.2))

# ------------------------------------------------------------------ person (line art, 3/4 back view)
px, py = 10.35, 0.0
S = 1.0
def P(pts):
    return [(px + S * x, py + S * y) for x, y in pts]
head = [(0.18, 2.40), (0.40, 2.62), (0.46, 3.0), (0.32, 3.38), (0.0, 3.55), (-0.36, 3.45),
        (-0.55, 3.2), (-0.62, 2.98), (-0.74, 2.84), (-0.62, 2.76), (-0.66, 2.62),
        (-0.56, 2.48), (-0.44, 2.36)]
line(P(head), lw=1.3)
line(P([(-0.44, 2.36), (-0.36, 2.22), (-0.34, 2.05)]), lw=1.3)                 # throat
line(P([(0.18, 2.40), (0.26, 2.2), (0.30, 2.05)]), lw=1.3)                     # nape
# slimmer, athletic build: sloping trapezius, rounded deltoids, torso tapering to the waist
line(P([(0.30, 2.05), (0.62, 1.95), (0.98, 1.80), (1.30, 1.62), (1.44, 1.32), (1.46, 0.85), (1.40, 0.0)]), lw=1.3)
line(P([(-0.34, 2.05), (-0.62, 1.95), (-0.96, 1.80), (-1.26, 1.60), (-1.38, 1.30), (-1.40, 0.85), (-1.34, 0.0)]), lw=1.3)
line(P([(1.10, 1.12), (1.08, 0.55), (1.04, 0.0)]), lw=1.0)                      # inner arm, right
line(P([(-1.04, 1.12), (-1.02, 0.55), (-0.98, 0.0)]), lw=1.0)                   # inner arm, left
line(P([(1.10, 1.12), (0.98, 0.55), (0.86, 0.0)]), lw=1.0)                      # torso side, right
line(P([(-1.04, 1.12), (-0.92, 0.55), (-0.80, 0.0)]), lw=1.0)                   # torso side, left
line(P([(0.30, 1.38), (0.52, 1.18), (0.62, 0.92)]), lw=0.7, color=MUTED)       # shoulder blade, right
line(P([(-0.26, 1.38), (-0.48, 1.18), (-0.58, 0.92)]), lw=0.7, color=MUTED)    # shoulder blade, left
line(P([(0.02, 0.0), (0.06, 0.8), (0.10, 1.6)]), lw=0.7, color=MUTED)          # spine
line(P([(-0.08, 2.92), (0.02, 3.02), (0.06, 2.88), (-0.02, 2.76)]), lw=1.0)    # ear
line(P([(-0.38, 3.45), (0.05, 3.42), (0.36, 3.2)]), lw=0.8, color=MUTED)       # hairline
# implant on the shoulder blade
ix, iy = px + 0.78, py + 1.42
ax.add_patch(Ellipse((ix, iy), 0.52, 0.36, angle=12, fc=ACC, ec="#8f3b25", lw=1.0, alpha=0.85, zorder=3.6))
for ddx, ddy in [(-0.12, 0.02), (0.08, 0.08), (0.12, -0.08), (-0.02, -0.1)]:
    ax.add_patch(Circle((ix + ddx, iy + ddy), 0.04, fc="white", ec="none", zorder=3.7))
arrow((ix + 0.75, 3.72), (ix + 0.12, iy + 0.26), rad=0.15)
label(ix + 0.95, 2.75, "Implantation", ha="left", va="center")

out = sys.argv[1] if len(sys.argv) > 1 else "fig01"
fig.subplots_adjust(0.005, 0.005, 0.995, 0.995)
fig.savefig(out + ".pdf"); fig.savefig(out + ".png", dpi=300)
print("saved", out)
