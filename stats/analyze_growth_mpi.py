#!/usr/bin/env python3
"""MPI version (folder names give the arm; serial = P = 1 run).
Analyze the growth comparison (serial reference, leaping, block splitting,
MRG32k3a) produced by run_emul.sh.

    python3 analyze_growth.py [RUNDIR]          (default: this folder)

Writes into RUNDIR/results/:
    per_run.csv          one row per run
    arm_summary.csv      mean / sd per arm
    tests.txt            KS, Welch-TOST equivalence and isotropy tests
    table_growth.tex     LaTeX rows for the manuscript table
    figA3_growth_mpi.pdf/.png  volume fraction vs time and time-to-confluence
"""
import csv, glob, math, os, sys
import numpy as np
from scipy import stats

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(__file__))
RES = os.path.join(ROOT, "results"); os.makedirs(RES, exist_ok=True)
ARMS = ["serial", "serialb", "leap", "block", "mrg"]
LABEL = {"serial": "Single stream (P = 1)", "serialb": "Single stream, balanced seeding", "leap": "Leaping", "block": "Block splitting",
         "mrg": "MRG32k3a"}
PLAIN = {"serial": "Single stream (P = 1)", "serialb": "Single stream, balanced seeding", "leap": "Leaping", "block": "Block splitting",
         "mrg": "MRG32k3a"}
DELTA_REL = 0.01     # equivalence margin: +-1% of the serial-arm mean
GRID = np.linspace(0, 14.0, 1401)   # days; must exceed the longest run

def load():
    runs = []
    for arm in ARMS:
        for d in sorted(glob.glob(os.path.join(ROOT, "runs", arm, "rep*"))):
            sf, gf = os.path.join(d, "run_summary.dat"), os.path.join(d, "growth.dat")
            if not (os.path.exists(sf) and os.path.exists(gf)):
                continue
            f = open(sf).read().split()
            g = np.loadtxt(gf, comments="#")
            days, cells, cover = g[:, 1], g[:, 2], g[:, 3]
            # MPI run_summary.dat has the population speed after the
            # confluence field, so the later fields are shifted by one
            r = dict(arm=arm, rep=int(f[1]), P=int(f[2]), nx=int(f[3]), ny=int(f[4]),
                     nz=int(f[5]), iters=int(f[6]), Tc=float(f[7]), conf=float(f[8]),
                     dmax=int(f[10]), dmin=int(f[11]), dsum=int(f[12]), R=float(f[13]),
                     overrun=f[14] == "T", div=np.array(f[16:22], float),
                     mig=np.array(f[22:28], float), days=days, cells=cells, cover=cover)
            # time to 50% and 90% confluence (linear interpolation)
            for q, key in [(0.5, "t50"), (0.9, "t90")]:
                r[key] = float(np.interp(q, cover, days))
            r["curve"] = np.interp(GRID, days, cover, right=np.nan)
            runs.append(r)
    return runs

def welch_tost(a, b, delta):
    """Two one-sided Welch t-tests for |mean(a)-mean(b)| < delta. Returns p."""
    a, b = np.asarray(a), np.asarray(b)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    d = a.mean() - b.mean()
    p1 = 1 - stats.t.cdf((d + delta) / se, df)   # H0: d <= -delta
    p2 = stats.t.cdf((d - delta) / se, df)       # H0: d >= +delta
    return max(p1, p2), d, se

