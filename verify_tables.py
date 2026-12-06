"""Regenerate every numeric table of the paper from the raw result files, so each reported value can be
checked. Run after experiment.py, replay_cost.py and hindsight_and_grid.py:

    python verify_tables.py            # prints all tables as markdown
    python verify_tables.py > tables.md

Table numbers follow the paper. Nothing here is typed in by hand: every value is computed from results/.
"""
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

import analysis as A

RES = Path(__file__).resolve().parent / "results"
S, I, C1, O = "Sustained(k=3,d=0.2)", "Immediate", "CostAmortized(b=1.0)", "Oracle"


def md(df, floatfmt=1):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda v: "" if pd.isna(v) else f"{v:.{floatfmt}f}")
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    lines += ["| " + " | ".join(map(str, r)) + " |" for r in df.values]
    return "\n".join(lines)


def head(t):
    print(f"\n## {t}\n")


def table2():
    head("Table 2. Calibration, 100,000 rows, mean (min-max) over seeds 0-9")
    c = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(RES / "calibration_n100000_s[0-9].json")))]
    rows = []
    for t in ("dept", "cgpa", "att"):
        def f(k):
            v = np.array([x[k][t] for x in c]); return f"{v.mean():.2f} ({v.min():.2f}-{v.max():.2f})"
        rows.append({"template": t, "scan_ms": f("scan_ms"), "idx_ms": f("idx_ms"), "build_ms": f("build_ms"),
                     "index_MB": f"{np.mean([x['index_bytes'][t] for x in c]) / 1e6:.2f}"})
    print(md(pd.DataFrame(rows)))
    d = np.array([x["drop_ms"] for x in c]); print(f"\ndrop: {d.mean():.1f} ms ({d.min():.1f}-{d.max():.1f}); seeds: {len(c)}")


def table3():
    head("Table 3. Insert/update overhead, median of 5 repetitions")
    d = pd.read_csv(RES / "insert_overhead.csv")
    print(md(d.groupby("indexes", sort=False)[["insert_ms", "insert_us_per_row", "update_ms"]].median().reset_index()))


def main_tables():
    r = pd.read_csv(RES / "runs_main.csv")
    head("Figure 2 data. Mean cumulative cost (s) and % above Regime Oracle, main phase")
    s = r.groupby(["workload", "method"]).cumulative_ms.mean().unstack() / 1000
    pct = 100 * (s.div(s[O], axis=0) - 1)
    print(md(s.round(2).reset_index(), 2)); print(); print(md(pct.round(1).reset_index()))
    head("Table 4. Churn and spurious creations, mean per run")
    g = r.groupby(["workload", "method"])[["churn", "spurious_creates"]].mean().unstack()
    print(md(g.reset_index()))
    head("Table 5. Delay (mean [min-max]) and paired difference Sustained vs Immediate")
    p = pd.read_csv(RES / "paired_main.csv")
    p = p[(p.method == S) & (p.reference == I)]
    dl = r.groupby(["workload", "method"]).adaptation_delay_windows.agg(["mean", "min", "max"])
    rows = []
    for _, x in p.iterrows():
        di, ds = dl.loc[(x.workload, I)], dl.loc[(x.workload, S)]
        fmt = lambda d: "-" if pd.isna(d["mean"]) else f"{d['mean']:.1f} [{d['min']:.0f}-{d['max']:.0f}]"
        rows.append({"workload": x.workload, "delay_I": fmt(di), "delay_S": fmt(ds),
                     "diff_pct": f"{x.mean_pct_diff:+.1f} [{x.ci_lo:.1f}, {x.ci_hi:.1f}]",
                     "S_cheaper": f"{x.wins}/{x.n_pairs}", "p": f"{x.wilcoxon_p:.3f}", "p_holm": f"{x.p_holm:.3f}"})
    print(md(pd.DataFrame(rows)))


def replication():
    f = RES / "runs_replication.csv"
    if not f.exists():
        return
    head("Table 6. Replication, seeds 100-119")
    r = pd.read_csv(f)
    g = r.groupby(["workload", "method"]).agg(mean_s=("cumulative_ms", lambda x: x.mean() / 1000),
                                               sd_s=("cumulative_ms", lambda x: x.std() / 1000),
                                               churn=("churn", "mean")).reset_index()
    print(md(g, 2)); print()
    print(md(A.paired(r, S, I)[["workload", "n_pairs", "mean_pct_diff", "ci_lo", "ci_hi", "wins"]], 1))


