"""Figure A2: flowchart of the direction-change routine, redrawn to match the code as run (movdir3d,
moveft3d): a moving cell must leave its current direction; a stationary cell may take any free site; with no
such free site the cell enters the stationary state with the stationary pause."""
import sys
from flowlib import Flow
import matplotlib.pyplot as plt
plt.rcParams["font.size"] = 8.8

f = Flow(5.3, 6.95)
X, XR = 1.85, 4.25
W = 2.65
f.terminal("start", X, 6.62, "START")
f.decision("scan", X, 5.8, "Scan the six face neighbors\nfor free sites", w=3.25)
f.process("sel", X, 4.55, "Randomly select one of the free\nsites, other than the cell’s current\ndirection of motion, based on the\nstate-transition probabilities", w=W, h=0.9)
f.process("mark", X, 3.4, "Mark the selected site to be\nthe cell’s position in the\nnext iteration", w=W, h=0.74)
f.process("set", X, 2.2, "• Set the new direction index\n• Assign a new persistence\n   counter\n• Decrement the phase counter", w=W, h=0.95, ha="left")
f.terminal("ret", X, 0.45, "RETURN")
f.process("no", XR, 3.4, "Enter the stationary\nstate: direction index 0,\nnew stationary pause\ncounter; decrement the\nphase counter", w=1.7, h=1.1, ha="left")

f.path([f.bottom("start"), f.top("scan")])
f.path([f.bottom("scan"), f.top("sel")])
f.path([f.bottom("sel"), f.top("mark")])
f.path([f.bottom("mark"), f.top("set")])
f.path([f.bottom("set"), f.top("ret")])
f.path([f.right("scan"), (XR, 5.8), f.top("no")])
f.path([f.bottom("no"), (XR, 0.45), f.right("ret")])
f.label(X - 0.1, 5.17, "Free site(s) other than\nthe current direction", ha="right", fs=8.2)
f.label(f.right("scan")[0] + 0.06, 6.02, "None", fs=8.2)
f.save(sys.argv[1] if len(sys.argv) > 1 else "figA2")
