"""Calibrated replay cost: a timing-noise-free cost estimate for every run.

Motivation (found during analysis): the ablation phase ran ~7% slower on average than the main phase
for runs that made *identical* index decisions (machine-speed drift between phases). Measured
cumulative costs are therefore only comparable within one phase. The replay cost re-prices each run's
actual decision sequence with the per-seed calibration measurements (results/calibration_*.json):

    replay = sum over windows and templates t of
                 n_t * (idx_ms[t] if the index for t was in effect else scan_ms[t])
             + build_ms[index built] for every CREATE INDEX
             + drop_ms for every DROP INDEX

It is a model (it ignores per-query variation), validated against measured costs of the main phase.
Writes results/replay_<phase>.csv and prints the validation.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from workload_generator import TEMPLATES, INDEX_FOR, TEMPLATE_FOR

RES = Path(__file__).resolve().parent / "results"


def replay(phase):
    w = pd.read_csv(RES / f"windows_{phase}.csv").sort_values(["n_rows", "burst_prob", "workload", "method", "seed", "window"])
    out = []
    cal_cache = {}
    for (n, bp, wl, m, seed), g in w.groupby(["n_rows", "burst_prob", "workload", "method", "seed"], sort=False):
        key = (n, seed)
        if key not in cal_cache:
            cal_cache[key] = json.loads((RES / f"calibration_n{n}_s{seed}.json").read_text())
        c = cal_cache[key]
        q = 0.0
        for _, r in g.iterrows():
            for t in TEMPLATES:
                q += r[f"n_{t}"] * (c["idx_ms"][t] if r.index_in_effect == INDEX_FOR[t] else c["scan_ms"][t])
        idx = list(g.index_in_effect)
        builds = drops = 0.0
        for a, b in zip(idx[:-1], idx[1:]):
            if a != b:
                if a != "none":
                    drops += c["drop_ms"]
                if b != "none":
                    builds += c["build_ms"][TEMPLATE_FOR[b]]
        out.append({"n_rows": n, "burst_prob": bp, "workload": wl, "method": m, "seed": seed,
                    "replay_query_ms": q, "replay_reconfig_ms": builds + drops, "replay_ms": q + builds + drops})
    df = pd.DataFrame(out)
    df.to_csv(RES / f"replay_{phase}.csv", index=False)
    return df


def validate(phase="main"):
    rp = replay(phase)
    runs = pd.read_csv(RES / f"runs_{phase}.csv")
    d = runs.merge(rp, on=["n_rows", "burst_prob", "workload", "method", "seed"])
    err = 100 * (d.replay_ms / d.cumulative_ms - 1)
    r = np.corrcoef(d.replay_ms, d.cumulative_ms)[0, 1]
    # do replay and measured agree on the sign of Sustained-vs-Immediate per seed?
    p = d.pivot_table(index=["workload", "seed"], columns="method", values=["replay_ms", "cumulative_ms"])
    sm = np.sign(p[("cumulative_ms", "Sustained(k=3,d=0.2)")] - p[("cumulative_ms", "Immediate")])
    sr = np.sign(p[("replay_ms", "Sustained(k=3,d=0.2)")] - p[("replay_ms", "Immediate")])
    nz = sr != 0
    res = {"runs": len(d), "pearson_r": round(float(r), 4),
           "mean_abs_pct_error": round(float(err.abs().mean()), 2), "mean_pct_error": round(float(err.mean()), 2),
           "sign_agreement_sustained_vs_immediate": f"{int((sm[nz] == sr[nz]).sum())}/{int(nz.sum())}"}
    print(phase, res)
    (RES / f"replay_validation_{phase}.json").write_text(json.dumps(res, indent=1))
    return d


if __name__ == "__main__":
    validate("main")
    for ph in ("ablation", "replication", "size", "noise", "fairness", "burstlen", "apsc"):
        if (RES / f"windows_{ph}.csv").exists():
            replay(ph)
            print("replayed", ph)
