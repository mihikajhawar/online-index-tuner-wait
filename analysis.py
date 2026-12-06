"""Turn results/*.csv into summary tables (results/summary_*.csv), paired statistics and figures.

Usage: python analysis.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
RES, FIG = HERE / "results", HERE / "figures"
FIG.mkdir(exist_ok=True)
WL_ORDER = ["stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_chained", "noisy_drift_chained"]
MAIN = ["NoIndex", "Fixed", "Immediate", "Sustained(k=3,d=0.2)", "CostAmortized(b=1.0)", "Oracle"]
rng = np.random.default_rng(0)


def boot_ci(x, n=10_000, alpha=0.05):
    """Percentile bootstrap CI of the mean. A fresh generator with a fixed seed per call makes every
    interval reproducible regardless of the order in which comparisons are computed."""
    x = np.asarray(x, float)
    if len(x) < 2:
        return (np.nan, np.nan)
    m = np.random.default_rng(0).choice(x, size=(n, len(x)), replace=True).mean(axis=1)
    return tuple(np.percentile(m, [100 * alpha / 2, 100 * (1 - alpha / 2)]))


def summarise(df, group=("workload", "method")):
    rows = []
    for key, g in df.groupby(list(group), sort=False):
        c = g.cumulative_ms / 1000
        lo, hi = boot_ci(c)
        rows.append({**dict(zip(group, key)), "runs": len(g),
                     "cum_s_mean": c.mean(), "cum_s_sd": c.std(ddof=1), "cum_s_median": c.median(),
                     "cum_s_iqr": c.quantile(.75) - c.quantile(.25), "cum_s_ci_lo": lo, "cum_s_ci_hi": hi,
                     "query_s_mean": g.total_query_ms.mean() / 1000,
                     "reconfig_ms_mean": (g.build_ms + g.drop_ms).mean(),
                     "creates_mean": g.creates.mean(), "churn_mean": g.churn.mean(),
                     "spurious_mean": g.spurious_creates.mean(),
                     "delay_mean": g.adaptation_delay_windows.mean(),
                     "delay_min": g.adaptation_delay_windows.min(), "delay_max": g.adaptation_delay_windows.max(),
                     "served_mean": g.served_fraction.mean(),
                     "median_lat_ms": g.median_latency_ms.mean(), "p95_lat_ms": g.p95_latency_ms.mean(),
                     "policy_ms_mean": g.policy_ms.mean()})
    return pd.DataFrame(rows)


def paired(df, a, b, metric="cumulative_ms"):
    """Paired comparison of method a against reference b per workload (same seeds)."""
    out = []
    for wl, g in df.groupby("workload", sort=False):
        x = g[g.method == a].set_index("seed")[metric]
        y = g[g.method == b].set_index("seed")[metric]
        s = x.index.intersection(y.index)
        if len(s) == 0:
            continue
        x, y = x.loc[s], y.loc[s]
        pct = 100 * (x - y) / y
        lo, hi = boot_ci(pct)
        try:
            p = stats.wilcoxon(x, y).pvalue if (x != y).any() else 1.0
        except ValueError:
            p = np.nan
        out.append({"workload": wl, "method": a, "reference": b, "n_pairs": len(s),
                    "mean_pct_diff": pct.mean(), "ci_lo": lo, "ci_hi": hi, "wilcoxon_p": p,
                    "wins": int((x < y).sum())})
    return pd.DataFrame(out)


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def main():
    main_df = pd.read_csv(RES / "runs_main.csv")
    s = summarise(main_df)
    s["workload"] = pd.Categorical(s.workload, WL_ORDER)
    s["method"] = pd.Categorical(s.method, MAIN)
    s = s.sort_values(["workload", "method"])
    s.to_csv(RES / "summary_main.csv", index=False)

    comps = pd.concat([paired(main_df, "Sustained(k=3,d=0.2)", "Immediate"),
                       paired(main_df, "CostAmortized(b=1.0)", "Immediate"),
                       paired(main_df, "Sustained(k=3,d=0.2)", "CostAmortized(b=1.0)"),
                       paired(main_df, "Sustained(k=3,d=0.2)", "Fixed"),
                       paired(main_df, "Immediate", "Fixed")])
    # Holm correction within each contrast (one family = one method pair across the 7 workloads);
    # the pre-stated hypotheses H1/H2 concern Sustained vs Immediate.
    comps["p_holm"] = comps.groupby(["method", "reference"]).wilcoxon_p.transform(lambda p: holm(p.fillna(1.0)))
    comps["p_holm_all35"] = holm(comps.wilcoxon_p.fillna(1.0))
    comps.to_csv(RES / "paired_main.csv", index=False)

    out = {"main": s, "paired": comps}
    if (RES / "runs_ablation.csv").exists():
        ab = pd.read_csv(RES / "runs_ablation.csv")
        base = main_df[main_df.method.isin(["Immediate", "Sustained(k=3,d=0.2)", "CostAmortized(b=1.0)", "Oracle"])]
        full = pd.concat([ab, base])
        sa = summarise(full)
        sa.to_csv(RES / "summary_ablation.csv", index=False)
        pa = pd.concat([paired(full, m, "Sustained(k=3,d=0.2)") for m in full.method.unique()
                        if m != "Sustained(k=3,d=0.2)"])
        pa["p_holm"] = holm(pa.wilcoxon_p.fillna(1.0))
        pa.to_csv(RES / "paired_ablation.csv", index=False)
        out["ablation"] = sa
    if (RES / "runs_replication.csv").exists():
        rep = pd.read_csv(RES / "runs_replication.csv")
        sr = summarise(rep)
        sr.to_csv(RES / "summary_replication.csv", index=False)
        pr = pd.concat([paired(rep, "Sustained(k=3,d=0.2)", "Immediate"),
                        paired(rep, "Sustained(k=3,d=0.2)", "Fixed"),
                        paired(rep, "CostAmortized(b=1.0)", "Immediate")])
        pr["p_holm"] = holm(pr.wilcoxon_p.fillna(1.0))
        pr.to_csv(RES / "paired_replication.csv", index=False)
        out["replication"] = sr
        out["paired_replication"] = pr
    for ph in ("size", "noise"):
        f = RES / f"runs_{ph}.csv"
        if f.exists():
            d = pd.read_csv(f)
            if ph == "size":
                d = pd.concat([d, main_df[main_df.workload.isin(d.workload.unique()) &
                                          main_df.method.isin(d.method.unique()) &
                                          main_df.seed.isin(d.seed.unique())]])
                ss = summarise(d, ("n_rows", "workload", "method"))
            else:
                d = pd.concat([d, main_df[(main_df.workload == "noisy_drift") &
                                          main_df.method.isin(d.method.unique()) &
                                          main_df.seed.isin(d.seed.unique())]])
                ss = summarise(d, ("burst_prob", "workload", "method"))
            ss.to_csv(RES / f"summary_{ph}.csv", index=False)
            out[ph] = ss
    if (RES / "insert_overhead.csv").exists():
        ins = pd.read_csv(RES / "insert_overhead.csv")
        si = ins.groupby(["n_indexes", "indexes"]).agg(insert_ms_median=("insert_ms", "median"),
                                                      insert_ms_sd=("insert_ms", "std"),
                                                      us_per_row=("insert_us_per_row", "median"),
                                                      update_ms_median=("update_ms", "median")).reset_index()
        si.to_csv(RES / "summary_insert.csv", index=False)
        out["insert"] = si

    figures(main_df, out)
    pd.set_option("display.width", 220, "display.max_columns", 30)
    for k, v in out.items():
        print(f"\n=== {k} ===")
        print(v.round(3).to_string(index=False))


def figures(main_df, out):
    s = out["main"]
    # Fig A: cumulative cost by workload and method
    fig, ax = plt.subplots(figsize=(10, 4))
    meths = [m for m in MAIN if m != "NoIndex"]
    w = 0.16
    for i, m in enumerate(meths):
        d = s[s.method == m].set_index("workload").reindex(WL_ORDER)
        ax.bar(np.arange(len(WL_ORDER)) + (i - 2) * w, d.cum_s_mean, w,
               yerr=[d.cum_s_mean - d.cum_s_ci_lo, d.cum_s_ci_hi - d.cum_s_mean], label=m, capsize=2)
    ax.set_xticks(range(len(WL_ORDER)), [x.replace("_", "\n") for x in WL_ORDER], fontsize=7)
    ax.set_ylabel("cumulative cost (s), mean ± 95% CI")
    ax.legend(fontsize=7, ncol=3)
    fig.tight_layout(); fig.savefig(FIG / "cumulative_cost.png", dpi=160); plt.close(fig)

    # Fig B: per-window query time, noisy_drift, mean over seeds
    win = pd.read_csv(RES / "windows_main.csv")
    fig, ax = plt.subplots(figsize=(10, 4))
    for m in ["Fixed", "Immediate", "Sustained(k=3,d=0.2)", "CostAmortized(b=1.0)", "Oracle"]:
        d = win[(win.workload == "noisy_drift") & (win.method == m)].groupby("window").query_ms.mean()
        ax.plot(d.index, d.values, label=m, lw=1.4)
    ax.axvline(20, color="grey", ls="--", lw=1)
    ax.set_xlabel("window (50 queries)"); ax.set_ylabel("query time per window (ms), mean over seeds")
    ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / "timeline_noisy_drift.png", dpi=160); plt.close(fig)

    if "ablation" in out:
        sa = out["ablation"]
        fig, axs = plt.subplots(1, 2, figsize=(10, 4))
        for ax, wl in zip(axs, ["noisy_drift", "noisy_drift_chained"]):
            d = sa[sa.workload == wl]
            ax.scatter(d.churn_mean, d.cum_s_mean)
            for _, r in d.iterrows():
                ax.annotate(r.method.replace("Sustained", "S").replace("CostAmortized", "C"),
                            (r.churn_mean, r.cum_s_mean), fontsize=6)
            ax.set_title(wl); ax.set_xlabel("index changes (creates + drops)"); ax.set_ylabel("cumulative cost (s)")
        fig.tight_layout(); fig.savefig(FIG / "ablation_tradeoff.png", dpi=160); plt.close(fig)


if __name__ == "__main__":
    main()
