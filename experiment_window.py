"""Measured check of the decision-window factor on SQLite (Reviewers 1 and 2).

The same 2,000-query streams as in the main study are re-cut into decision windows of W = 10, 50 or 100
queries (bursts keep their length in queries), and each policy is run on the real database exactly as in
experiment.py. Fresh seeds 700-704.
    python experiment_window.py      ->  results/runs_window.csv
"""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

import experiment as X
import index_policy as ip
import policies_extra as px
import simulate as S
from workload_generator import WorkloadConfig, generate_workload

SEEDS = range(700, 705)
WS = (10, 50, 100)
WORKLOADS = ("abrupt", "noisy", "noisy_drift", "noisy_drift_L3")


def recut_sched(windows, sched, W):
    per_q = [(sched[w]["regime"], sched[w]["is_burst"]) for w, win in enumerate(windows) for _ in win]
    return [{"window": j, "regime": per_q[i][0], "is_burst": per_q[i][1]} for j, i in enumerate(range(0, len(per_q), W))]


def main():
    done = X.done_keys("runs_window.csv", ["workload", "method", "seed", "W"])
    cfg = WorkloadConfig()
    for seed in SEEDS:
        base = X.base_db(100_000, seed)
        cp = X.RESULTS / f"calibration_n100000_s{seed}.json"
        if cp.exists():
            est = json.loads(cp.read_text())
        else:
            est = X.calibrate(base, seed); cp.write_text(json.dumps(est, indent=1))
        for wl in WORKLOADS:
            windows0, sched0 = generate_workload(wl, cfg, seed)
            for W in WS:
                wins = S.rechunk(windows0, W)
                sched = recut_sched(windows0, sched0, W)
                ms = [ip.Immediate(), ip.Sustained(3, 0.2), ip.CostAmortized(est, 1.0), ip.WorkFunction(),
                      ip.APSC(), px.ReplayLearner(), ip.Oracle(sched)]
                for i in np.random.default_rng([seed, W, 11]).permutation(len(ms)):
                    p = ms[i]
                    if (wl, p.name, str(seed), str(W)) in done:
                        continue
                    m, _, _ = X.run_single(base, wins, sched, p, f"win_{seed}")
                    X.append_csv(pd.DataFrame([{"phase": "window", "W": W, "workload": wl, "method": p.name,
                                                "seed": seed, **m}]), "runs_window.csv")
                    print(f"[window] seed={seed} W={W:3d} {wl:15s} {p.name:24s} cum={m['cumulative_ms']:8.1f} "
                          f"churn={m['churn']}", flush=True)


if __name__ == "__main__":
    t0 = time.time()
    main()
    print(f"phase window finished in {time.time() - t0:.0f} s", flush=True)
