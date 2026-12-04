"""Figure 12: lattice quality of the leap multipliers A = a^P mod m.
(a) worst normalized spectral figure min S_k (2<=k<=6) for every P = 1..256;
(b) S_k versus dimension k for the serial multiplier and the tested leap multipliers.
Data: scan.json (computed by spec/scan.py, exact LLL + Fincke-Pohst)."""
import json, statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({'font.family': 'TeX Gyre Pagella', 'mathtext.fontset': 'custom', 'mathtext.rm': 'TeX Gyre Pagella', 'mathtext.it': 'TeX Gyre Pagella:italic', 'mathtext.bf': 'TeX Gyre Pagella:bold', 'mathtext.sf': 'TeX Gyre Pagella', 'font.size': 10.2, 'axes.linewidth': 0.6,
                     'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'xtick.major.size': 3, 'ytick.major.size': 3})
import os
scan = json.load(open('scan.json' if os.path.exists('scan.json') else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'spectral', 'scan.json')))
P = [r[0] for r in scan]
S = {r[0]: r[2] for r in scan}
mn = {p: min(S[p]) for p in P}
TESTED = [4, 16, 64, 256]
TEAL, AMBER, GREY, RED = '#0E6E78', '#C77700', '#A9B3BD', '#B03A2E'
AMB_SHADES = {4: '#D55E00', 16: '#E69F00', 64: '#3A8FC7', 256: '#B05C94'}
MARK = {4: 's', 16: '^', 64: 'D', 256: 'v'}

fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.3, 6.4), gridspec_kw={'height_ratios': [1.1, 1]})

# ---- (a) min S_k for every P
ax.axhline(0.8, color=RED, lw=0.9, ls=(0, (5, 3)), zorder=5)
ax.text(257, 0.815, '25% criterion ($S_k \\geq 0.8$)', color=RED, ha='right', va='bottom', fontsize=9.0,
        bbox=dict(fc='white', ec='none', pad=0.8), zorder=6)   # above the line, clear of the bars
others = [p for p in P if p > 1 and p not in TESTED]
ax.vlines(others, 0, [mn[p] for p in others], color=GREY, lw=0.9, zorder=2)
ax.vlines([1], 0, [mn[1]], color=TEAL, lw=1.6, zorder=3)
ax.plot([1], [mn[1]], 'o', color=TEAL, ms=4, zorder=4)
for p in TESTED:
    ax.vlines([p], 0, [mn[p]], color=AMB_SHADES[p], lw=1.6, zorder=3)
    ax.plot([p], [mn[p]], MARK[p], color=AMB_SHADES[p], mec='white', mew=0.4, ms=4.8, zorder=4)
med = statistics.median(mn[p] for p in P if p > 1)
ax.axhline(med, color='#5D6D7E', lw=0.7, ls=':', zorder=1)
ax.annotate('serial $a$\n$\\min S_k = {:.3f}$'.format(mn[1]), (1, mn[1]), xytext=(10, 0.93),
            fontsize=8.4, color=TEAL, ha='left', va='center',
            arrowprops=dict(arrowstyle='-', lw=0.6, color=TEAL, shrinkA=0, shrinkB=2))
best = max((p for p in P if p > 1), key=lambda p: mn[p])
ax.annotate('best $P={}$: {:.3f}'.format(best, mn[best]), (best, mn[best]), xytext=(best + 12, 0.71),
            fontsize=8.4, color='#34495E', ha='left', va='center',
            arrowprops=dict(arrowstyle='-', lw=0.5, color='#34495E', shrinkA=0, shrinkB=1.5))
from matplotlib.lines import Line2D
H = [Line2D([0], [0], color=TEAL, lw=1.6, marker='o', ms=4, label='serial $a$ ($P = 1$)')]
H += [Line2D([0], [0], color=AMB_SHADES[p], lw=1.6, marker=MARK[p], ms=4.5, mec='white', mew=0.4,
             label='$P = %d$ ($A = a^{%d}$)' % (p, p)) for p in TESTED]
H += [Line2D([0], [0], color=GREY, lw=1.6, label='other $P$ (not tested)')]
H += [Line2D([0], [0], color='#5D6D7E', lw=0.9, ls=':', label='median, $P \\geq 2$ ({:.2f})'.format(med))]
ax.legend(handles=[H[0], H[3], H[1], H[4], H[2], H[5], H[6]], loc='upper right', bbox_to_anchor=(1.0, 1.03),
          fontsize=8.4, frameon=False, ncol=3, handlelength=1.6, columnspacing=1.1, labelspacing=0.35)
ax.set_xlim(-3, 259); ax.set_ylim(0, 1.2); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
ax.xaxis.set_major_locator(MultipleLocator(32)); 
ax.set_xlabel('Number of processors $P$'); ax.set_ylabel(r'Worst $S_k$, $2 \leq k \leq 6$')
[ax.axhline(y, color='#E5E8EB', lw=0.5, zorder=0) for y in (0.2, 0.4, 0.6, 1.0)]
ax.spines[['top', 'right']].set_visible(False)
ax.annotate('(a)', xy=(0.5, 0), xycoords='axes fraction', xytext=(0, -46), textcoords='offset points',
            ha='center', va='top', fontsize=11.4, fontweight='bold')   # centred below the panel

# ---- (b) S_k versus k
k = [2, 3, 4, 5, 6]
bx.axhline(0.8, color=RED, lw=0.9, ls=(0, (5, 3)), zorder=5)
bx.plot(k, S[1], '-o', color=TEAL, lw=1.6, ms=4, label='$a$ (serial)', zorder=4)
for p in TESTED:
    bx.plot(k, S[p], '-' + MARK[p], color=AMB_SHADES[p], lw=1.0, ms=3.8, mec='white', mew=0.4,
            label='$a^{%d}$' % p, zorder=3)
bx.set_xticks(k); bx.set_xlim(1.8, 6.2); bx.set_ylim(0, 1.2); bx.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])

bx.set_xlabel('Dimension $k$'); bx.set_ylabel('$S_k$')
[bx.axhline(y, color='#E5E8EB', lw=0.5, zorder=0) for y in (0.2, 0.4, 0.6, 1.0)]
bx.spines[['top', 'right']].set_visible(False)
bx.legend(loc='lower left', fontsize=9.0, frameon=False, ncol=5, handlelength=2.2, columnspacing=1.4)
bx.annotate('(b)', xy=(0.5, 0), xycoords='axes fraction', xytext=(0, -46), textcoords='offset points',
            ha='center', va='top', fontsize=11.4, fontweight='bold')   # centred below the panel

fig.tight_layout(h_pad=1.2)
fig.savefig('fig12.pdf'); fig.savefig('fig12.png', dpi=300)
print('best', best, mn[best], 'median', med)
