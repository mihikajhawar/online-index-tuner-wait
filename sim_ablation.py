"""Ablation with one cost measure throughout (replay with each seed's calibration), SQLite seeds 0-9.
    python sim_ablation.py  ->  results/sim_ablation.csv, results/sim_ablation_table.csv
"""
import json
from pathlib import Path

import pandas as pd

import index_policy as ip
import simulate as S
from workload_generator import WorkloadConfig, generate_workload

RES = Path(__file__).parent / "results"
WLS = ["abrupt", "gradual", "noisy", "noisy_drift", "noisy_drift_L3", "noisy_drift_L4", "noisy_drift_L5"]


def variants(est):
    return [("Sustained (k=3, δ=0.2)", ip.Sustained(3, 0.2)), ("no persistence (k=1, δ=0.2)", ip.Sustained(1, 0.2)),
            ("no margin (k=3, δ=0)", ip.Sustained(3, 0.0)), ("CostAmortized β=1", ip.CostAmortized(est, 1.0)),
            ("CostAmortized β=0", ip.CostAmortized(est, 0.0)), ("CostAmortized β=8", ip.CostAmortized(est, 8.0)),
            ("APSC", ip.APSC()), ("APSC, no cost model", ip.APSC(use_cost=False))]


def main():
    rows = []
    cfg = WorkloadConfig()
    for seed in range(10):
        c = S.from_calibration(json.loads((RES / f"calibration_n100000_s{seed}.json").read_text()))
        for wl in WLS:
            windows, sched = generate_workload(wl, cfg, seed)
            reg = [s["regime"] for s in sched]
            orc = S.run(ip.Oracle(sched), windows, c, reg)["cost_ms"]
            for name, p in variants(c.as_estimates()):
                r = S.run(p, windows, c, reg)
                rows.append({"seed": seed, "workload": wl, "variant": name, "pct": 100 * (r["cost_ms"] / orc - 1),
                             "churn": r["churn"], "delay": r.get("delay", float("nan"))})
    d = pd.DataFrame(rows)
    d.to_csv(RES / "sim_ablation.csv", index=False)
    m = d.groupby(["variant", "workload"]).mean(numeric_only=True)
    order = [v for v, _ in variants({"save_ms": {}, "build_ms": {}, "drop_ms": 0})] if False else list(dict.fromkeys(d.variant))
    t = pd.DataFrame({
        "churn_noisy": [m.loc[(v, "noisy"), "churn"] for v in order],
        "delay_abrupt": [m.loc[(v, "abrupt"), "delay"] for v in order],
        **{f"cost_{w}": [m.loc[(v, w), "pct"] for v in order] for w in ("abrupt", "gradual", "noisy", "noisy_drift")},
        "cost_L3_5": [m.loc[[(v, f"noisy_drift_L{L}") for L in (3, 4, 5)], "pct"].mean() for v in order],
    }, index=order)
    t.index.name = "variant"
    t.to_csv(RES / "sim_ablation_table.csv")
    print(t.round(1).to_string())


if __name__ == "__main__":
    main()
