"""Analysis of the revision's simulator experiments.

    python sim_analysis.py baselines   # tuned baselines, learners, bandit; bootstrap CIs on gaps (R2.3, R2.4, R2.6)
    python sim_analysis.py ratio       # cost-ratio crossover (R1.1, R2.1)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import simulate as S

RES = Path(__file__).resolve().parent / "results"
FAMILY = {"stable": "clean", "abrupt": "clean", "gradual": "clean", "noisy": "short", "noisy_drift": "short",
          "noisy_drift_L1": "short", "noisy_drift_L2": "short", "noisy_drift_L3": "long", "noisy_drift_L4": "long",
          "noisy_drift_L5": "long"}
TRAIN, TEST = range(0, 10), range(600, 630)


def cls(m):
    if m.startswith("Sustained"):
        return "Sustained"
    if m.startswith("CostAmortized"):
        return "CostAmortized"
    if m.startswith("LinUCB"):
        return "LinUCB bandit"
    return m


def pct_hs(d):
    return 100 * (d.cost_ms / d.hindsight_ms - 1)


def tune(d):
    """Per policy class: 'realistic' = the setting with the lowest mean cost above hindsight on the training
    seeds over all workloads; 'optimistic' = for each workload family, the setting with the lowest mean cost
    on the test seeds of that family."""
    d = d.assign(cls=d.method.map(cls), gap=pct_hs(d))
    tr = d[d.seed.isin(TRAIN)]
    te = d[d.seed.isin(TEST)]
    real, opt = {}, {}
    for c in ("Sustained", "CostAmortized", "LinUCB bandit"):
        g = tr[tr.cls == c].groupby("method").gap.mean()
        real[c] = g.idxmin()
        for fam in ("clean", "short", "long"):
            gg = te[(te.cls == c) & (te.workload.map(FAMILY) == fam)].groupby("method").gap.mean()
            opt[(c, fam)] = gg.idxmin()
    return real, opt


def gaps_table(te, methods, label_map):
    t = te[te.method.isin(methods)].pivot_table(index=["workload", "seed"], columns="method", values="cost_ms")
    t = t[methods].rename(columns=label_map)
    return S.bootstrap_gap(t, n_boot=4000)


def baselines():
    d = pd.read_csv(RES / "sim_baselines.csv")
    out = {}
    lines = []
    for eng, de in d.groupby("engine"):
        real, opt = tune(de)
        te = de[de.seed.isin(TEST)].copy()
        te["gap"] = pct_hs(te)
        # main comparison set: fixed defaults, realistic tuned settings, learners
        sel = {"Immediate": "Immediate", "Sustained(k=3,d=0.2)": "Sustained (k=3, paper)",
               real["Sustained"]: f"Sustained tuned [{real['Sustained']}]",
               "CostAmortized(b=1)": "CostAmortized β=1", real["CostAmortized"]: f"CostAmortized tuned [{real['CostAmortized']}]",
               "WFA (WFIT core)": "WFA", real["LinUCB bandit"]: f"LinUCB tuned [{real['LinUCB bandit']}]",
               "Replay learner": "Replay learner", "APSC": "APSC", "APSC-v2 (k0=3)": "APSC-v2"}
        meths = list(dict.fromkeys(sel))
        g = gaps_table(te, meths, sel)
        fam = te[te.method.isin(meths)].assign(fam=te.workload.map(FAMILY)).groupby(["method", "fam"]).gap.mean().unstack()
        fam.index = [sel[m] for m in fam.index]
        # optimistic: best per family
        optrow = {}
        for c in ("Sustained", "CostAmortized", "LinUCB bandit"):
            optrow[c] = {fm: (opt[(c, fm)], te[(te.method == opt[(c, fm)]) & (te.workload.map(FAMILY) == fm)].gap.mean())
                         for fm in ("clean", "short", "long")}
        out[eng] = {"realistic": real, "optimistic": {f"{c}|{fm}": v for c, r in optrow.items() for fm, v in r.items()},
                    "gaps": g, "family_gap_vs_hindsight": fam.round(2).to_dict()}
        lines.append(f"== {eng}: realistic settings {real}")
        lines.append(fam.round(1).to_string())
        lines.append("optimistic per family: " + json.dumps({c: {fm: [v[0], round(v[1], 1)] for fm, v in r.items()}
                                                            for c, r in optrow.items()}))
        for m, v in g.items():
            lines.append(f"  {m:45s} mean {v['mean_gap']:5.1f} [{v['mean_lo']:5.1f},{v['mean_hi']:5.1f}]  "
                         f"worst {v['worst_gap']:5.1f} [{v['worst_lo']:5.1f},{v['worst_hi']:5.1f}]")
        # per-workload gap vs hindsight for the comparison set
        pw = te[te.method.isin(meths)].groupby(["workload", "method"]).gap.mean().unstack()[meths].rename(columns=sel)
        pw.to_csv(RES / f"sim_baselines_perworkload_{eng}.csv")
        lines.append(pw.round(1).to_string())
    (RES / "sim_baselines_summary.json").write_text(json.dumps(out, indent=1, default=float))
    txt = "\n".join(lines)
    (RES / "sim_baselines_summary.txt").write_text(txt)
    print(txt)


def ratio():
    d = pd.read_csv(RES / "sim_ratio.csv")
    d["gap"] = pct_hs(d)
    keep = ["Immediate", "Sustained(k=3,d=0.2)", "CostAmortized(b=1)", "WFA (WFIT core)", "APSC", "Replay learner"]
    fam = d.workload.map(FAMILY)
    d = d.assign(fam=fam)
    agg = d[d.method.isin(keep)].groupby(["W", "mult", "fam", "method"]).agg(gap=("gap", "mean"), churn=("churn", "mean"),
                                                                             rho=("rho", "first")).reset_index()
    agg.to_csv(RES / "sim_ratio_summary.csv", index=False)
    # cheapest of the fixed rules per cell, and whether the cost rules have started to wait (churn on noisy)
    for fm in ("short", "long", "clean"):
        p = agg[agg.fam == fm].pivot_table(index=["W", "mult", "rho"], columns="method", values="gap")
        print(f"== {fm}"); print(p.round(1).to_string())
    noisy = d[(d.workload == "noisy") & d.method.isin(keep)].groupby(["W", "mult", "method"]).churn.mean().unstack()
    print("== churn on noisy"); print(noisy.round(1).to_string())


if __name__ == "__main__":
    {"baselines": baselines, "ratio": ratio}[sys.argv[1]]()
