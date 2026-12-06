"""Revision experiments in the replay simulator (no database; deterministic costs).

    python sim_experiments.py ratio      # cost-ratio factor: build-cost multiplier x decision window (R1.1, R2.1, R2 minor 1)
    python sim_experiments.py baselines  # tuned baselines, replay learner, bandit, APSC; bootstrap CIs (R2.3, R2.4, R2.6)
    python sim_experiments.py all

Costs are the measured calibration means (SQLite seeds 0-9; PostgreSQL seeds 300-309, see results/*calibration*).
Seeds: 0-9 tune the fixed policies ("training"); 600-629 evaluate everything ("test"), never used before.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import index_policy as ip
import policies_extra as px
import simulate as S
from workload_generator import TEMPLATES, WorkloadConfig, generate_workload

RES = Path(__file__).resolve().parent / "results"
WORKLOADS = ["stable", "abrupt", "gradual", "noisy", "noisy_drift",
             "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3", "noisy_drift_L4", "noisy_drift_L5"]
FAMILY = {"stable": "clean", "abrupt": "clean", "gradual": "clean", "noisy": "short", "noisy_drift": "short",
          "noisy_drift_L1": "short", "noisy_drift_L2": "short", "noisy_drift_L3": "long", "noisy_drift_L4": "long",
          "noisy_drift_L5": "long"}
TRAIN = list(range(0, 10))
TEST = list(range(600, 630))


def engine_costs():
    """Mean calibration per engine, from the stored calibration files."""
    out = {}
    for eng, pat in (("sqlite", "calibration_n100000_s[0-9].json"), ("postgresql", "pg_calibration_s3[0-9][0-9].json")):
        cal = [json.loads(p.read_text()) for p in sorted(RES.glob(pat))]
        mean = {k: {t: float(np.mean([c[k][t] for c in cal])) for t in TEMPLATES}
                for k in ("scan_ms", "idx_ms", "build_ms")}
        mean["drop_ms"] = float(np.mean([c["drop_ms"] for c in cal]))
        out[eng] = S.Costs(mean["scan_ms"], mean["idx_ms"], mean["build_ms"], mean["drop_ms"])
    return out


def ratio(costs: S.Costs, W: int, dominant_share=0.8, other_share=0.1):
    """s/g: switch cost (mean build + drop) over the regret of one burst window."""
    save = np.mean([costs.scan_ms[t] - costs.idx_ms[t] for t in TEMPLATES])
    s = np.mean(list(costs.build_ms.values())) + costs.drop_ms
    g = (dominant_share - other_share) * W * save
    return s / g


class OracleW(ip.Policy):
    """Regime Oracle for re-cut windows: the regime of window w + 1 is in place during window w + 1."""
    name = "Oracle"

    def __init__(self, regimes):
        from workload_generator import INDEX_FOR
        self.reg, self.IF = regimes, INDEX_FOR

    def observe(self, window, counts):
        return self.IF[self.reg[window + 1]]


def policies(est, kset=range(1, 7), betas=(0.5, 1, 2, 4, 8, 16), alphas=(0, 10, 50, 200)):
    out = [ip.Immediate()]
    out += [ip.Sustained(k, d, name=f"Sustained(k={k},d={d})") for k in kset for d in (0.0, 0.2)]
    out += [ip.CostAmortized(est, b, name=f"CostAmortized(b={b})") for b in betas]
    out += [ip.WorkFunction(), ip.APSC(), ip.APSC(k0=3, name="APSC-v2 (k0=3)"), px.ReplayLearner()]
    out += [px.LinUCBTuner(alpha=a, name=f"LinUCB(a={a})") for a in alphas]
    return out


def run_grid(seeds, Ws, mults, engines, workloads=WORKLOADS, pols=policies):
    ec = engine_costs()
    rows = []
    cfg = WorkloadConfig()
    for eng in engines:
        for seed, wl in itertools.product(seeds, workloads):
            windows0, sched = generate_workload(wl, cfg, seed)
            for W in Ws:
                wins = S.rechunk(windows0, W)
                reg = S.regimes_for(windows0, sched, W)
                for m in mults:
                    c = ec[eng].scaled(m)
                    hs = S.hindsight(wins, c)
                    for p in pols(c.as_estimates()) + [OracleW(reg)]:
                        r = S.run(p, wins, c, reg)
                        rows.append({"engine": eng, "seed": seed, "workload": wl, "W": W, "mult": m,
                                     "rho": ratio(c, W), "method": p.name, **r, "hindsight_ms": hs})
            print(eng, seed, wl, flush=True)
    return pd.DataFrame(rows)


MAIN_POLS = lambda est: [ip.Immediate(), ip.Sustained(3, 0.2), ip.Sustained(3, 0.0, name="Sustained(k=3,d=0.0)"),
                         ip.CostAmortized(est, 1.0, name="CostAmortized(b=1)"),
                         ip.CostAmortized(est, 8.0, name="CostAmortized(b=8)"), ip.WorkFunction(), ip.APSC(),
                         ip.APSC(k0=3, name="APSC-v2 (k0=3)"), px.ReplayLearner(),
                         px.LinUCBTuner(alpha=10, name="LinUCB(a=10)")]


def run_custom(gen, kinds, seeds, cfgs, engine="sqlite"):
    """gen(kind, cfg, seed) -> (windows, sched); cfgs: dict label -> WorkloadConfig."""
    c = engine_costs()[engine]
    rows = []
    for (label, cfg), seed, wl in itertools.product(cfgs.items(), seeds, kinds):
        windows, sched = gen(wl, cfg, seed)
        reg = [s["regime"] for s in sched]
        hs = S.hindsight(windows, c)
        for p in MAIN_POLS(c.as_estimates()) + [ip.Oracle(sched)]:
            r = S.run(p, windows, c, reg)
            rows.append({"engine": engine, "cfg": label, "seed": seed, "workload": wl, "method": p.name, **r,
                         "hindsight_ms": hs})
        print(label, seed, wl, flush=True)
    return pd.DataFrame(rows)


def long_cfg(n):
    return WorkloadConfig(n_windows=n, drift_window=n // 2, gradual_start=int(n * 0.3), gradual_end=int(n * 0.7))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("ratio", "all"):
        df = run_grid(TEST[:10], Ws=[10, 25, 50, 100], mults=[0.25, 0.5, 1, 2, 4, 8, 16, 32], engines=["sqlite"])
        df.to_csv(RES / "sim_ratio.csv", index=False)
    if what in ("baselines", "all"):
        df = run_grid(TRAIN + TEST, Ws=[50], mults=[1], engines=["sqlite", "postgresql"])
        df.to_csv(RES / "sim_baselines.csv", index=False)
    if what in ("longrun", "all"):
        df = run_custom(generate_workload, WORKLOADS, TEST[:20], {"40": long_cfg(40), "80": long_cfg(80), "160": long_cfg(160)})
        df.to_csv(RES / "sim_longrun.csv", index=False)
    if what in ("irregular", "all"):
        import irregular_workloads as IW
        df = run_custom(IW.generate, IW.KINDS, TEST, {"40": WorkloadConfig(), "160": long_cfg(160)})
        df.to_csv(RES / "sim_irregular.csv", index=False)