def size_noise():
    m = pd.read_csv(RES / "runs_main.csv")
    for ph, key in (("size", "n_rows"), ("noise", "burst_prob")):
        f = RES / f"runs_{ph}.csv"
        if not f.exists():
            continue
        head(f"Table {'7' if ph == 'size' else '8'}. {ph}: Sustained vs Immediate (paired, %)")
        r = pd.read_csv(f)
        ref = m[m.seed.isin(r.seed.unique()) & m.method.isin(r.method.unique())]
        ref = ref[ref.workload.isin(r.workload.unique())]
        d = pd.concat([r, ref])
        rows = []
        for k, g in d.groupby([key, "workload"]):
            p = A.paired(g, S, I).iloc[0]
            rows.append({key: k[0], "workload": k[1], "diff": f"{p.mean_pct_diff:+.1f} [{p.ci_lo:.1f}, {p.ci_hi:.1f}]",
                         "wins": f"{p.wins}/{p.n_pairs}", "churn_I": g[g.method == I].churn.mean(),
                         "delay_I": g[g.method == I].adaptation_delay_windows.mean(),
                         "delay_S": g[g.method == S].adaptation_delay_windows.mean()})
        print(md(pd.DataFrame(rows)))


def ablation():
    f = RES / "replay_ablation.csv"
    if not f.exists():
        return
    head("Tables 12-13. Ablation: replay cost % above Regime Oracle, churn, spurious, delay (means)")
    ra, rm = pd.read_csv(f), pd.read_csv(RES / "replay_main.csv")
    runs = pd.concat([pd.read_csv(RES / "runs_ablation.csv"), pd.read_csv(RES / "runs_main.csv")])
    F = pd.concat([ra, rm[rm.workload.isin(ra.workload.unique())]])
    F = F.merge(runs[["workload", "method", "seed", "churn", "spurious_creates", "adaptation_delay_windows"]],
                on=["workload", "method", "seed"])
    o = F[F.method == O].groupby("workload").replay_ms.mean()
    g = F.groupby(["workload", "method"]).agg(replay=("replay_ms", "mean"), churn=("churn", "mean"),
                                              spurious=("spurious_creates", "mean"),
                                              delay=("adaptation_delay_windows", "mean")).reset_index()
    g["pct_above_oracle"] = 100 * (g.replay / g.workload.map(o) - 1)
    print(md(g.drop(columns="replay")))


def table9():
    f = RES / "runs_fairness.csv"
    if not f.exists():
        return
    head("Table 9. Matched information (fairness phase, measured): % above Regime Oracle and decision metrics")
    r = pd.read_csv(f)
    o = r[r.method == O].groupby("workload").cumulative_ms.mean()
    g = r.groupby(["workload", "method"]).agg(cost=("cumulative_ms", "mean"), churn=("churn", "mean"),
                                              spurious=("spurious_creates", "mean"),
                                              delay=("adaptation_delay_windows", "mean")).reset_index()
    g["pct_above_oracle"] = 100 * (g.cost / g.workload.map(o) - 1)
    print(md(g.drop(columns="cost")))
    print()
    for a, b in (("CostAmortizedOnline(b=1.0)", "CostAmortized(b=1.0)"), ("CostAmortizedOnline(b=8.0)", "CostAmortized(b=8.0)"),
                 (S, I)):
        print(md(A.paired(r, a, b)[["workload", "method", "reference", "mean_pct_diff", "ci_lo", "ci_hi", "wins", "wilcoxon_p"]], 1))
        print()


def table10():
    head("Table 10. Replay cost above the hindsight optimum (%), main phase")
    rp, h = pd.read_csv(RES / "replay_main.csv"), pd.read_csv(RES / "hindsight_main.csv")
    d = rp.merge(h, on=["n_rows", "workload", "seed"])
    d["pct"] = 100 * (d.replay_ms / d.hindsight_ms - 1)
    print(md(d.pivot_table(index="workload", columns="method", values="pct").reset_index()))
    print(); print(md(h.groupby("workload")[["hindsight_changes", "hindsight_indexed_burst_windows"]].mean().reset_index()))