def main():
    runs = load()
    by = {a: [r for r in runs if r["arm"] == a] for a in ARMS}
    by = {a: v for a, v in by.items() if v}
    arms = list(by)
    # ---- per-run csv
    with open(os.path.join(RES, "per_run.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arm", "rep", "P", "steps", "T_conf_days", "t50_days", "t90_days",
                    "R", "max_draws_per_proc", "overrun"] +
                   [f"div_{d}" for d in "ENWSUD"] + [f"mig_{d}" for d in "ENWSUD"])
        for r in runs:
            w.writerow([r["arm"], r["rep"], r["P"], r["iters"], r["Tc"], f"{r['t50']:.4f}",
                        f"{r['t90']:.4f}", r["R"], r["dmax"], r["overrun"]] +
                       [int(x) for x in r["div"]] + [int(x) for x in r["mig"]])
    # ---- per-arm summary and isotropy
    metrics = ["Tc", "t50", "t90", "R"]
    out = []
    summ = {}
    for a in arms:
        v = by[a]
        s = {m: (np.mean([r[m] for r in v]), np.std([r[m] for r in v], ddof=1)) for m in metrics}
        div = sum(r["div"] for r in v); mig = sum(r["mig"] for r in v)
        s["div_chi2"] = stats.chisquare(div); s["mig_chi2"] = stats.chisquare(mig)
        # per-run isotropy p-values, then KS of those p-values against U(0,1)
        pd_ = [stats.chisquare(r["div"]).pvalue for r in v]
        pm_ = [stats.chisquare(r["mig"]).pvalue for r in v]
        s["div_runs"] = (np.mean(np.array(pd_) < 0.05), stats.kstest(pd_, "uniform").pvalue)
        s["mig_runs"] = (np.mean(np.array(pm_) < 0.05), stats.kstest(pm_, "uniform").pvalue)
        s["div_frac"] = div / div.sum(); s["mig_frac"] = mig / mig.sum()
        s["n"] = len(v); s["overruns"] = sum(r["overrun"] for r in v)
        s["maxdraw"] = max(r["dmax"] for r in v)
        summ[a] = s
    with open(os.path.join(RES, "arm_summary.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arm", "n"] + [f"{m}_{k}" for m in metrics for k in ("mean", "sd")] +
                   ["div_chi2_p", "mig_chi2_p", "max_draws_per_proc", "block_overruns"])
        for a in arms:
            s = summ[a]
            w.writerow([a, s["n"]] + [f"{s[m][i]:.5f}" for m in metrics for i in (0, 1)] +
                       [f"{s['div_chi2'].pvalue:.3g}", f"{s['mig_chi2'].pvalue:.3g}",
                        s["maxdraw"], s["overruns"]])
    # ---- tests
    out.append("Growth comparison: %s" % ", ".join(f"{a} (n = {summ[a]['n']})" for a in arms))
    r0 = runs[0]
    out.append(f"Array {r0['nx']}x{r0['ny']}x{r0['nz']}, P = {max(r['P'] for r in runs)}")
    out.append("")
    for a in arms:
        s = summ[a]
        out.append(f"{a:7s} T_conf = {s['Tc'][0]:.4f} +- {s['Tc'][1]:.4f} d | t50 = {s['t50'][0]:.4f} +- "
                   f"{s['t50'][1]:.4f} d | t90 = {s['t90'][0]:.4f} +- {s['t90'][1]:.4f} d | R = "
                   f"{s['R'][0]:.3f} +- {s['R'][1]:.3f} | max draws/proc = {s['maxdraw']}"
                   f" | block overruns = {s['overruns']}")
    out.append("")
    ref = "serialb" if "serialb" in arms else ("serial" if "serial" in arms else arms[0])
    pairs = [(a, ref) for a in arms if a != ref] + [(x, y) for i, x in enumerate(arms) for y in
                                                      arms[i + 1:] if ref not in (x, y)]
    testrows = []
    for x, y in pairs:
        for m in ["Tc", "t50", "t90"]:
            A = [r[m] for r in by[x]]; B = [r[m] for r in by[y]]
            ks = stats.ks_2samp(A, B)
            delta = DELTA_REL * summ[ref][m][0]
            pt, d, se = welch_tost(A, B, delta)
            welch = stats.ttest_ind(A, B, equal_var=False)
            out.append(f"{x:6s} vs {y:6s} {m:4s}: diff = {d:+.4f} d (SE {se:.4f}), Welch p = "
                       f"{welch.pvalue:.3f}, KS p = {ks.pvalue:.3f}, TOST(+-{delta:.4f} d) p = {pt:.2g}")
            testrows.append((x, y, m, d, welch.pvalue, ks.pvalue, pt, delta))
    out.append("")
    out.append("Isotropy (pooled over replicates; chi^2 with 5 df against equal counts)")
    for a in arms:
        s = summ[a]
        out.append(f"{a:7s} division:  fractions E,N,W,S,U,D = " +
                   " ".join(f"{x:.4f}" for x in s["div_frac"]) +
                   f"  chi2 = {s['div_chi2'].statistic:.1f}, p = {s['div_chi2'].pvalue:.3g};"
                   f" per-run p<0.05 in {100*s['div_runs'][0]:.0f}% of runs (KS vs U: p = {s['div_runs'][1]:.3g})")
        out.append(f"{a:7s} migration: fractions E,N,W,S,U,D = " +
                   " ".join(f"{x:.4f}" for x in s["mig_frac"]) +
                   f"  chi2 = {s['mig_chi2'].statistic:.1f}, p = {s['mig_chi2'].pvalue:.3g};"
                   f" per-run p<0.05 in {100*s['mig_runs'][0]:.0f}% of runs (KS vs U: p = {s['mig_runs'][1]:.3g})")
    # Between-arm comparison of the direction distributions at replicate
    # level (directions within one run are not independent events, so a
    # pooled contingency test would be anticonservative): Kruskal-Wallis on
    # the per-run fraction of each direction, Bonferroni over 6 directions.
    # Only the parallel arms are compared (the single-process run, P = 1 with
    # global seeding, is a reference, not a stream construction; it is
    # compared with each parallel arm by Mann-Whitney below).
    def frac(a, kind, j):
        return [r[kind][j] / r[kind].sum() for r in by[a]]
    par = [a for a in arms if a not in ("serial", "serialb")]
    out.append("")
    out.append("Between-arm comparison of direction fractions (replicate level, Kruskal-Wallis, "
               "arms: " + ", ".join(par) + ")")
    summ["kw"] = {}
    for kind in ["div", "mig"]:
        ps = [stats.kruskal(*[frac(a, kind, j) for a in par]).pvalue for j in range(6)]
        summ["kw"][kind] = min(1.0, 6 * min(ps))
        out.append(f"{kind}: p per direction E,N,W,S,U,D = " + " ".join(f"{p:.3g}" for p in ps) +
                   f"; Bonferroni-adjusted min p = {summ['kw'][kind]:.3g}")
    # Single process vs each parallel arm: two-sided Mann-Whitney U on the
    # per-run fraction of each direction. The family for the adjustment is
    # all 6 directions x len(par) arms (18 tests per kind with three parallel
    # arms), since a direction singled out after inspection must be adjusted
    # for the directions that were not; Bonferroni and Holm are both given.
    if "serial" in arms and par:
        out.append("")
        out.append("Single process vs parallel arms, direction fractions (replicate level, two-sided "
                   f"Mann-Whitney U; adjusted over {6 * len(par)} tests per kind)")
        summ["mw"] = {}
        for kind in ["div", "mig"]:
            tests = []
            for j, dname in enumerate("ENWSUD"):
                s_ = frac("serial", kind, j)
                for a in par:
                    p = stats.mannwhitneyu(s_, frac(a, kind, j), alternative="two-sided").pvalue
                    tests.append((dname, a, np.mean(s_), np.mean(frac(a, kind, j)), p))
            m_ = len(tests)
            order_ = sorted(range(m_), key=lambda i: tests[i][4])
            holm = [0.0] * m_; run = 0.0
            for rank, i in enumerate(order_):          # Holm step-down, monotone
                run = max(run, min(1.0, (m_ - rank) * tests[i][4])); holm[i] = run
            summ["mw"][kind] = []
            for i, (dname, a, ms_, ma_, p) in enumerate(tests):
                bonf = min(1.0, m_ * p)
                summ["mw"][kind].append((dname, a, ms_, ma_, p, bonf, holm[i]))
                out.append(f"{kind} {dname} serial vs {a:6s}: fraction {ms_:.5f} vs {ma_:.5f}, "
                           f"p = {p:.3g}, Bonferroni p = {bonf:.3g}, Holm p = {holm[i]:.3g}"
                           + ("  *" if holm[i] < 0.05 else ""))
    # anisotropy contrasts per arm: (E+W)/(N+S) and (E+W+N+S)/(2(U+D)) - 1
    out.append("")
    out.append("Anisotropy contrasts (mean over runs, percent): horizontal x vs y, horizontal vs vertical")
    for a in arms:
        for kind in ["div", "mig"]:
            xy = [100 * ((r[kind][0] + r[kind][2]) / (r[kind][1] + r[kind][3]) - 1) for r in by[a]]
            hv = [100 * ((r[kind][:4].sum()) / (2 * r[kind][4:].sum()) - 1) for r in by[a]]
            out.append(f"{a:7s} {kind}: x/y excess = {np.mean(xy):+.3f} +- {np.std(xy, ddof=1):.3f} %, "
                       f"horizontal/vertical excess = {np.mean(hv):+.3f} +- {np.std(hv, ddof=1):.3f} %")
    open(os.path.join(RES, "tests.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))

    # ---- LaTeX rows
    def ms(a, m, f="{:.3f}"):
        return f"{f.format(summ[a][m][0])} $\\pm$ {f.format(summ[a][m][1])}"
    order = [a for a in ["leap", "block", "mrg", "serialb", "serial"] if a in arms]
    tex = []
    tex.append("Time to confluence (days) & " + " & ".join(ms(a, "Tc") for a in order) + r" \\")
    tex.append("Time to 50\\% volume fraction (days) & " + " & ".join(ms(a, "t50") for a in order) + r" \\")
    tex.append("Time to 90\\% volume fraction (days) & " + " & ".join(ms(a, "t90") for a in order) + r" \\")
    tex.append("Draws per site, $R$ & " + " & ".join(ms(a, "R", "{:.2f}") for a in order) + r" \\")
    tex.append("Division directions, $\\chi^2$ isotropy ($p$) & " +
               " & ".join(f"{summ[a]['div_chi2'].pvalue:.2g}" for a in order) + r" \\")
    tex.append("Migration directions, $\\chi^2$ isotropy ($p$) & " +
               " & ".join(f"{summ[a]['mig_chi2'].pvalue:.2g}" for a in order) + r" \\")
    open(os.path.join(RES, "table_growth.tex"), "w").write("\n".join(tex) + "\n")

    # ---- figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    plt.rcParams.update({"font.family": "TeX Gyre Pagella", "mathtext.fontset": "custom", "mathtext.rm": "TeX Gyre Pagella", "mathtext.it": "TeX Gyre Pagella:italic", "mathtext.bf": "TeX Gyre Pagella:bold", "mathtext.sf": "TeX Gyre Pagella", "font.size": 10.1, "axes.linewidth": 0.6,
                         "xtick.major.width": 0.6, "ytick.major.width": 0.6})
    COL = {"leap": "#2a78d6", "block": "#eb6834", "mrg": "#1baf7a", "serialb": "#333333", "serial": "#8a63d2"}
    LS = {"leap": "-", "block": (0, (5, 2)), "mrg": (0, (1, 1.5)), "serialb": "-", "serial": (0, (6, 2, 1, 2))}
    INK, MUTED, GRIDC = "#1f2933", "#5f6b7a", "#e3e7eb"
    COLUMN = os.environ.get("LAYOUT", "col") == "col"
    if COLUMN:
        fig, axs = plt.subplots(3, 1, figsize=(6.3, 9.4), gridspec_kw=dict(height_ratios=[1, 1, 0.9]))
    else:
        fig, axs = plt.subplots(1, 3, figsize=(10.2, 3.5), gridspec_kw=dict(width_ratios=[1.25, 1.25, 1]))
    ax, axd, axb = axs
    def under(a, s):
        """Panel title under the panel: below the x-axis label (or tick labels), centred on the axes."""
        if not a.get_xlabel():
            a.set_xlabel(" ", fontsize=1, labelpad=0)   # empty label still sits below the tick labels, so it can anchor the title
        a.annotate(s, xy=(0.5, 0), xycoords=(a.transAxes, a.xaxis.label), xytext=(0, -5),
                   textcoords="offset points", ha="center", va="top", fontsize=10.1, color=INK)
    serial_mean = np.nanmean(np.array([r["curve"] for r in by.get(ref, runs)]), axis=0)
    # inset in (a): zoom on the time of largest spread, where the +-1 SD bands are visible
    Cr = np.array([r["curve"] for r in by[ref]])
    sr = np.nanstd(Cr, axis=0, ddof=1)
    tz = GRID[np.nanargmax(sr)]
    x0, x1 = tz - 0.04, tz + 0.04
    axin = ax.inset_axes([0.10, 0.49, 0.40, 0.47] if COLUMN else [0.19, 0.42, 0.36, 0.48])
    yz = []
    for a in order:
        C = np.array([r["curve"] for r in by[a]])
        m = np.nanmean(C, axis=0); s = np.nanstd(C, axis=0, ddof=1)
        ok = ~np.isnan(m)
        # panel (a) and its inset in percent of the volume
        ax.plot(GRID[ok], 100 * m[ok], color=COL[a], ls=LS[a], lw=1.6 if a != ref else 1.2,
                label=PLAIN[a], zorder=3 if a != ref else 2)
        ax.fill_between(GRID[ok], 100 * (m - s)[ok], 100 * (m + s)[ok], color=COL[a], alpha=0.12, lw=0)
        w = ok & (GRID >= x0) & (GRID <= x1)
        axin.plot(GRID[w], 100 * m[w], color=COL[a], ls=LS[a], lw=1.2, zorder=3)
        axin.fill_between(GRID[w], 100 * (m - s)[w], 100 * (m + s)[w], color=COL[a], alpha=0.13, lw=0)
        yz += [100 * np.min((m - s)[w]), 100 * np.max((m + s)[w])]
        if a != ref:
            d = m - serial_mean
            okd = ~np.isnan(d)
            axd.plot(GRID[okd], 100 * d[okd], color=COL[a], ls=LS[a], lw=1.4, label=PLAIN[a])
    # serial-arm band as reference in the difference panel
    C0 = np.array([r["curve"] for r in by[ref]])
    s0 = np.nanstd(C0, axis=0, ddof=1) / math.sqrt(len(C0))
    ok0 = ~np.isnan(s0)
    # SE of a difference between two arm means (equal n, similar spread)
    axd.fill_between(GRID[ok0], -200 * math.sqrt(2) * s0[ok0], 200 * math.sqrt(2) * s0[ok0],
                     color="#9aa5b1", alpha=0.25, lw=0, label="±2 SE of a difference")
    ax.set_xlabel("Time (days)"); ax.set_ylabel("Volume coverage (%)")
    under(ax, "(a) Mean volume coverage (band: ±1 SD)")
    axd.set_xlabel("Time (days)"); axd.set_ylabel("Difference from reference (% points)")
    under(axd, "(b) Arm mean minus single-stream (P = 1) mean")
    axd.axhline(0, color=COL[ref], lw=1.2, zorder=2.5)
    axin.set_xlim(x0, x1); axin.set_ylim(min(yz), max(yz))
    axin.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.04))
    axin.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4))
    axin.tick_params(labelsize=8.5, colors=MUTED, labelcolor=INK, length=2)
    axin.grid(True, color=GRIDC, lw=0.4); axin.set_axisbelow(True)
    for sp in axin.spines.values(): sp.set_color(MUTED); sp.set_linewidth(0.5)
    ax.indicate_inset_zoom(axin, edgecolor=MUTED, alpha=0.8)
    # time to confluence strip plot
    for i, a in enumerate(order):
        v = np.array([r["Tc"] for r in by[a]])
        jit = (np.random.default_rng(i).random(len(v)) - 0.5) * 0.28
        axb.scatter(i + jit, v, s=11, color=COL[a], edgecolor="white", linewidth=0.4, zorder=3)
        axb.plot([i - 0.25, i + 0.25], [v.mean()] * 2, color=INK, lw=1.4, zorder=4)
    axb.set_xticks(range(len(order)))
    SHORT = {"leap": "Leap", "block": "Block", "mrg": "MRG", "serialb": "Single\nbalanced", "serial": "Single\nP = 1"}
    if COLUMN:
        SHORT = {"leap": "Leaping", "block": "Block splitting", "mrg": "MRG32k3a",
                 "serialb": "Single stream,\nbalanced seeding", "serial": "Single stream,\nP = 1"}
    axb.set_xticklabels([SHORT[a] for a in order], fontsize=9.0 if COLUMN else 7.5)
    axb.set_ylabel("Time to confluence (days)")
    under(axb, "(c) Time to confluence")
    for a_ in axs:
        a_.grid(True, color=GRIDC, lw=0.5); a_.set_axisbelow(True)
        for sp in ("top", "right"): a_.spines[sp].set_visible(False)
        a_.tick_params(colors=MUTED, labelcolor=INK)
    ax.set_xlim(0, GRID[~np.isnan(serial_mean)].max() + 0.1); axd.set_xlim(ax.get_xlim())
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = axd.get_legend_handles_labels()
    h1 += [h for h, l in zip(h2, l2) if l.startswith("±")]; l1 += [l for l in l2 if l.startswith("±")]
    l1 = [l + " (reference)" if l == PLAIN[ref] else l for l in l1]
    if COLUMN:
        # legend in panel (b), upper left (empty before day 6)
        axd.legend(h1, l1, loc="upper left", frameon=False, fontsize=9.0)
        # panel (a) gets its own legend of the arms, below the inset
        ha, la = ax.get_legend_handles_labels()
        ax.legend(ha, la, loc="lower left", bbox_to_anchor=(0.085, 0.06), ncol=1,
                  frameon=False, fontsize=8.3, handlelength=2.4, columnspacing=1.2,
                  labelspacing=0.25)
        fig.tight_layout(h_pad=1.2)
        name = "figA3_growth_mpi"
    else:
        fig.legend(h1, l1, loc="lower center", ncol=3, frameon=False, fontsize=9.0, bbox_to_anchor=(0.5, 0.0))
        fig.tight_layout(rect=(0, 0.13, 1, 1))
        name = "figA3_growth_mpi_row"
    fig.savefig(os.path.join(RES, name + ".pdf")); fig.savefig(os.path.join(RES, name + ".png"), dpi=300)
    print("wrote", RES)

if __name__ == "__main__":
    main()
