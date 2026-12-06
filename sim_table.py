"""Baseline comparison table for the revision (replay cost, test seeds 600-629): tuned fixed rules, learners, bandit.
    python sim_table.py  ->  results/sim_baselines_table.json
"""
import json
import pandas as pd
import simulate as S
from sim_analysis import FAMILY, TEST, tune, pct_hs

d = pd.read_csv("results/sim_baselines.csv")
out = {}
for eng, de in d.groupby("engine"):
    real, opt = tune(de)
    te = de[de.seed.isin(TEST)].copy()
    comp = []
    for c, lab in (("Sustained", "Sustained, best k per family"), ("CostAmortized", "CostAmortized, best β per family")):
        for fam in ("clean", "short", "long"):
            x = te[(te.method == opt[(c, fam)]) & (te.workload.map(FAMILY) == fam)].copy()
            x["method"] = lab
            comp.append(x)
    te2 = pd.concat([te] + comp, ignore_index=True)
    meths = {"Immediate": "Immediate (= Sustained k=1)", "Sustained(k=3,d=0.2)": "Sustained k=3",
             "Sustained, best k per family": "Sustained, best k per family", "CostAmortized(b=1)": "CostAmortized β=1",
             "CostAmortized, best β per family": "CostAmortized, best β per family", "WFA (WFIT core)": "WFA",
             "LinUCB(a=10)": "LinUCB (α=10)", "Replay learner": "Replay learner", "APSC": "APSC", "APSC-v2 (k0=3)": "APSC-v2"}
    t = te2[te2.method.isin(meths)].pivot_table(index=["workload", "seed"], columns="method", values="cost_ms")
    t = t[list(meths)].rename(columns=meths)
    g = S.bootstrap_gap(t, n_boot=4000)
    te2["gap"] = pct_hs(te2)
    fam = te2[te2.method.isin(meths)].assign(fam=te2.workload.map(FAMILY)).groupby(["method", "fam"]).gap.mean().unstack()
    fam.index = [meths[m] for m in fam.index]
    print("==", eng, real)
    for m in meths.values():
        v, f = g[m], fam.loc[m]
        print(f"{m:36s} clean {f['clean']:5.1f} short {f['short']:5.1f} long {f['long']:5.1f} | mean {v['mean_gap']:5.1f} "
              f"[{v['mean_lo']:.1f}, {v['mean_hi']:.1f}] worst {v['worst_gap']:5.1f} [{v['worst_lo']:.1f}, {v['worst_hi']:.1f}]")
    out[eng] = {m: {**{k: float(x) for k, x in g[m].items()}, **{f"fam_{k}": float(fam.loc[m][k]) for k in fam.columns}}
                for m in meths.values()}
    out[eng]["_settings"] = {"realistic": real, "optimistic": {f"{a}|{b}": v for (a, b), v in opt.items()}}
json.dump(out, open("results/sim_baselines_table.json", "w"), indent=1)
