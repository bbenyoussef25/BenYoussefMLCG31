"""Figure 4: flowchart of the main module, part 1 of 2 (redrawn to match the code as run:
divisions are marked during the sweep and executed after it; the motion-step test precedes the
persistence test; the phase counter is tested first)."""
import sys
import matplotlib.pyplot as plt
from flowlib import Flow
from matplotlib.patches import Circle
plt.rcParams["font.size"] = 9.6

f = Flow(6.5, 10.85)
X, XA, XR2, XRL = 2.05, 3.95, 5.25, 6.3      # main column, connector A/B, right branches
W = 2.6
ys = dict(start=10.5, init=9.85, pop=9.1, order=8.3, select=7.6, phase=6.85, mstep=6.0, persist=5.1,
          dirch=4.25, all=3.4, div=2.55, update=1.75, conf=1.05, end=0.27)
f.terminal("start", X, ys["start"], "START")
f.process("init", X, ys["init"], "Initialize simulation\nusing input parameters", w=W, h=0.52)
f.process("pop", X, ys["pop"], "Populate the cellular space\naccording to a cell-seeding\ndistribution", w=W, h=0.66)
f.process("order", X, ys["order"], "Randomly order the rows,\ncolumns, and planes", w=W, h=0.52)
f.process("select", X, ys["select"], "Select the next cell\n(in this order)", w=W, h=0.5)
f.decision("phase", X, ys["phase"], "Is phase counter = 0?", w=W + 0.3, h=0.56)
f.decision("mstep", X, ys["mstep"], "Is cell motion simulated\nand is this a motion step?", w=W + 0.3, h=0.66)
f.decision("persist", X, ys["persist"], "Is persistence (or pause)\ncounter = 0?", w=W + 0.3, h=0.66)
f.process("dirch", X, ys["dirch"], "Execute direction-change\nroutine (Figure A2)", w=W, h=0.52)
f.decision("all", X, ys["all"], "Are all cells examined?", w=W + 0.3, h=0.56)
f.process("div", X, ys["div"], "Execute the division routine\n(Figure A1) for every\nmarked cell", w=W, h=0.66)
f.process("update", X, ys["update"], "Update the status of\nall automata", w=W, h=0.52)
f.decision("conf", X, ys["conf"], "Is confluence reached?", w=W + 0.3, h=0.56)
f.terminal("end", X, ys["end"], "END")
f.process("mark", XR2, ys["phase"], "Mark the cell\nfor division", w=1.45, h=0.52)
f.process("dec", XR2, ys["mstep"], "Decrement the\nphase counter", w=1.45, h=0.52)

def circ(key, x, y, s, r=0.17):
    f.ax.add_patch(Circle((x, y), r, fc="#e6edf7", ec="#1f2a36", lw=1.0, zorder=3))
    f._text(x, y, s); f.nodes[key] = (x, y, 2 * r, 2 * r)
circ("A", XA, ys["persist"], "A")
circ("B", XA, ys["all"] - 0.55, "B")

for u, v in [("start", "init"), ("init", "pop"), ("pop", "order"), ("order", "select"), ("select", "phase"),
             ("phase", "mstep"), ("mstep", "persist"), ("persist", "dirch"), ("dirch", "all"), ("all", "div"),
             ("div", "update"), ("update", "conf"), ("conf", "end")]:
    f.path([f.bottom(u), f.top(v)])
f.path([f.right("phase"), f.left("mark")])
f.path([f.right("mstep"), f.left("dec")])
f.path([f.right("persist"), f.left("A")])
# marked / decremented cells -> "Are all cells examined?"
yj = ys["all"]
f.path([f.right("mark"), (XRL, ys["phase"]), (XRL, yj), (XR2, yj)], arrow=False)
f.path([f.bottom("dec"), (XR2, yj), f.right("all")])
f.path([f.top("B"), (XA, yj)])
# loops
f.path([f.left("all"), (0.25, yj), (0.25, ys["select"]), f.left("select")])
f.path([f.left("conf"), (0.1, ys["conf"]), (0.1, ys["order"]), f.left("order")])

for x, y, s in [(X + 0.08, ys["phase"] - 0.45, "NO"), (X + 0.08, ys["mstep"] - 0.5, "YES"),
                (X + 0.08, ys["persist"] - 0.5, "YES"), (X + 0.08, ys["all"] - 0.45, "YES"),
                (X + 0.08, ys["conf"] - 0.42, "YES"), (X + 1.53, ys["phase"] + 0.13, "YES"),
                (X + 1.53, ys["mstep"] + 0.13, "NO"), (X + 1.53, ys["persist"] + 0.13, "NO"),
                (0.32, yj + 0.13, "NO"), (0.17, ys["conf"] + 0.13, "NO")]:
    f.label(x, y, s, fs=8.6)
f.save(sys.argv[1] if len(sys.argv) > 1 else "fig04")
