"""Figures added in the revision.
    python revision_figures.py   ->  figures/fig_cost_regime.{png,pdf}, figures/fig_window_measured.{png,pdf}
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import paper_figures as F
from paper_figures import BLUE, ORANGE, GREY, DARK, RED

RES = F.RES
METH = [("Immediate", ORANGE, "Immediate", "-"), ("Sustained(k=3,d=0.2)", BLUE, "Sustained (k = 3)", "-"),
        ("CostAmortized(b=1)", DARK, "CostAmortized β = 1", "--"), ("WFA (WFIT core)", "#7a3e9d", "WFA", "--"),
        ("APSC", "#2e8b57", "APSC", "-"), ("Replay learner", RED, "Replay learner", ":")]


def fig_cost_regime():
    d = pd.read_csv(RES / "sim_ratio_summary.csv")
    raw = pd.read_csv(RES / "sim_ratio.csv")
    d = d[d.W == 50]
    raw = raw[(raw.W == 50) & (raw.workload == "noisy")]
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.5))
    for m, c, lab, ls in METH:
        ch = raw[raw.method == m].groupby("mult").churn.mean()
        axs[0].plot(ch.index, ch.values, color=c, ls=ls, marker="o", ms=2.5, lw=1.4, label=lab)
        for ax, fam in ((axs[1], "short"), (axs[2], "long")):
            g = d[(d.method == m) & (d.fam == fam)].sort_values("mult")
            ax.plot(g.mult, g.gap, color=c, ls=ls, marker="o", ms=2.5, lw=1.4)
    titles = ["(a) churn on noisy", "(b) cost, 1–2-window bursts", "(c) cost, 3–5-window bursts"]
    ylabs = ["CREATE + DROP per run", "% above hindsight optimum", "% above hindsight optimum"]
    for ax, t, yl in zip(axs, titles, ylabs):
        ax.set_xscale("log", base=2); ax.set_xticks([0.25, 1, 4, 16]); ax.set_xticklabels(["¼", "1", "4", "16"])
        ax.axvline(1, color="black", lw=0.6, ls=":")
        ax.set_title(t, loc="left"); ax.set_ylabel(yl); ax.set_xlabel("switch-cost multiplier")
        ax.grid(axis="y", lw=0.3, color="#ddd"); ax.set_axisbelow(True)
    axs[1].set_ylim(0, 160); axs[2].set_ylim(0, 160)
    h, l = axs[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(h, l, ncol=6, frameon=False, fontsize=7, loc="lower center", bbox_to_anchor=(0.5, -0.01))
    F.save(fig, "fig_cost_regime")


if __name__ == "__main__":
    fig_cost_regime()
