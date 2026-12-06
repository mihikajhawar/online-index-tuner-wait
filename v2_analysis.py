"""Analysis of the upgrade phases: SQLite `v2` (seeds 400-409) and PostgreSQL `pg` (seeds 300-309).

    python v2_analysis.py
Writes results/{v2,pg}_summary.csv, results/{v2,pg}_paired.csv, results/v2_predictions.md and figures/fig_engines.png.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A

HERE = Path(__file__).resolve().parent
RES, FIG = HERE / "results", HERE / "figures"
I, S, C1, C8, W, P, P2, O = ("Immediate", "Sustained(k=3,d=0.2)", "CostAmortized(b=1.0)", "CostAmortized(b=8.0)",
                             "WFA (WFIT core)", "APSC", "APSC-v2 (k0=3)", "Oracle")
FIXED = [I, S, C1, C8, W]
WL = ["stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3",
      "noisy_drift_L5"]
SHORT = ["noisy", "noisy_drift", "noisy_drift_L1", "noisy_drift_L2"]


def load(phase):
    return pd.read_csv(RES / f"runs_{phase}.csv")


def summary(r):
    o = r[r.method == O].groupby("workload").cumulative_ms.mean()
    g = r.groupby(["workload", "method"]).agg(
        cost_s=("cumulative_ms", lambda x: x.mean() / 1000), churn=("churn", "mean"),
        spurious=("spurious_creates", "mean"), delay=("adaptation_delay_windows", "mean"),
        delay_min=("adaptation_delay_windows", "min"), delay_max=("adaptation_delay_windows", "max"),
        runs=("seed", "count")).reset_index()
    g["pct_above_oracle"] = 100 * (g.cost_s * 1000 / g.workload.map(o) - 1)
    best = g[g.method != O].groupby("workload").cost_s.min()
    g["pct_above_best"] = 100 * (g.cost_s / g.workload.map(best) - 1)
    return g


def paired(r, refs_by_target):
    out = []
    for tgt, refs in refs_by_target.items():
        p = pd.concat([A.paired(r, tgt, c) for c in refs])
        p["target"] = tgt
        p["p_holm"] = p.groupby("reference").wilcoxon_p.transform(lambda x: A.holm(x.fillna(1.0)))
        out.append(p)
    return pd.concat(out)


def pc(p, tgt, wl, ref):
    return p[(p.target == tgt) & (p.workload == wl) & (p.reference == ref)].iloc[0]


def predictions(gv, pv, gp, pp):
    f = lambda r_: f"{r_.mean_pct_diff:+.1f}% [{r_.ci_lo:.1f}, {r_.ci_hi:.1f}], {int(r_.wins)}/10"
    out = ["# Upgrade phase: outcome of the predictions in v2_preregistration.md\n"]
    ok = []
    out.append("## Q1 (SQLite): APSC-v2 within 5% of Sustained on short transients; cheaper than APSC on noisy and L2")
    for wl in SHORT:
        a = pc(pv, P2, wl, S); ok.append(abs(a.mean_pct_diff) <= 5)
        out.append(f"- {wl}: v2 vs Sustained {f(a)}; v2 vs APSC {f(pc(pv, P2, wl, P))}")
    q1b = [pc(pv, P2, wl, P).mean_pct_diff < 0 for wl in ("noisy", "noisy_drift_L2")]
    out.append(f"  within 5% of Sustained on {sum(ok)}/4; cheaper than APSC on noisy and L2: {q1b}\n")
    out.append("## Q2 (SQLite): price of caution")
    d = gv.set_index(["workload", "method"])
    for wl in ("abrupt", "gradual", "noisy_drift_L3"):
        out.append(f"- {wl}: delay v2 {d.loc[(wl, P2), 'delay']:.1f}, APSC {d.loc[(wl, P), 'delay']:.1f}, "
                   f"Sustained {d.loc[(wl, S), 'delay']:.1f}; v2 vs APSC {f(pc(pv, P2, wl, P))}")
    out.append("")
    for name, g in (("SQLite", gv), ("PostgreSQL", gp)):
        worst = g[g.method != O].groupby("method").pct_above_best.max().sort_values()
        out.append(f"## Q3/Q5 worst case above the cheapest method, {name}")
        out += [f"- {m}: {v:.1f}%" for m, v in worst.items()]
        out.append("")
    out.append("## Q4: WFA churn relative to Immediate, and WFA vs Sustained")
    for name, g, p in (("SQLite", gv, pv), ("PostgreSQL", gp, pp)):
        d = g.set_index(["workload", "method"])
        for wl in ("noisy", "noisy_drift"):
            out.append(f"- {name} {wl}: churn WFA {d.loc[(wl, W), 'churn']:.1f} vs Immediate {d.loc[(wl, I), 'churn']:.1f}; "
                       f"WFA vs Sustained {f(pc(p, W, wl, S))}")
    out.append("\n## Q5 (PostgreSQL): Sustained vs Immediate")
    for wl in ("noisy", "noisy_drift", "noisy_drift_L1", "noisy_drift_L3", "noisy_drift_L5", "abrupt"):
        out.append(f"- {wl}: {f(pc(pp, S, wl, I))}")
    return "\n".join(out)


def calib_pg():
    c = [json.loads(p.read_text()) for p in sorted(RES.glob("pg_calibration_s3*.json"))]
    keys = ("scan_ms", "idx_ms", "build_ms", "save_ms")
    out = {k: {t: float(np.mean([x[k][t] for x in c])) for t in c[0][k]} for k in keys}
    out["drop_ms"] = float(np.mean([x["drop_ms"] for x in c]))
    out["n_seeds"] = len(c)
    return out


def fig_engines(gv, gp):
    import matplotlib
    matplotlib.use("Agg")
    import paper_figures as F
    import matplotlib.pyplot as plt
    meths = [(I, F.ORANGE, "Immediate"), (S, F.BLUE, "Sustained (k = 3)"), (W, "#7a3e9d", "WFA (WFIT core)"),
             (P, "#2e8b57", "APSC"), (P2, "#8fbc8f", "APSC-v2")]
    wls = ["abrupt", "noisy", "noisy_drift", "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3", "noisy_drift_L5"]
    lab = ["abrupt", "noisy", "noisy\ndrift", "L = 1", "L = 2", "L = 3", "L = 5"]
    fig, axs = plt.subplots(2, 1, figsize=(6.8, 4.4), sharex=True)
    for ax, g, title in ((axs[0], gv, "(a) SQLite 3.45, seeds 400–409"), (axs[1], gp, "(b) PostgreSQL 16, seeds 300–309")):
        p = g.pivot(index="workload", columns="method", values="pct_above_oracle")
        x = np.arange(len(wls)); w = 0.16
        for k, (m, c, l) in enumerate(meths):
            ax.bar(x + (k - 2) * w, p.loc[wls, m].values, w, color=c, label=l, edgecolor="white", lw=0.3)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_ylabel("% above Regime Oracle"); ax.set_title(title, loc="left")
        ax.grid(axis="y", lw=0.3, color="#ddd"); ax.set_axisbelow(True)
    axs[1].set_xticks(np.arange(len(wls)), lab)
    h, l = axs[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.legend(h, l, ncol=5, frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, -0.01))
    F.save(fig, "fig_engines")


if __name__ == "__main__":
    refs = {P2: [I, S, C1, C8, W, P], W: [I, S], P: [I, S, C1, C8, W], S: [I]}
    out = {}
    for ph in ("v2", "pg"):
        r = load(ph)
        print(ph, "runs:", len(r), r.groupby("workload").size().to_dict())
        g = summary(r); g.to_csv(RES / f"{ph}_summary.csv", index=False)
        p = paired(r, refs); p.to_csv(RES / f"{ph}_paired.csv", index=False)
        out[ph] = (g, p)
        pd.set_option("display.width", 250)
        for v in ("pct_above_oracle", "pct_above_best", "churn", "delay"):
            print(ph, v); print(g.pivot(index="workload", columns="method", values=v).reindex(WL).round(1).to_string())
    txt = predictions(*out["v2"], *out["pg"])
    (RES / "v2_predictions.md").write_text(txt); print(txt)
    cal = calib_pg(); (RES / "pg_calibration_summary.json").write_text(json.dumps(cal, indent=1)); print(cal)
    fig_engines(out["v2"][0], out["pg"][0])