def table11():
    f = RES / "runs_burstlen.csv"
    if not f.exists():
        return
    head("Table 11. Burst length (measured): paired differences vs Immediate (%)")
    r = pd.read_csv(f)
    rows = []
    for wl, g in r.groupby("workload"):
        o = g[g.method == O].cumulative_ms.mean()
        row = {"workload": wl, "churn_I": g[g.method == I].churn.mean(),
               "spurious_S3": g[g.method == S].spurious_creates.mean(),
               "I_vs_oracle_pct": 100 * (g[g.method == I].cumulative_ms.mean() / o - 1)}
        for m in (S, "Sustained(k=6,d=0.2)", "CostAmortized(b=8.0)"):
            p = A.paired(g, m, I).iloc[0]
            row[m] = f"{p.mean_pct_diff:+.1f} [{p.ci_lo:.1f}, {p.ci_hi:.1f}] {p.wins}/{p.n_pairs}"
        rows.append(row)
    print(md(pd.DataFrame(rows)))


def table14():
    f = RES / "grid_main.csv"
    if not f.exists():
        return
    head("Table 14. Gradual: Sustained(k, delta) replay cost above hindsight optimum (%)")
    g = pd.read_csv(f)
    g = g[g.workload == "gradual"].groupby(["k", "delta"]).pct_above_hindsight.mean().unstack()
    print(md(g.reset_index()))
    allg = pd.concat([pd.read_csv(RES / f"grid_{ph}.csv") for ph in ("main", "burstlen") if (RES / f"grid_{ph}.csv").exists()])
    other = allg[allg.workload != "gradual"].groupby(["workload", "k", "delta"]).pct_above_hindsight.mean().unstack()
    print(f"\nmax effect of delta on any (workload, k) cell outside gradual: {(other.max(axis=1) - other.min(axis=1)).max():.2f} points")


def extra(phase):
    for kind in ("runs", "hindsight", "grid"):
        f = RES / f"{kind}_{phase}.csv"
        if f.exists():
            head(f"{phase}: {kind} summary")
            d = pd.read_csv(f)
            if kind == "runs":
                print(md(d.groupby(["workload", "method"])[["cumulative_ms", "churn", "spurious_creates",
                                                             "adaptation_delay_windows"]].mean().reset_index()))
            elif kind == "hindsight":
                print(md(d.groupby("workload")[["hindsight_ms", "oracle_replay_ms", "hindsight_changes",
                                                "hindsight_indexed_burst_windows"]].mean().reset_index()))
            else:
                print(md(d.groupby(["workload", "k", "delta"])[["pct_above_hindsight", "churn", "delay"]]
                         .mean().reset_index()))


def apsc_tables():
    """APSC held-out phase (seeds 200-209): cost, churn, delay and paired tests, from apsc_analysis outputs."""
    f = RES / "apsc_summary.csv"
    if not f.exists():
        return
    head("APSC phase: measured cost (s), % above best, churn, delay")
    g = pd.read_csv(f)
    print(md(g[["workload", "method", "cost_s", "pct_above_oracle", "pct_above_best", "churn", "spurious",
                "delay", "delay_min", "delay_max", "runs"]]))
    head("APSC phase: paired differences (APSC minus reference, % of reference)")
    p = pd.read_csv(RES / "apsc_paired.csv")
    print(md(p[["workload", "reference", "mean_pct_diff", "ci_lo", "ci_hi", "wins", "wilcoxon_p", "p_holm"]], 3))
    r = RES / "replay_apsc.csv"
    if r.exists():
        head("APSC phase: calibrated replay cost above the Regime Oracle (%)")
        d = pd.read_csv(r)
        m = d.groupby(["workload", "method"]).replay_ms.mean().unstack()
        print(md((100 * (m.div(m["Oracle"], axis=0) - 1)).drop(columns="Oracle").reset_index()))


if __name__ == "__main__":
    print("# Tables regenerated from results/")
    table2(); table3(); main_tables(); replication(); size_noise(); table9(); table10(); table11(); ablation(); table14()
    for ph in ("fairness", "burstlen", "main", "v2", "pg"):
        extra(ph)
    apsc_tables()
