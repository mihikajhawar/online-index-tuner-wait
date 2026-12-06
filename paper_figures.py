"""Print-quality figures for the paper, drawn directly from results/ (300 dpi PNG + PDF).

    python paper_figures.py      -> figures/fig1_architecture.png ... fig4_threshold_sweep.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
RES, FIG = HERE / "results", HERE / "figures"
FIG.mkdir(exist_ok=True)

for f in fm.findSystemFonts():
    if "texgyretermes" in f.lower():
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "TeX Gyre Termes", "font.size": 9, "axes.titlesize": 9.5,
                     "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
BLUE, ORANGE, GREY, DARK, RED = "#1f5aa6", "#d9772b", "#9a9a9a", "#4d4d4d", "#c0392b"
S, I, C1, O = "Sustained(k=3,d=0.2)", "Immediate", "CostAmortized(b=1.0)", "Oracle"


def save(fig, name):
    fig.savefig(FIG / f"{name}.png")
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)


def fig1():
    fig, ax = plt.subplots(figsize=(6.6, 3.5))
    ax.set_xlim(0, 100); ax.set_ylim(-4, 54); ax.axis("off")
    W, H = 21.5, 9.5

    def box(cx, cy, title, l1, l2, accent=False):
        ax.add_patch(FancyBboxPatch((cx - W / 2, cy - H / 2), W, H, boxstyle="round,pad=0.25,rounding_size=1.2",
                                    fc="#e8f0fb" if accent else "white", ec=BLUE if accent else DARK,
                                    lw=1.3 if accent else 0.8))
        ax.text(cx, cy + 2.2, title, ha="center", va="center", fontsize=8.6, weight="bold")
        ax.text(cx, cy - 0.6, l1, ha="center", va="center", fontsize=7.0, color="#333")
        ax.text(cx, cy - 3.0, l2, ha="center", va="center", fontsize=7.0, color="#333")

    def arrow(p, q, conn=None, color=DARK, ls="-", lw=0.8):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, lw=lw, color=color, ls=ls,
                                     shrinkA=0, shrinkB=0))

    def path(pts, color=DARK, ls="-", lw=0.8):
        """Polyline through pts with an arrowhead on the last segment."""
        for a, b in zip(pts[:-2], pts[1:-1]):
            ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, solid_capstyle="butt")
        arrow(pts[-2], pts[-1], color=color, ls=ls, lw=lw)

    xs = [12, 37, 62, 87]; yT, yA, yB = 46, 28, 9
    box(xs[3], yT, "Calibration", "offline what-if", "CostAmortized only")
    box(xs[0], yA, "Query generator", "12 workload types", "2,000 seeded queries")
    box(xs[1], yA, "DB executor", "SQLite or PostgreSQL", "B-tree indexes")
    box(xs[2], yA, "Workload logger", "template counts", "per 50-query window")
    box(xs[3], yA, "Adaptation policy", "5 policies + APSC, Oracle", "decides next index", accent=True)
    box(xs[0], yB, "Results", "CSV per run/window", "statistics, tables")
    box(xs[1], yB, "Measurement", "perf_counter_ns", "EXPLAIN plan check")
    box(xs[2], yB, "Index manager", "DROP old index", "CREATE new index")
    for a, b in ((0, 1), (1, 2), (2, 3)):
        arrow((xs[a] + W / 2 + 0.3, yA), (xs[b] - W / 2 - 0.3, yA))
    arrow((xs[3], yT - H / 2 - 0.3), (xs[3], yA + H / 2 + 0.3))
    ax.text(xs[3] - 1.2, (yT + yA) / 2, "save, build, drop", ha="right", va="center", fontsize=7, color="#444")
    path([(xs[3], yA - H / 2 - 0.3), (xs[3], yB), (xs[2] + W / 2 + 0.3, yB)])
    ax.text(xs[3] - 1.2, (yA + yB) / 2 + 2, "next index", ha="right", va="center", fontsize=7, color="#444")
    path([(xs[2] - 6, yB + H / 2 + 0.3), (xs[2] - 6, (yA + yB) / 2), (xs[1] + 6, (yA + yB) / 2),
          (xs[1] + 6, yA - H / 2 - 0.3)])
    ax.text(xs[2] - 4.6, (yA + yB) / 2 - 1.5, "CREATE /\nDROP INDEX", ha="left", va="center",
            fontsize=6.6, color="#444", linespacing=1.0)
    arrow((xs[1] - 5, yA - H / 2 - 0.3), (xs[1] - 5, yB + H / 2 + 0.3))
    ax.text(xs[1] - 6, (yA + yB) / 2, "latency,\nplans", ha="right", va="center", fontsize=7, color="#444")
    arrow((xs[1] - W / 2 - 0.3, yB), (xs[0] + W / 2 + 0.3, yB))
    # online feedback (CostAmortizedOnline)
    path([(xs[1], yB - H / 2 - 0.3), (xs[1], yB - H / 2 - 3.2), (xs[3] + 4, yB - H / 2 - 3.2),
          (xs[3] + 4, yA - H / 2 - 0.3)], color=BLUE, ls=(0, (3, 2)), lw=0.7)
    ax.text(xs[2], yB - H / 2 - 5.2, "measured costs fed back (online-cost policies: WFA, APSC)", ha="center", fontsize=6.8,
            color=BLUE)
    save(fig, "fig1_architecture")


def fig2():
    r = pd.read_csv(RES / "runs_main.csv")
    m = r.groupby(["workload", "method"]).cumulative_ms.mean().unstack()
    pct = 100 * (m.div(m[O], axis=0) - 1)
    wls = ["stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_chained", "noisy_drift_chained"]
    meths = [("Fixed", GREY, "Fixed"), (I, ORANGE, "Immediate"), (C1, DARK, "CostAmortized (β = 1)"),
             (S, BLUE, "Sustained (k = 3, δ = 0.2)")]
    fig, ax = plt.subplots(figsize=(6.6, 3.2))
    x = np.arange(len(wls)); w = 0.2
    for i, (mm, c, lab) in enumerate(meths):
        v = pct.loc[wls, mm].values
        bars = ax.bar(x + (i - 1.5) * w, v, w, color=c, label=lab, edgecolor="white", lw=0.3)
        for b, val in zip(bars, v):
            ax.text(b.get_x() + b.get_width() / 2, max(val, 0) + 1.2, f"{val:.0f}", ha="center", va="bottom",
                    fontsize=6.2, color="#222", rotation=90)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(x, [w_.replace("_", "\n") for w_ in wls])
    ax.set_ylabel("Cumulative cost above Regime Oracle (%)")
    ax.set_ylim(-8, 105)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.13), frameon=False)
    ax.grid(axis="y", lw=0.3, color="#ddd"); ax.set_axisbelow(True)
    save(fig, "fig2_cost_vs_oracle")


def fig3():
    g = pd.read_csv(RES / "grid_burstlen.csv")
    g = g[g.delta == 0.2].groupby(["workload", "k"]).pct_above_hindsight.mean().reset_index()
    g["L"] = g.workload.str[-1].astype(int)
    ks = sorted(g.k.unique()); pos = {k: i for i, k in enumerate(ks)}
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    for L in range(1, 6):
        d = g[g.L == L].sort_values("k")
        ax.plot([pos[k] for k in d.k], d.pct_above_hindsight, marker="o", ms=3.5, lw=1.4,
                color=BLUE, alpha=0.3 + 0.17 * (L - 1), label=f"bursts of L = {L}")
        kk = d[d.k == L]
        if len(kk):
            ax.scatter([pos[L]], kk.pct_above_hindsight, s=80, facecolors="none", edgecolors=RED, lw=1.2, zorder=5)
    ax.scatter([], [], s=60, facecolors="none", edgecolors=RED, lw=1.2, label="k = L")
    ax.set_xticks(range(len(ks)), [f"{k}" for k in ks])
    ax.set_xlabel("Persistence threshold k (windows); k = 1 is Immediate")
    ax.set_ylabel("Replay cost above hindsight optimum (%)")
    ax.set_ylim(0, 100); ax.grid(axis="y", lw=0.3, color="#ddd"); ax.set_axisbelow(True)
    ax.legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.2))
    save(fig, "fig3_burst_length")


def fig4():
    ra, rm = pd.read_csv(RES / "replay_ablation.csv"), pd.read_csv(RES / "replay_main.csv")
    F = pd.concat([ra, rm[rm.workload.isin(ra.workload.unique())]])
    o = F[F.method == O].groupby("workload").replay_ms.mean()
    g = F.groupby(["workload", "method"]).replay_ms.mean()
    pct = lambda w_, m_: 100 * (g[(w_, m_)] / o[w_] - 1)
    S_ = [("1", "Sustained: no persistence (k=1,d=0.2)"), ("2", "Sustained(k=2,d=0.2)"), ("3", S),
          ("4", "Sustained(k=4,d=0.2)"), ("6", "Sustained(k=6,d=0.2)")]
    C_ = [("0", "CostAmortized: no build cost (b=0)"), ("1", C1), ("4", "CostAmortized(b=4.0)"),
          ("8", "CostAmortized(b=8.0)"), ("16", "CostAmortized(b=16.0)")]
    wls = [("abrupt", DARK, "-"), ("noisy", GREY, ":"), ("noisy_drift", BLUE, "-"), ("noisy_drift_chained", BLUE, "--")]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9), sharey=True)
    for ax, lst, title, xl in ((axs[0], S_, "(a) Sustained, persistence k (δ = 0.2)", "k"),
                               (axs[1], C_, "(b) CostAmortized, β × build cost", "β")):
        for wl, c, ls in wls:
            ax.plot(range(len(lst)), [pct(wl, m_) for _, m_ in lst], marker="o", ms=3, lw=1.3, color=c, ls=ls,
                    alpha=0.6 if wl == "noisy_drift_chained" else 1, label=wl.replace("_", " "))
        ax.set_xticks(range(len(lst)), [f"{xl} = {lab}" for lab, _ in lst])
        ax.set_title(title, loc="left"); ax.grid(axis="y", lw=0.3, color="#ddd"); ax.set_axisbelow(True)
    axs[0].set_ylabel("Replay cost above Regime Oracle (%)")
    h, l = axs[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.legend(h, l, ncol=4, frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, -0.01))
    save(fig, "fig4_threshold_sweep")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4()
    print("figures written:", sorted(p.name for p in FIG.glob("fig*_*.png")))


# ----------------------------------------------------------------------------------------------
# Additional figures (diagrams and data graphs)
# ----------------------------------------------------------------------------------------------
TPL = {"dept": "#3b75af", "cgpa": "#e3a23b", "att": "#6aa84f"}
IDX = {"idx_dept": TPL["dept"], "idx_cgpa": TPL["cgpa"], "idx_att": TPL["att"], "none": "#ffffff"}
POL = [("Fixed", GREY, "Fixed (A)"), (I, ORANGE, "Immediate (B)"), (S, BLUE, "Sustained (C)"),
       (C1, DARK, "CostAmortized (D)"), (O, "#2e8b57", "Regime Oracle")]


def _box(ax, cx, cy, w, h, title, lines=(), fc="white", ec=DARK, lw=0.8, tsize=8.4, lsize=7.0):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.2,rounding_size=1.0",
                                fc=fc, ec=ec, lw=lw))
    n = len(lines)
    top = cy + (n * 2.3) / 2
    ax.text(cx, top, title, ha="center", va="center", fontsize=tsize, weight="bold")
    for k, l in enumerate(lines):
        ax.text(cx, top - 2.6 * (k + 1), l, ha="center", va="center", fontsize=lsize, color="#333")


def _arr(ax, p, q, color=DARK, lw=0.8, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, lw=lw, color=color, ls=ls,
                                 shrinkA=0, shrinkB=0))


def fig_pipeline():
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    ax.set_xlim(0, 100); ax.set_ylim(0, 46); ax.axis("off")
    _box(ax, 10, 34, 17, 15, "Inputs", ["seeded data", "12 workloads", "A–E + variants"])
    phases = [("main", 420), ("ablation", 500), ("size", 150), ("noise", 75), ("replication", 120),
              ("fairness", 280), ("burstlen", 300), ("apsc (held-out)", 770)]
    ax.add_patch(FancyBboxPatch((22, 4), 26, 40, boxstyle="round,pad=0.2,rounding_size=1.0", fc="#f4f7fc",
                                ec=BLUE, lw=1.0))
    ax.text(35, 41.2, "SQLite experiment phases", ha="center", fontsize=8.4, weight="bold")
    for k, (p, n) in enumerate(phases):
        y = 37.0 - k * 4.0
        ax.text(25, y, p, ha="left", va="center", fontsize=7.4)
        ax.text(45, y, f"{n} runs", ha="right", va="center", fontsize=7.4, color="#333")
    ax.text(35, 5.6, "2,615 runs in total", ha="center", fontsize=7.4, style="italic")
    _box(ax, 60, 34, 18, 15, "Raw results", ["per run, per window,", "per query (CSV)", "calibration (JSON)"])
    _box(ax, 60, 12, 18, 15, "Statistics", ["paired bootstrap CI", "Wilcoxon + Holm", "per contrast"])
    _box(ax, 85, 34, 20, 15, "Model estimates", ["calibrated replay", "hindsight DP", "k × δ grid"])
    _box(ax, 85, 12, 20, 15, "Paper", ["tables regenerated", "by verify_tables.py", "figures from CSV"],
         fc="#e8f0fb", ec=BLUE, lw=1.2)
    _arr(ax, (18.6, 34), (21.7, 34))
    _arr(ax, (48.3, 34), (50.8, 34))
    _arr(ax, (60, 26.3), (60, 19.7))
    _arr(ax, (69.2, 34), (74.8, 34))
    _arr(ax, (69.2, 12), (74.8, 12))
    _arr(ax, (85, 26.3), (85, 19.7))
    save(fig, "fig_pipeline")


def fig_state_machine():
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.set_xlim(0, 130); ax.set_ylim(0, 44); ax.axis("off")
    _box(ax, 14, 22, 24, 12, "Hold index X", ["streak s = 0", "no challenger"], fc="#e8f0fb", ec=BLUE, lw=1.2)
    _box(ax, 65, 22, 26, 12, "Challenger Y leads", ["streak s, 1 ≤ s < k", "index X kept"])
    _box(ax, 116, 22, 24, 12, "Switch to Y", ["DROP X, CREATE Y", "Y becomes X"], fc="#fdf1e6", ec=ORANGE, lw=1.2)
    _arr(ax, (26.6, 24.5), (51.6, 24.5))
    ax.text(39, 28.6, "Y dominant, margin ≥ δ", ha="center", fontsize=7.2)
    ax.text(39, 26.3, "s ← 1", ha="center", fontsize=7.2, color="#444")
    _arr(ax, (51.6, 19.5), (26.6, 19.5))
    ax.text(39, 16.4, "X dominant, margin < δ,", ha="center", fontsize=7.2)
    ax.text(39, 14.1, "or a different challenger: reset", ha="center", fontsize=7.2, color="#444")
    _arr(ax, (78.4, 22), (103.6, 22))
    ax.text(91, 24.4, "s = k", ha="center", fontsize=7.2)
    ax.add_patch(FancyArrowPatch((58, 28.4), (72, 28.4), arrowstyle="-|>", mutation_scale=9, lw=0.8, color=DARK,
                                 connectionstyle="arc3,rad=-1.1"))
    ax.text(65, 38.6, "Y still leads by ≥ δ: s ← s + 1", ha="center", fontsize=7.2)
    pts = [(116, 15.6), (116, 5), (14, 5), (14, 15.6)]
    for p_, q_ in zip(pts[:-2], pts[1:-1]):
        ax.plot([p_[0], q_[0]], [p_[1], q_[1]], color=DARK, lw=0.8)
    _arr(ax, pts[-2], pts[-1])
    ax.text(65, 6.6, "after the switch, the new index is held and the streak is reset", ha="center", fontsize=7.2,
            color="#444")
    save(fig, "fig_state_machine")


def fig_workloads():
    w = pd.read_csv(RES / "windows_main.csv")
    w = w[(w.seed == 0) & (w.method == O)]
    fig, axs = plt.subplots(1, 4, figsize=(6.8, 2.2), sharey=True)
    for ax, wl, title in zip(axs, ["abrupt", "gradual", "noisy", "noisy_drift"],
                             ["(a) abrupt", "(b) gradual", "(c) noisy", "(d) noisy drift"]):
        d = w[w.workload == wl].sort_values("window")
        x = d.window.values
        ys = [d[f"n_{t}"].values / 50 for t in ("dept", "cgpa", "att")]
        ax.stackplot(x, *ys, colors=[TPL["dept"], TPL["cgpa"], TPL["att"]], alpha=0.85, lw=0)
        for _, r in d[d.is_burst].iterrows():
            ax.axvspan(r.window - 0.5, r.window + 0.5, ymin=0.97, ymax=1.0, color="black", lw=0)
        if wl in ("abrupt", "noisy_drift", "gradual"):
            ax.axvline(19.5, color="black", lw=0.8, ls="--")
        ax.set_title(title, loc="left"); ax.set_xlim(0, 39); ax.set_ylim(0, 1.03)
        ax.set_xlabel("window")
    axs[0].set_ylabel("share of window")
    h = [plt.Rectangle((0, 0), 1, 1, color=TPL[t]) for t in TPL] + [plt.Line2D([], [], color="black", ls="--", lw=0.8),
                                                                  plt.Rectangle((0, 0), 1, 1, color="black")]
    fig.legend(h, ["dept", "cgpa", "att", "change point", "burst window"], ncol=5, frameon=False, fontsize=7.5,
               loc="lower center", bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, "fig_workloads")


def fig_decisions():
    w = pd.read_csv(RES / "windows_main.csv")
    w = w[(w.seed == 0) & (w.workload == "noisy_drift")]
    meths = POL
    fig, ax = plt.subplots(figsize=(6.8, 2.3))
    dom = w[w.method == O].sort_values("window")
    rows = [("Workload (dominant)", None)] + [(lab, m) for m, _, lab in meths]
    for k, (lab, m) in enumerate(rows):
        y = len(rows) - 1 - k
        if m is None:
            for _, r in dom.iterrows():
                t = max(("dept", "cgpa", "att"), key=lambda t_: r[f"n_{t_}"])
                ax.add_patch(plt.Rectangle((r.window, y + 0.15), 1, 0.7, color=TPL[t], lw=0))
                if r.is_burst:
                    ax.plot([r.window + 0.15, r.window + 0.85], [y + 0.92, y + 0.92], color="black", lw=1.6)
        else:
            d = w[w.method == m].sort_values("window")
            for _, r in d.iterrows():
                ax.add_patch(plt.Rectangle((r.window, y + 0.15), 1, 0.7, fc=IDX[r.index_in_effect],
                                           ec="#cccccc" if r.index_in_effect == "none" else "white", lw=0.4))
            churn = int(((d.index_in_effect != d.index_in_effect.shift()) & d.index_in_effect.shift().notna()).sum())
            ax.text(40.6, y + 0.5, f"{churn} index change{'s' if churn != 1 else ''}", va="center", fontsize=7)
        ax.text(-0.6, y + 0.5, lab, ha="right", va="center", fontsize=7.6)
    ax.axvline(20, color="black", lw=0.8, ls="--")
    ax.set_xlim(0, 40); ax.set_ylim(0, len(rows)); ax.set_yticks([])
    ax.set_xlabel("window (seed 0; black bars mark burst windows; dashed line = change point)")
    for s_ in ("left", "top", "right"):
        ax.spines[s_].set_visible(False)
    h = [plt.Rectangle((0, 0), 1, 1, color=TPL[t]) for t in TPL] + [plt.Rectangle((0, 0), 1, 1, fc="white", ec="#aaa")]
    ax.legend(h, ["dept / idx_dept", "cgpa / idx_cgpa", "att / idx_att", "no index"], ncol=4, frameon=False,
              fontsize=7, loc="lower center", bbox_to_anchor=(0.45, -0.5))
    save(fig, "fig_decisions")


def fig_window_latency():
    w = pd.read_csv(RES / "windows_main.csv")
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.5), sharey=True)
    for ax, wl, title in zip(axs, ["abrupt", "noisy_drift"], ["(a) abrupt", "(b) noisy drift"]):
        for m, c, lab in POL:
            d = w[(w.workload == wl) & (w.method == m)]
            d = d.assign(total=d.query_ms + d.build_ms + d.drop_ms).groupby("window").total.mean()
            ax.plot(d.index, d.values, color=c, lw=1.1, label=lab, ls="--" if m == O else "-")
        ax.axvline(19.5, color="black", lw=0.7, ls=":")
        ax.set_title(title, loc="left"); ax.set_xlabel("window"); ax.grid(axis="y", lw=0.3, color="#ddd")
        ax.set_xlim(1, 39); ax.set_ylim(0, 320)
    axs[0].set_ylabel("query + rebuild time per window (ms)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, ncol=5, frameon=False, fontsize=7.3, loc="lower center", bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    save(fig, "fig_window_latency")


def fig_calibration():
    import glob, json
    c = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(RES / "calibration_n100000_s[0-9].json")))]
    ins = pd.read_csv(RES / "insert_overhead.csv")
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 2.3))
    tpls = ["dept", "cgpa", "att"]; x = np.arange(3)
    scan = [np.mean([v["scan_ms"][t] for v in c]) for t in tpls]
    idx = [np.mean([v["idx_ms"][t] for v in c]) for t in tpls]
    axs[0].bar(x - 0.18, scan, 0.36, color=GREY, label="full scan")
    axs[0].bar(x + 0.18, idx, 0.36, color=BLUE, label="indexed")
    axs[0].set_xticks(x, tpls); axs[0].set_ylabel("ms per query"); axs[0].set_ylim(0, 7.2)
    axs[0].legend(frameon=False, fontsize=7, ncol=2, loc="upper center")
    axs[0].set_title("(a) query latency", loc="left")
    build = [np.mean([v["build_ms"][t] for v in c]) for t in tpls]
    drop = np.mean([v["drop_ms"] for v in c])
    axs[1].bar(x, build, 0.5, color=[TPL[t] for t in tpls])
    axs[1].axhline(drop, color="black", lw=0.8, ls="--"); axs[1].text(2.3, drop + 2, "drop", fontsize=7, ha="right")
    for xi, v in zip(x, build):
        axs[1].text(xi, v + 1.5, f"{v:.0f}", ha="center", fontsize=7)
    axs[1].set_xticks(x, [f"idx_{t}" for t in tpls], fontsize=7); axs[1].set_ylabel("ms")
    axs[1].set_title("(b) index build", loc="left")
    g = ins.groupby("n_indexes")[["insert_ms", "update_ms"]].median()
    axs[2].plot(g.index, g.insert_ms, marker="o", ms=3.5, color=BLUE, label="insert 5,000 rows")
    axs[2].plot(g.index, g.update_ms, marker="s", ms=3.5, color=ORANGE, label="update 2,000 rows")
    axs[2].set_xticks([0, 1, 2, 3]); axs[2].set_xlabel("secondary indexes"); axs[2].set_ylabel("ms")
    axs[2].legend(frameon=False, fontsize=7); axs[2].set_title("(c) write overhead", loc="left")
    for a in axs:
        a.grid(axis="y", lw=0.3, color="#ddd"); a.set_axisbelow(True)
    fig.tight_layout()
    save(fig, "fig_calibration")


def fig_churn():
    r = pd.read_csv(RES / "runs_main.csv")
    wls = ["stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_chained", "noisy_drift_chained"]
    g = r.groupby(["workload", "method"]).churn.mean().unstack()
    fig, ax = plt.subplots(figsize=(6.6, 2.4))
    x = np.arange(len(wls)); w_ = 0.2
    for k, (m, c, lab) in enumerate([(I, ORANGE, "Immediate"), (C1, DARK, "CostAmortized"), (S, BLUE, "Sustained"),
                                     (O, "#2e8b57", "Regime Oracle")]):
        v = g.loc[wls, m].values
        ax.bar(x + (k - 1.5) * w_, v, w_, color=c, label=lab)
    ax.set_xticks(x, [s_.replace("_", "\n") for s_ in wls]); ax.set_ylabel("CREATE + DROP per run")
    ax.legend(ncol=4, frameon=False, fontsize=7.5, loc="upper left")
    ax.grid(axis="y", lw=0.3, color="#ddd"); ax.set_axisbelow(True); ax.set_ylim(0, 40)
    save(fig, "fig_churn")


def fig_replication():
    r = pd.read_csv(RES / "runs_replication.csv")
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.6), sharey=True)
    for ax, wl, title in zip(axs, ["noisy", "noisy_drift"], ["(a) noisy", "(b) noisy drift"]):
        a = r[(r.workload == wl) & (r.method == I)].set_index("seed").cumulative_ms / 1000
        b = r[(r.workload == wl) & (r.method == S)].set_index("seed").cumulative_ms / 1000
        for sd in a.index:
            ax.plot([0, 1], [a[sd], b[sd]], color=BLUE if b[sd] < a[sd] else RED, lw=0.8, alpha=0.6, marker="o", ms=2.5)
        ax.plot([0, 1], [a.mean(), b.mean()], color="black", lw=2.0, marker="o", ms=4)
        ax.set_xticks([0, 1], ["Immediate", "Sustained"]); ax.set_xlim(-0.3, 1.3)
        ax.set_title(f"{title}: {int((b < a).sum())}/20 seeds cheaper", loc="left")
        ax.grid(axis="y", lw=0.3, color="#ddd")
    axs[0].set_ylabel("cumulative cost (s)")
    save(fig, "fig_replication")


def fig_robustness():
    import analysis as A
    m = pd.read_csv(RES / "runs_main.csv")
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.5), sharey=True)
    sz = pd.read_csv(RES / "runs_size.csv")
    ref = m[m.seed.isin(sz.seed.unique()) & m.method.isin(sz.method.unique()) & m.workload.isin(sz.workload.unique())]
    d = pd.concat([sz, ref])
    for wl, c, mk in (("abrupt", DARK, "s"), ("noisy", GREY, "o"), ("noisy_drift", BLUE, "D")):
        rows = [(n, A.paired(g, S, I).iloc[0]) for n, g in d[d.workload == wl].groupby("n_rows")]
        xs = [n / 1000 for n, _ in rows]; ys = [p.mean_pct_diff for _, p in rows]
        lo = [p.mean_pct_diff - p.ci_lo for _, p in rows]; hi = [p.ci_hi - p.mean_pct_diff for _, p in rows]
        axs[0].errorbar(xs, ys, yerr=[lo, hi], color=c, marker=mk, ms=4, lw=1.1, capsize=2.5, label=wl.replace("_", " "))
    axs[0].set_xticks([10, 50, 100], ["10k", "50k", "100k"]); axs[0].set_xlabel("table rows")
    axs[0].set_title("(a) table size", loc="left")
    nz = pd.read_csv(RES / "runs_noise.csv")
    ref = m[(m.workload == "noisy_drift") & m.seed.isin(nz.seed.unique()) & m.method.isin(nz.method.unique())]
    d = pd.concat([nz, ref])
    rows = [(bp, A.paired(g, S, I).iloc[0]) for bp, g in d.groupby("burst_prob")]
    axs[1].errorbar([b for b, _ in rows], [p.mean_pct_diff for _, p in rows],
                    yerr=[[p.mean_pct_diff - p.ci_lo for _, p in rows], [p.ci_hi - p.mean_pct_diff for _, p in rows]],
                    color=BLUE, marker="D", ms=4, lw=1.1, capsize=2.5, label="noisy drift")
    axs[1].set_xlabel("burst start probability"); axs[1].set_title("(b) burst frequency", loc="left")
    for a in axs:
        a.axhline(0, color="black", lw=0.6); a.grid(axis="y", lw=0.3, color="#ddd")
    axs[0].set_ylabel("Sustained vs Immediate (%)\n(paired mean, 95% CI)")
    h, l = axs[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.legend(h, l, ncol=3, frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.3, -0.01))
    save(fig, "fig_robustness")


def fig_fairness():
    fr = pd.read_csv(RES / "runs_fairness.csv")
    o = fr[fr.method == O].groupby("workload").cumulative_ms.mean()
    g = fr.groupby(["workload", "method"]).cumulative_ms.mean()
    meths = [(I, ORANGE, "Immediate"), (S, BLUE, "Sustained"), (C1, DARK, "CostAm. β=1"),
             ("CostAmortizedOnline(b=1.0)", "#7f7f7f", "CostAm.Online β=1"),
             ("CostAmortized(b=8.0)", "#8c564b", "CostAm. β=8"), ("CostAmortizedOnline(b=8.0)", "#c49c94", "CostAm.Online β=8")]
    wls = ["abrupt", "gradual", "noisy", "noisy_drift"]
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.7), gridspec_kw={"width_ratios": [1.15, 1]})
    x = np.arange(len(wls)); w_ = 0.13
    for k, (m, c, lab) in enumerate(meths):
        v = [100 * (g[(wl, m)] / o[wl] - 1) for wl in wls]
        axs[0].bar(x + (k - 2.5) * w_, v, w_, color=c, label=lab)
    axs[0].axhline(0, color="black", lw=0.6)
    axs[0].set_xticks(x, [s_.replace("_", " ") for s_ in wls]); axs[0].set_ylabel("above Regime Oracle (%)")
    axs[0].set_title("(a) matched information (measured)", loc="left")
    axs[0].legend(ncol=2, frameon=False, fontsize=6.4, loc="upper left")
    axs[0].set_ylim(-5, 56)
    rp, h = pd.read_csv(RES / "replay_main.csv"), pd.read_csv(RES / "hindsight_main.csv")
    d = rp.merge(h, on=["n_rows", "workload", "seed"]); d["pct"] = 100 * (d.replay_ms / d.hindsight_ms - 1)
    p = d.pivot_table(index="workload", columns="method", values="pct")
    wl2 = ["abrupt", "gradual", "noisy", "noisy_drift"]
    for k, (m, c, lab) in enumerate([(I, ORANGE, "Immediate"), (S, BLUE, "Sustained"), (O, "#2e8b57", "Regime Oracle")]):
        axs[1].bar(np.arange(4) + (k - 1) * 0.25, p.loc[wl2, m], 0.25, color=c, label=lab)
    axs[1].set_xticks(np.arange(4), [s_.replace("_", " ") for s_ in wl2])
    axs[1].set_ylabel("above hindsight optimum (%)"); axs[1].set_title("(b) gap to hindsight optimum (model)", loc="left")
    axs[1].legend(frameon=False, fontsize=6.8, loc="upper left")
    for a in axs:
        a.grid(axis="y", lw=0.3, color="#ddd"); a.set_axisbelow(True)
    fig.tight_layout()
    save(fig, "fig_fairness")


def fig_heatmap():
    g = pd.concat([pd.read_csv(RES / "grid_main.csv")])
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.7))
    vmax = g[g.workload.isin(["gradual", "noisy_drift"])].groupby(["workload", "k", "delta"]).pct_above_hindsight.mean().max()
    for ax, wl, title in zip(axs, ["gradual", "noisy_drift"], ["(a) gradual", "(b) noisy drift"]):
        p = g[g.workload == wl].groupby(["k", "delta"]).pct_above_hindsight.mean().unstack()
        im = ax.imshow(p.values, cmap="Blues", aspect="auto", vmin=0, vmax=vmax)
        for (i_, j_), v in np.ndenumerate(p.values):
            ax.text(j_, i_, f"{v:.0f}", ha="center", va="center", fontsize=6.6,
                    color="white" if v > 0.55 * vmax else "black")
        ax.set_xticks(range(p.shape[1]), [f"{d:.1f}" for d in p.columns]); ax.set_yticks(range(p.shape[0]), p.index)
        ax.set_xlabel("margin δ"); ax.set_title(title, loc="left")
        for s_ in ax.spines.values():
            s_.set_visible(False)
    axs[0].set_ylabel("persistence k")
    cb = fig.colorbar(im, ax=axs, fraction=0.03, pad=0.02); cb.set_label("% above hindsight optimum", fontsize=7.5)
    cb.ax.tick_params(labelsize=7)
    save(fig, "fig_heatmap")


def all_extra():
    fig_pipeline(); fig_state_machine(); fig_workloads(); fig_decisions(); fig_window_latency(); fig_calibration()
    fig_churn(); fig_replication(); fig_robustness(); fig_fairness(); fig_heatmap()


if __name__ == "__main__":
    all_extra()
    print("extra figures written")


# ----------------------------------------------------------------------------------------------
# APSC figures (held-out phase, seeds 200-209)
# ----------------------------------------------------------------------------------------------
APSC_M = [(I, ORANGE, "Immediate"), (S, GREY, "Sustained (k=3)"), (C1, DARK, "CostAmortized β=1"),
          ("CostAmortized(b=8.0)", "#8c564b", "CostAmortized β=8"), ("APSC: no cost model", "#9ecae1", "APSC, no cost model"),
          ("APSC", BLUE, "APSC (proposed)")]
APSC_WL = ["stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_drift_chained",
           "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3", "noisy_drift_L4", "noisy_drift_L5"]
WL_LABEL = {"stable": "stable", "abrupt": "abrupt", "gradual": "gradual", "noisy": "noisy", "noisy_drift": "noisy drift",
            "noisy_drift_chained": "chained", "noisy_drift_L1": "L = 1", "noisy_drift_L2": "L = 2",
            "noisy_drift_L3": "L = 3", "noisy_drift_L4": "L = 4", "noisy_drift_L5": "L = 5"}


def fig_apsc_heat():
    g = pd.read_csv(RES / "apsc_summary.csv")
    p = g.pivot(index="method", columns="workload", values="pct_above_best").reindex([m for m, _, _ in APSC_M])[APSC_WL]
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    im = ax.imshow(p.values, cmap="Oranges", aspect="auto", vmin=0, vmax=max(40, np.nanmax(p.values)))
    for (i_, j_), v in np.ndenumerate(p.values):
        ax.text(j_, i_, f"{v:.0f}", ha="center", va="center", fontsize=7,
                color="white" if v > 0.6 * max(40, np.nanmax(p.values)) else "black",
                weight="bold" if p.index[i_] == "APSC" else "normal")
    ax.set_xticks(range(len(APSC_WL)), [WL_LABEL[w] for w in APSC_WL], fontsize=7.2)
    ax.set_yticks(range(len(APSC_M)), [lab for _, _, lab in APSC_M], fontsize=7.6)
    ax.axvline(5.5, color="white", lw=2)
    ax.text(2.5, -0.85, "main workloads", ha="center", fontsize=7.2)
    ax.text(8.5, -0.85, "noisy drift, bursts of exactly L windows", ha="center", fontsize=7.2)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.set_label("% above best", fontsize=7)
    cb.ax.tick_params(labelsize=6.5)
    save(fig, "fig_apsc_heat")


def fig_apsc_burst():
    g = pd.read_csv(RES / "apsc_summary.csv")
    Ls = [f"noisy_drift_L{L}" for L in range(1, 6)]
    fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.5))
    for m, c, lab in APSC_M:
        d = g[g.method == m].set_index("workload").reindex(Ls)
        kw = dict(color=c, lw=2.2 if m == "APSC" else 1.1, marker="o", ms=3.5 if m == "APSC" else 2.5, label=lab,
                  ls="--" if m == "APSC: no cost model" else "-")
        axs[0].plot(range(1, 6), d.pct_above_oracle, **kw)
        axs[1].plot(range(1, 6), d.churn, **kw)
        axs[2].plot(range(1, 6), d.delay, **kw)
    for a, t, yl in zip(axs, ["(a) cumulative cost", "(b) index churn", "(c) adaptation delay"],
                        ["% above Regime Oracle", "CREATE + DROP per run", "windows after change point"]):
        a.set_title(t, loc="left"); a.set_xlabel("burst length L (windows)"); a.set_ylabel(yl)
        a.set_xticks(range(1, 6)); a.grid(axis="y", lw=0.3, color="#ddd"); a.set_axisbelow(True)
    axs[0].axhline(0, color="black", lw=0.6)
    h, l = axs[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.legend(h, l, ncol=3, frameon=False, fontsize=7.2, loc="lower center", bbox_to_anchor=(0.5, -0.01))
    save(fig, "fig_apsc_burst")


def fig_apsc_k():
    kt = pd.read_csv(RES / "apsc_k_trace.csv")
    fig, ax = plt.subplots(figsize=(6.4, 2.3))
    for L in range(1, 6):
        d = kt[kt.workload == f"noisy_drift_L{L}"]
        ax.plot(d.window, d["mean"], color=BLUE, alpha=0.3 + 0.17 * (L - 1), lw=1.5, label=f"bursts of L = {L}")
    d = kt[kt.workload == "abrupt"]
    ax.plot(d.window, d["mean"], color="black", lw=1.0, ls=":", label="abrupt (no bursts)")
    ax.axvline(19.5, color="black", lw=0.6, ls="--")
    ax.set_xlabel("window"); ax.set_ylabel("threshold k chosen\n(mean of 10 seeds)")
    ax.set_ylim(0.8, 4.2); ax.set_xlim(0, 39); ax.grid(axis="y", lw=0.3, color="#ddd")
    ax.legend(ncol=3, frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, 1.28))
    save(fig, "fig_apsc_k")


def apsc_figs():
    fig_apsc_heat(); fig_apsc_burst(); fig_apsc_k()
