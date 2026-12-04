"""Figure A1: flowchart of the cell-division routine, redrawn to match the code as run (growft3d):
the six face neighbors are scanned; the mother keeps her site, direction index and persistence counter and
receives a new phase counter; the daughter receives a random direction index (stationary or one of six
directions), a persistence (or pause) counter and a new phase counter. Boxes follow the order of the draws."""
import sys
from flowlib import Flow
import matplotlib.pyplot as plt
plt.rcParams["font.size"] = 8.8

f = Flow(5.3, 7.35)
X, XR = 1.85, 4.25
W = 2.65
f.terminal("start", X, 7.02, "START")
f.decision("scan", X, 6.22, "Scan the six face neighbors\nfor free sites", w=3.25)
f.process("sel", X, 5.08, "Randomly select one of the\nfree sites based on the\ngrowth probabilities", w=W, h=0.74)
f.process("mom", X, 3.92, "Mother cell: stays at its site\nand keeps its direction index\nand persistence counter;\nassign it a new phase counter", w=W, h=0.9)
f.process("dau", X, 2.45, "Daughter cell: placed in the\nselected site for the next\niteration, with a random direction\nindex (stationary or one of six\ndirections), a persistence (or\npause) counter, and a new\nphase counter", w=W, h=1.38)
f.terminal("ret", X, 0.45, "RETURN")
f.process("no", XR, 3.92, "Contact inhibition:\n1. Cell will not divide\n2. Assign it a new\n    phase counter\n    (direction index and\n    persistence counter\n    are kept)", w=1.7, h=1.32, ha="left")

f.path([f.bottom("start"), f.top("scan")])
f.path([f.bottom("scan"), f.top("sel")])
f.path([f.bottom("sel"), f.top("mom")])
f.path([f.bottom("mom"), f.top("dau")])
f.path([f.bottom("dau"), f.top("ret")])
f.path([f.right("scan"), (XR, 6.22), f.top("no")])
f.path([f.bottom("no"), (XR, 0.45), f.right("ret")])
f.label(X - 0.1, 5.65, "Free site(s)\navailable", ha="right", fs=8.2)
f.label(f.right("scan")[0] + 0.06, 6.36, "No free sites", fs=8.2)
f.save(sys.argv[1] if len(sys.argv) > 1 else "figA1")
