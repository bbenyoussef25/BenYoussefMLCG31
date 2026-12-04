"""Figure 3: 64 cells seeded uniformly at random in a 40 x 40 x 40 cellular space (0.1% seeding
density), with sites drawn from the paper's MLCG (m = 2^31 - 1, a = 62089911, seed 123) without
repetition; reference planes at Nz = 10, 20, 30. Vector output (fig03.pdf) and a 300-dpi PNG.
Usage: python3 make_fig03.py [output_basename]   (default: fig03)
Replaces the earlier 20 x 20 x 20, 1% version (80 cells) on 23 Nov 2026."""
import sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
N, RHO = 40, 0.001; NC = round(RHO * N**3)                     # 64 cells
M, A = 2**31 - 1, 62089911; x = 123
def u():
    global x; x = (A * x) % M; return x / M
sites = set()
while len(sites) < NC:
    sites.add(int(u() * N**3))
occ = np.zeros((N, N, N), bool)
for s in sites: occ[s % N, (s // N) % N, s // N**2] = True       # (x, y, z)
plt.rcParams.update({'font.family': 'serif', 'font.size': 9})
fig = plt.figure(figsize=(4.6, 4.2)); ax = fig.add_subplot(projection='3d')
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
SIZE = 1.6                                                        # drawn edge of a cell, in sites (one site = 1)
def cube(c, h):
    x0, y0, z0 = c - h; x1, y1, z1 = c + h
    v = np.array([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]])
    return [v[[0,1,2,3]], v[[4,5,6,7]], v[[0,1,5,4]], v[[2,3,7,6]], v[[1,2,6,5]], v[[0,3,7,4]]]
for c in np.argwhere(occ) + 0.5:
    ax.add_collection3d(Poly3DCollection(cube(c, SIZE / 2), facecolor='#3A5FCD', edgecolor='#1B2A5A', linewidth=0.35))
for z in (10, 20, 30):                                            # reference planes
    ax.plot([0, N, N, 0, 0], [0, 0, N, N, 0], [z] * 5, color='0.25', lw=0.6)
ax.plot([0, N, N, 0, 0], [0, 0, N, N, 0], [N] * 5, color='k', lw=plt.rcParams['axes.linewidth'])   # top surface, drawn like the two front axis edges at the bottom
ax.set_xlim(0, N); ax.set_ylim(0, N); ax.set_zlim(0, N); ax.set_box_aspect((1, 1, 1))
ticks = [0, 10, 20, 30, 40]; ax.set_xticks(ticks); ax.set_yticks(ticks); ax.set_zticks(ticks)
ax.set_xlabel('$N_x$'); ax.set_ylabel('$N_y$'); ax.set_zlabel('$N_z$')
for a in (ax.xaxis, ax.yaxis, ax.zaxis): a.pane.fill = False; a.pane.set_edgecolor('0.3')
ax.view_init(elev=22, azim=-60)
fig.subplots_adjust(left=0, right=0.95, bottom=0.02, top=1)
out = sys.argv[1] if len(sys.argv) > 1 else 'fig03'
fig.savefig(out + '.pdf'); fig.savefig(out + '.png', dpi=300)
print('saved', out, 'cells:', occ.sum())
