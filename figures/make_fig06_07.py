"""Figures 6 and 7 (revised 3 Dec 2026): leaping and block splitting of one MLCG stream over P = 4 processors.

Convention of the code (rng_arms.f90): a processor's seed is an initialized integer state and is not
returned; each call first updates state = mult * state mod m and then returns state / m.
  Leaping (Fig. 6):  processor i (1-based) is initialized with y_i = a^(i-1) y1 and returns
                     y_(jP+i), j = 1, 2, ...  (multiplier A = a^P mod m).
  Blocks (Fig. 7):   processor i is initialized with y_((i-1)L+1) = a^((i-1)L) y1 and returns exactly the
                     L states y_((i-1)L+j+1), j = 1..L (multiplier a).
Serial sequence: y1 is the seed, y_n = a^(n-1) y1 mod m; the serial generator returns y2, y3, ...
Dashed boxes: initialized states (not returned); solid boxes: returned states.
Outputs: fig06.pdf/.svg/.png and fig07.pdf/.svg/.png (PNG at 600 dpi)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({'font.family': 'TeX Gyre Pagella', 'mathtext.fontset': 'custom',
                     'mathtext.rm': 'TeX Gyre Pagella', 'mathtext.it': 'TeX Gyre Pagella:italic',
                     'mathtext.bf': 'TeX Gyre Pagella:bold', 'mathtext.sf': 'TeX Gyre Pagella',
                     'font.size': 10.1, 'svg.fonttype': 'none'})
P, L = 4, 4
COL = ['#0E7C86', '#D98E04', '#7A4EAB', '#C0392B']      # processor colours (teal, amber, purple, red)
LIGHT = ['#CFE8EA', '#F7E3BF', '#E2D7EF', '#F2D0CC']
GREY, GREYL, INK = '#7F8C8D', '#ECEFF1', '#2C3E50'
CW, CH, GAP = 0.36, 0.34, 0.04          # box width, height, gap in the serial row
PSTEP = CW + 0.34                        # box pitch in the processor rows
PX0 = 0.55                               # x of the first processor box


def cell(ax, x, y, txt, fc, ec, tc='black', dashed=False, lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), CW, CH, boxstyle='round,pad=0,rounding_size=0.04', fc=fc, ec=ec,
                                lw=1.15 if dashed else lw, ls=(0, (3.2, 1.8)) if dashed else '-'))
    ax.text(x + CW / 2, y + CH / 2, txt, ha='center', va='center', color=tc, fontsize=9.2)


def serial_row(ax, y, n, style):
    """style(k) -> (fill, edge, dashed) for serial box k (0-based, state y_(k+1))."""
    ax.text(-0.15, y + CH / 2 + 0.02, 'Serial state sequence\n' + r'($\times\,a$ per step)', ha='right',
            va='center', fontsize=9.5, linespacing=1.3)
    for k in range(n):
        fc, ec, dashed = style(k)
        cell(ax, k * (CW + GAP), y, r'$y_{%d}$' % (k + 1), fc, ec, dashed=dashed)
    ax.text(n * (CW + GAP) + 0.02, y + CH / 2, r'$\cdots$', va='center', fontsize=12.3)
    for k in range(n - 1):                               # every serial step multiplies by a
        x0 = k * (CW + GAP) + CW / 2; x1 = (k + 1) * (CW + GAP) + CW / 2
        ax.add_patch(FancyArrowPatch((x0, y + CH + 0.03), (x1, y + CH + 0.03), connectionstyle='arc3,rad=-0.45',
                                     arrowstyle='-|>', mutation_scale=6, lw=0.5, color=GREY))


def bracket(ax, k0, k1, y, label, color=INK, fs=8.2):
    """Subtle bracket under serial boxes k0..k1 (0-based, inclusive)."""
    x0 = k0 * (CW + GAP) + 0.02; x1 = k1 * (CW + GAP) + CW - 0.02
    ax.plot([x0, x0, x1, x1], [y + 0.05, y, y, y + 0.05], color=color, lw=0.7)
    ax.text((x0 + x1) / 2, y - 0.04, label, ha='center', va='top', fontsize=fs, color=color)


def proc_rows(ax, y0, seeds, outputs, mult, seed_label, ellipsis):
    for p in range(P):
        y = y0 - p * (CH + 0.22)
        ax.text(-0.15, y + CH / 2, 'Processor %d' % (p + 1), ha='right', va='center', fontsize=9.5,
                color=COL[p], fontweight='bold')
        cell(ax, PX0, y, r'$y_{%d}$' % seeds[p], 'white', COL[p], tc=COL[p], dashed=True)   # initialized state
        for j, k in enumerate(outputs[p], start=1):                                       # returned states
            x = PX0 + j * PSTEP
            cell(ax, x, y, r'$y_{%d}$' % k, COL[p], COL[p], tc='white')
            ax.add_patch(FancyArrowPatch((x - PSTEP + CW + 0.015, y + CH / 2), (x - 0.01, y + CH / 2),
                                         arrowstyle='-|>', mutation_scale=6, lw=0.7, color=COL[p]))
            ax.text(x - (PSTEP - CW) / 2, y + CH / 2 + 0.035, mult, ha='center', va='bottom', fontsize=7.6,
                    color=COL[p])
        xe = PX0 + len(outputs[p]) * PSTEP + CW
        if ellipsis:
            ax.text(xe + 0.06, y + CH / 2, r'$\cdots$', va='center', fontsize=11.2, color=COL[p])
        ax.text(XLAB, y + CH / 2, seed_label(p), ha='left', va='center', fontsize=9.2)
    return y0 + CH + 0.05


def headings(ax, ytop, n_out, right):
    ax.text(PX0 + CW / 2, ytop, 'Initialized state\n(not returned)', ha='center', va='bottom', fontsize=8.2,
            color=INK, linespacing=1.15)
    xa = PX0 + PSTEP; xb = PX0 + n_out * PSTEP + CW
    ax.text((xa + xb) / 2, ytop, right, ha='center', va='bottom', fontsize=8.2, color=INK)
    ax.plot([xa, xb], [ytop - 0.015, ytop - 0.015], color=INK, lw=0.5)


def save(fig, name):
    fig.savefig(name + '.pdf'); fig.savefig(name + '.svg'); fig.savefig(name + '.png', dpi=600)


# ---------------- Figure 6: leaping ----------------
N6 = 16
XLAB = 3.85
fig, ax = plt.subplots(figsize=(7.4, 3.45))
top = 2.0
serial_row(ax, top, N6, lambda k: (LIGHT[k % P], COL[k % P], k < P))   # y1..y4 dashed: initialization states
ax.text(-0.15, top - 0.30, 'Dashed: initialization states ' + r'$y_1$' + '–' + r'$y_4$;' + '\n' + r'$y_1$ = serial seed; serial outputs $y_2, y_3, \ldots$',
        ha='right', va='top', fontsize=7.8, color=INK, linespacing=1.25)
bracket(ax, 0, 3, top - 0.07, 'Processor initialization states')
bracket(ax, 4, 15, top - 0.07, r'Returned states in interleaved order, from $y_5$')
y0 = top - 1.12
seeds6 = [p + 1 for p in range(P)]
outs6 = [[j * P + p + 1 for j in range(1, 4)] for p in range(P)]
yh = proc_rows(ax, y0, seeds6, outs6, r'$\times A$',
               lambda p: r'seed $x_1^{(%d)} = a^{%d}\,y_1 \ (\mathrm{mod}\ m)$' % (p + 1, p), ellipsis=True)
headings(ax, yh + 0.13, 3, 'Returned states')
ax.text(XLAB, yh + 0.14, r'$A = a^{P}\ (\mathrm{mod}\ m),\ \ P = 4$', ha='left', va='bottom', fontsize=9.2)
ax.set_xlim(-1.75, 7.0); ax.set_ylim(y0 - 3 * (CH + 0.22) - 0.08, top + 0.52); ax.axis('off')
fig.tight_layout(pad=0.2)
save(fig, 'fig06')

# ---------------- Figure 7: block splitting ----------------
N7 = 17
XLAB = 4.5
fig, ax = plt.subplots(figsize=(7.6, 3.45))
blk = lambda k: (k - 1) // L                 # block of serial box k (k >= 1); k = 0 is the seed y1
serial_row(ax, top, N7, lambda k: (GREYL, GREY, True) if k == 0 else (LIGHT[blk(k)], COL[blk(k)], False))
for b in range(P + 1):                       # boundaries after y1, y5, y9, y13, y17
    xb = (1 + b * L) * (CW + GAP) - GAP / 2
    ax.plot([xb, xb], [top - 0.06, top + CH + 0.06], color=INK, lw=1.1)
ax.text(CW / 2, top - 0.11, 'seed', ha='center', va='top', fontsize=8.2, color=GREY)
for b in range(P):
    xc = (1 + b * L + L / 2) * (CW + GAP) - GAP / 2
    ax.text(xc, top - 0.11, 'Block %d\n' % (b + 1) + r'($L$ returned states)', ha='center', va='top', fontsize=8.2,
            color=COL[b], linespacing=1.15)
y0 = top - 1.25
seeds7 = [p * L + 1 for p in range(P)]
outs7 = [[p * L + j + 1 for j in range(1, L + 1)] for p in range(P)]
expo = ['0', 'L', '2L', '3L']
yh = proc_rows(ax, y0, seeds7, outs7, r'$\times a$',
               lambda p: r'seed $x_1^{(%d)} = a^{%s}\,y_1 \ (\mathrm{mod}\ m)$' % (p + 1, expo[p]), ellipsis=False)
headings(ax, yh + 0.13, L, r'$L = 4$ returned states')
ax.text(XLAB, yh + 0.14, r'multiplier $a,\ \ P = 4,\ \ L = 4$', ha='left', va='bottom', fontsize=9.2)
ax.text(PX0, y0 - 3 * (CH + 0.22) - 0.1,
        r'$y_5, y_9, y_{13}$: last returned state of one block and initialized (not returned) state of the next;'
        ' no returned state is shared.', ha='left', va='top', fontsize=7.8, color=INK)
ax.set_xlim(-1.75, 7.25); ax.set_ylim(y0 - 3 * (CH + 0.22) - 0.32, top + 0.52); ax.axis('off')
fig.tight_layout(pad=0.2)
save(fig, 'fig07')

# ---------------- index checks ----------------
assert outs6 == [[5, 9, 13], [6, 10, 14], [7, 11, 15], [8, 12, 16]] and seeds6 == [1, 2, 3, 4]
assert outs7 == [[2, 3, 4, 5], [6, 7, 8, 9], [10, 11, 12, 13], [14, 15, 16, 17]] and seeds7 == [1, 5, 9, 13]
print('ok')
