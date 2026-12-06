"""Measured decision-window check (phase 'window'): cost above the Regime Oracle and churn by window size.
    python window_analysis.py [max_seed]  ->  results/window_summary.csv
"""
import sys
import pandas as pd

d = pd.read_csv("results/runs_window.csv")
if len(sys.argv) > 1:
    d = d[d.seed <= int(sys.argv[1])]
full = d.groupby("seed").size()
d = d[d.seed.isin(full[full == full.max()].index)]
orc = d[d.method == "Oracle"].set_index(["seed", "W", "workload"]).cumulative_ms
d = d[d.method != "Oracle"].copy()
d["pct"] = 100 * (d.cumulative_ms / orc.loc[list(zip(d.seed, d.W, d.workload))].values - 1)
s = d.groupby(["workload", "W", "method"]).agg(pct=("pct", "mean"), churn=("churn", "mean")).reset_index()
s.to_csv("results/window_summary.csv", index=False)
print("seeds", sorted(d.seed.unique()))
pd.set_option("display.width", 250)
print(s.pivot_table(index=["workload", "method"], columns="W", values=["pct", "churn"]).round(1).to_string())
