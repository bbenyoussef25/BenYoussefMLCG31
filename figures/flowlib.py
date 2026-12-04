"""Small helper for drawing the paper's flowcharts as vector figures
(terminals, process boxes, decision hexagons, orthogonal connectors),
in the Pagella font used by the other figures. Units are inches."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch

plt.rcParams.update({"font.family": "TeX Gyre Pagella", "font.size": 10})
INK = "#1f2a36"
FILL = "#e6edf7"        # light blue, as in the original flowcharts
LW = 1.0


class Flow:
    def __init__(self, width, height):
        self.fig = plt.figure(figsize=(width, height))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, width); self.ax.set_ylim(0, height)
        self.ax.set_aspect("equal"); self.ax.axis("off")
        self.nodes = {}

    # ---- shapes -------------------------------------------------------
    def _text(self, x, y, s, ha="center", fs=None):
        self.ax.text(x, y, s, ha=ha, va="center", color=INK, linespacing=1.18,
                     fontsize=fs, zorder=5)

    def terminal(self, key, x, y, s, w=1.9, h=0.42):
        self.ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                         boxstyle=f"round,pad=0,rounding_size={h / 2}",
                                         fc=FILL, ec=INK, lw=LW + 0.3, zorder=3))
        self._text(x, y, s)
        self.nodes[key] = (x, y, w, h)

    def process(self, key, x, y, s, w=2.3, h=0.62, ha="center"):
        self.ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                         boxstyle="square,pad=0", fc=FILL, ec=INK, lw=LW, zorder=3))
        tx = x if ha == "center" else x - w / 2 + 0.1
        self._text(tx, y, s, ha=ha)
        self.nodes[key] = (x, y, w, h)

    def decision(self, key, x, y, s, w=3.0, h=0.62, tip=0.32):
        pts = [(x - w / 2, y), (x - w / 2 + tip, y + h / 2), (x + w / 2 - tip, y + h / 2),
               (x + w / 2, y), (x + w / 2 - tip, y - h / 2), (x - w / 2 + tip, y - h / 2)]
        self.ax.add_patch(Polygon(pts, closed=True, fc=FILL, ec=INK, lw=LW, zorder=3,
                                  joinstyle="miter"))
        self._text(x, y, s)
        self.nodes[key] = (x, y, w, h)

    # ---- anchors ------------------------------------------------------
    def top(self, k):
        x, y, w, h = self.nodes[k]; return (x, y + h / 2)

    def bottom(self, k):
        x, y, w, h = self.nodes[k]; return (x, y - h / 2)

    def left(self, k):
        x, y, w, h = self.nodes[k]; return (x - w / 2, y)

    def right(self, k):
        x, y, w, h = self.nodes[k]; return (x + w / 2, y)

    # ---- connectors ---------------------------------------------------
    def path(self, pts, arrow=True):
        """Orthogonal connector through the given points; arrowhead at the end."""
        xs, ys = zip(*pts)
        self.ax.plot(xs[:-1] + (xs[-1],), ys, color=INK, lw=LW, zorder=2,
                     solid_joinstyle="miter")
        if arrow:
            self.ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>",
                                              mutation_scale=11, lw=0, color=INK,
                                              shrinkA=0, shrinkB=0, zorder=4))

    def label(self, x, y, s, ha="left", fs=9):
        self._text(x, y, s, ha=ha, fs=fs)

    def save(self, out):
        self.fig.savefig(out + ".pdf"); self.fig.savefig(out + ".png", dpi=300)
        print("saved", out)


class PxFlow(Flow):
    """Flow laid out in the pixel coordinates of the original drawing
    (origin top-left, y down); S inches per pixel."""
    def __init__(self, wpx, hpx, S=0.0105):
        self.S, self.H = S, hpx
        super().__init__(wpx * S, hpx * S)

    def p(self, x, y):
        return (x * self.S, (self.H - y) * self.S)

    def T(self, key, x, y, s, w, h):
        X, Y = self.p(x, y); self.terminal(key, X, Y, s, w * self.S, h * self.S)

    def B(self, key, x, y, s, w, h, ha="center"):
        X, Y = self.p(x, y); self.process(key, X, Y, s, w * self.S, h * self.S, ha=ha)

    def O(self, key, x, y, s, w, h, c=12):
        """Octagonal decision box (chamfered rectangle), as in the original."""
        X, Y = self.p(x, y); W, Hh, Cc = w * self.S, h * self.S, c * self.S
        pts = [(X - W / 2 + Cc, Y + Hh / 2), (X + W / 2 - Cc, Y + Hh / 2), (X + W / 2, Y + Hh / 2 - Cc),
               (X + W / 2, Y - Hh / 2 + Cc), (X + W / 2 - Cc, Y - Hh / 2), (X - W / 2 + Cc, Y - Hh / 2),
               (X - W / 2, Y - Hh / 2 + Cc), (X - W / 2, Y + Hh / 2 - Cc)]
        self.ax.add_patch(Polygon(pts, closed=True, fc=FILL, ec=INK, lw=LW, zorder=3))
        self._text(X, Y, s)
        self.nodes[key] = (X, Y, W, Hh)

    def C(self, key, x, y, s, r=15):
        from matplotlib.patches import Circle
        X, Y = self.p(x, y)
        self.ax.add_patch(Circle((X, Y), r * self.S, fc=FILL, ec=INK, lw=LW, zorder=3))
        self._text(X, Y, s)
        self.nodes[key] = (X, Y, 2 * r * self.S, 2 * r * self.S)

    def P(self, *pts, arrow=True):
        """Connector through points; each point is a (x, y) pixel pair or an anchor tuple
        already in inches (marked with a leading 'in')."""
        out = []
        for q in pts:
            out.append(q[1] if q[0] == "in" else self.p(*q))
        self.path(out, arrow=arrow)

    def L(self, x, y, s, ha="left", fs=9):
        X, Y = self.p(x, y); self.label(X, Y, s, ha=ha, fs=fs)
