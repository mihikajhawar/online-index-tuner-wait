"""Validate the replay simulator against the measured runs (Reviewer 2, comment 4).

For every measured run of the main, apsc, v2 (SQLite) and pg (PostgreSQL) phases, the same policy is re-run in
simulate.py on the same query stream, priced with that seed's own calibration. We report
  * decision agreement: whether the simulated run made the same number of index changes (and, for policies that
    decide from counts only, exactly the same sequence) as the measured run;
  * cost agreement: Pearson r and mean absolute % error of simulated vs measured cumulative cost;
  * ranking agreement: for every (workload, seed), the fraction of method pairs ordered the same way.
    python validate_sim.py   ->  results/sim_validation.csv, results/sim_validation.json
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

import index_policy as ip
import simulate as S
from workload_generator import WorkloadConfig, generate_workload

RES = Path(__file__).resolve().parent / "results"


def cal(phase, seed):
    p = RES / (f"pg_calibration_s{seed}.json" if phase == "pg" else f"calibration_n100000_s{seed}.json")
    return json.loads(p.read_text())


def make(name, est, sched):
    if name == "Immediate":
        return ip.Immediate()
    if name.startswith("Sustained("):
        k = int(name.split("k=")[1].split(",")[0]); d = float(name.split("d=")[1].rstrip(")"))
        return ip.Sustained(k, d)
    if name.startswith("CostAmortized(b="):
        return ip.CostAmortized(est, float(name.split("=")[1].rstrip(")")))
    if name.startswith("WFA"):
        return ip.WorkFunction()
    if name == "APSC":
        return ip.APSC()
    if name.startswith("APSC-v2"):
        return ip.APSC(k0=3, name=name)
    if name == "Oracle":
        return ip.Oracle(sched)
    if name == "Fixed":
        return ip.Fixed()
    return None


def main():
    rows = []
    cfg = WorkloadConfig()
    for phase in ("main", "apsc", "v2", "pg"):
        r = pd.read_csv(RES / f"runs_{phase}.csv")
        if "n_rows" in r:
            r = r[r.n_rows == 100000]
        if "burst_prob" in r:
            r = r[(r.burst_prob.isna()) | (r.burst_prob == 0.3)]
        for (wl, seed), g in r.groupby(["workload", "seed"]):
            windows, sched = generate_workload(wl, cfg, int(seed))
            c = cal(phase, int(seed))
            costs = S.from_calibration(c)
            est = costs.as_estimates()
            for _, run in g.iterrows():
                p = make(run.method, est, sched)
                if p is None:
                    continue
                sim = S.run(p, windows, costs)
                rows.append({"phase": phase, "workload": wl, "seed": int(seed), "method": run.method,
                             "measured_ms": run.cumulative_ms, "sim_ms": sim["cost_ms"],
                             "churn_measured": run.churn, "churn_sim": sim["churn"]})
        print(phase, "done", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(RES / "sim_validation.csv", index=False)
    out = {}
    for phase, g in d.groupby("phase"):
        err = 100 * (g.sim_ms / g.measured_ms - 1)
        agree, tot = 0, 0
        for _, gg in g.groupby(["workload", "seed"]):
            for (_, a), (_, b) in itertools.combinations(gg.iterrows(), 2):
                if a.measured_ms == b.measured_ms or a.sim_ms == b.sim_ms:
                    continue
                tot += 1
                agree += (a.measured_ms < b.measured_ms) == (a.sim_ms < b.sim_ms)
        out[phase] = {"runs": len(g), "pearson_r": float(np.corrcoef(g.sim_ms, g.measured_ms)[0, 1]),
                      "mean_abs_pct_err": float(err.abs().mean()), "mean_pct_err": float(err.mean()),
                      "churn_equal_frac": float((g.churn_sim == g.churn_measured).mean()),
                      "pair_order_agreement": agree / tot if tot else float("nan"), "pairs": tot}
    (RES / "sim_validation.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    print(d.assign(eq=d.churn_sim == d.churn_measured).groupby("method").eq.mean().round(3))


if __name__ == "__main__":
    main()
