"""Analysis of the held-out APSC phase (seeds 200-209). Every value comes from results/runs_apsc.csv and
results/windows_apsc.csv. Writes results/apsc_summary.csv, results/apsc_paired.csv, results/apsc_predictions.md.

    python apsc_analysis.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A

RES = Path(__file__).resolve().parent / "results"
I, S, C1, C8, P, PN, O = ("Immediate", "Sustained(k=3,d=0.2)", "CostAmortized(b=1.0)", "CostAmortized(b=8.0)",
                          "APSC", "APSC: no cost model", "Oracle")
COMPETITORS = [I, S, C1, C8]
WL = ["stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_drift_chained",
      "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3", "noisy_drift_L4", "noisy_drift_L5"]
SHORT = ["noisy", "noisy_drift", "noisy_drift_L1", "noisy_drift_L2"]
LONG = ["noisy_drift_L3", "noisy_drift_L4", "noisy_drift_L5"]


def load():
    return pd.read_csv(RES / "runs_apsc.csv")


def summary(r):
    o = r[r.method == O].groupby("workload").cumulative_ms.mean()
    g = r.groupby(["workload", "method"]).agg(
        cost_s=("cumulative_ms", lambda x: x.mean() / 1000), sd_s=("cumulative_ms", lambda x: x.std() / 1000),
        churn=("churn", "mean"), spurious=("spurious_creates", "mean"),
        delay=("adaptation_delay_windows", "mean"), delay_min=("adaptation_delay_windows", "min"),
        delay_max=("adaptation_delay_windows", "max"), runs=("seed", "count")).reset_index()
    g["pct_above_oracle"] = 100 * (g.cost_s * 1000 / g.workload.map(o) - 1)
    # per workload: cost relative to the best non-oracle method (by mean)
    nono = g[g.method != O]
    best = nono.groupby("workload").cost_s.min()
    g["pct_above_best"] = 100 * (g.cost_s / g.workload.map(best) - 1)
    return g


def paired_all(r):
    rows = [A.paired(r, P, c) for c in COMPETITORS + [PN]]
    p = pd.concat(rows)
    p["p_holm"] = p.groupby("reference").wilcoxon_p.transform(lambda x: A.holm(x.fillna(1.0)))
    return p


def predictions(g, p):
    pc = lambda wl, ref: p[(p.workload == wl) & (p.reference == ref)].iloc[0]
    out = ["# APSC predictions: outcome (held-out seeds 200-209)\n"]
    # P1
    ok = []
    for wl in SHORT:
        a, b = pc(wl, S), pc(wl, I)
        ok.append(abs(a.mean_pct_diff) <= 5 and b.ci_hi < 0)
        out.append(f"- P1 {wl}: APSC vs Sustained {a.mean_pct_diff:+.1f}% [{a.ci_lo:.1f}, {a.ci_hi:.1f}]; "
                   f"vs Immediate {b.mean_pct_diff:+.1f}% [{b.ci_lo:.1f}, {b.ci_hi:.1f}]")
    out.append(f"  P1 holds on {sum(ok)}/{len(ok)} short-transient workloads.\n")
    ok = []
    for wl in LONG:
        a, b = pc(wl, I), pc(wl, S)
        ok.append(abs(a.mean_pct_diff) <= 5 and b.ci_hi < 0)
        out.append(f"- P2 {wl}: APSC vs Immediate {a.mean_pct_diff:+.1f}% [{a.ci_lo:.1f}, {a.ci_hi:.1f}]; "
                   f"vs Sustained {b.mean_pct_diff:+.1f}% [{b.ci_lo:.1f}, {b.ci_hi:.1f}]")
    out.append(f"  P2 holds on {sum(ok)}/{len(ok)} long-transient workloads.\n")
    worst = g[g.method != O].groupby("method").pct_above_best.max().sort_values()
    out.append("- P3 worst case over 11 workloads, % above the best non-oracle method:")
    for m, v in worst.items():
        out.append(f"  - {m}: {v:.1f}%")
    others = worst.drop([P, PN], errors="ignore")
    out.append(f"  P3 {'holds' if worst[P] < others.min() else 'does not hold'}.\n")
    for wl in ("abrupt", "gradual"):
        d = g[g.workload == wl].set_index("method")
        out.append(f"- P4 {wl}: delay APSC {d.loc[P, 'delay']:.1f}, Immediate {d.loc[I, 'delay']:.1f}, "
                   f"Sustained {d.loc[S, 'delay']:.1f}; cost APSC {d.loc[P, 'cost_s']:.2f} s, "
                   f"Immediate {d.loc[I, 'cost_s']:.2f} s, Sustained {d.loc[S, 'cost_s']:.2f} s")
    out.append("")
    for wl in SHORT + LONG:
        a = pc(wl, PN)
        out.append(f"- P5 {wl}: APSC vs APSC-no-cost {a.mean_pct_diff:+.1f}% [{a.ci_lo:.1f}, {a.ci_hi:.1f}]")
    return "\n".join(out)


def k_traces():
    w = pd.read_csv(RES / "windows_apsc.csv")
    w = w[w.method == P]
    return w.groupby(["workload", "window"]).apsc_k.agg(["mean", "min", "max"]).reset_index()


if __name__ == "__main__":
    r = load()
    print("runs:", len(r), r.groupby("workload").size().to_dict())
    g = summary(r); g.to_csv(RES / "apsc_summary.csv", index=False)
    p = paired_all(r); p.to_csv(RES / "apsc_paired.csv", index=False)
    txt = predictions(g, p); (RES / "apsc_predictions.md").write_text(txt)
    pd.set_option("display.width", 250)
    print(g.pivot(index="workload", columns="method", values="pct_above_oracle").reindex(WL).round(1).to_string())
    print(g.pivot(index="workload", columns="method", values="churn").reindex(WL).round(1).to_string())
    print(g.pivot(index="workload", columns="method", values="delay").reindex(WL).round(1).to_string())
    print(p[["workload", "reference", "mean_pct_diff", "ci_lo", "ci_hi", "wins", "wilcoxon_p", "p_holm"]].round(3).to_string(index=False))
    print(txt)
    kt = k_traces(); kt.to_csv(RES / "apsc_k_trace.csv", index=False)
    print(kt.groupby("workload")["mean"].agg(lambda x: x.iloc[-5:].mean()).round(2).to_dict())
