"""Figure 5: flowchart of the main module, part 2 of 2 (connector A): a cell whose persistence (or pause)
counter has not run out. Redrawn to match the code as run: a stationary cell stays; a moving cell moves
if the next site in its direction is free; an occupied site or the boundary blocks it (it stays, keeps its
direction, and the other cell is not affected). Both counters are decremented in every case."""
import sys
import matplotlib.pyplot as plt
from flowlib import Flow
from matplotlib.patches import Circle
plt.rcParams["font.size"] = 9.4

f = Flow(7.55, 5.6)
X, XL, XR = 3.65, 1.15, 6.25
def circ(key, x, y, s, r=0.17):
    f.ax.add_patch(Circle((x, y), r, fc="#e6edf7", ec="#1f2a36", lw=1.0, zorder=3))
    f._text(x, y, s); f.nodes[key] = (x, y, 2 * r, 2 * r)
circ("A", X, 5.35, "A")
f.decision("stat", X, 4.6, "Is the cell stationary\n(direction index 0)?", w=3.0, h=0.66)
f.process("stay", XL, 3.0, "Stay at the present\nsite; decrement the\npause and phase\ncounters", w=1.9, h=0.95)
f.decision("free", X, 3.55, "Is the next site in its\ndirection of motion free?", w=3.0, h=0.66)
f.process("move", X, 2.05, "Mark that site as the cell’s\nposition in the next iteration;\ndecrement the persistence\nand phase counters", w=2.45, h=0.95)
f.process("block", XR, 2.05, "Occupied site or boundary:\nthe cell stays at its site and\nkeeps its direction (the\nother cell is not affected);\ndecrement the persistence\nand phase counters", w=2.35, h=1.25)
circ("B", X, 0.45, "B")

f.path([f.bottom("A"), f.top("stat")])
f.path([f.bottom("stat"), f.top("free")])
f.path([f.left("stat"), (XL, 4.6), f.top("stay")])
f.path([f.bottom("free"), f.top("move")])
f.path([f.right("free"), (XR, 3.55), f.top("block")])
f.path([f.bottom("move"), f.top("B")])
f.path([f.bottom("stay"), (XL, 0.45), f.left("B")])
f.path([f.bottom("block"), (XR, 0.45), f.right("B")])
for x, y, s, ha in [(XL + 0.1, 4.73, "YES", "left"), (X + 0.08, 4.1, "NO", "left"), (X + 0.08, 3.05, "YES", "left"),
                    (X + 1.58, 3.68, "NO", "left")]:
    f.label(x, y, s, ha=ha, fs=8.6)
f.save(sys.argv[1] if len(sys.argv) > 1 else "fig05")
