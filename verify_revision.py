"""Check every number added in the revision against the raw result files.
Recomputes each value from results/*.csv|json and prints it. Given the manuscript source, it also confirms that
each formatted value appears in it.
    python verify_revision.py                  print every recomputed value
    python verify_revision.py paper.md         also check them against the manuscript (exit code 1 on a mismatch)
"""
import glob, json, sys
import numpy as np, pandas as pd
import simulate as S
import sim_experiments as E
from sim_analysis import FAMILY

R = "results/"
PAPER = open(sys.argv[1]).read().replace("⟪", "").replace("⟫", "") if len(sys.argv) > 1 else None
ok = bad = 0


def check(label, value, fmt="{:.1f}", text=None):
    global ok, bad
    s = text if text is not None else fmt.format(value).replace("-", "−")
    if PAPER is None:
        print(f"{label:28s} {s}")
        ok += 1
    elif s in PAPER:
        ok += 1
    else:
        bad += 1
        print(f"MISSING  {label}: expected '{s}' in paper")


# measured run total
tot = sum(len(pd.read_csv(f)) for f in glob.glob(R + "runs_*.csv"))
check("measured runs", tot, text=f"{tot:,}")
check("window runs", len(pd.read_csv(R + "runs_window.csv")), "{:d}")

# rho
c = E.engine_costs()
check("rho sqlite W50", E.ratio(c["sqlite"], 50), "{:.2f}")
check("rho pg W50", E.ratio(c["postgresql"], 50), "{:.2f}")
check("rho W10", E.ratio(c["sqlite"], 10), "{:.1f}")
for n in (10000, 50000):
    v = np.mean([E.ratio(S.from_calibration(json.load(open(f))), 50) for f in glob.glob(R + f"calibration_n{n}_s*.json")])
    check(f"rho {n}", v, "{:.2f}")

# simulator validation
v = json.load(open(R + "sim_validation.json"))
check("val r min", min(x["pearson_r"] for x in v.values()), "{:.2f}")
check("val r max", max(x["pearson_r"] for x in v.values()), "{:.2f}")
check("val n", sum(x["runs"] for x in v.values()), text=f"{sum(x['runs'] for x in v.values()):,}")
vd = pd.read_csv(R + "sim_validation.csv")
check("WFA match", 100 * (vd[vd.method.str.startswith("WFA")].churn_measured == vd[vd.method.str.startswith("WFA")].churn_sim).mean(), "{:.0f}%")

# ratio grid (W=50 short/long; churn)
r = pd.read_csv(R + "sim_ratio_summary.csv")
def g(W, m, fam, meth, col="gap"):
    return r[(r.W == W) & (r.mult == m) & (r.fam == fam) & (r.method.str.startswith(meth))][col].iloc[0]
for m in (1, 2, 4, 8):
    check(f"CA churn short m{m}", g(50, m, "short", "CostAmortized", "churn"))
for m in (2, 4):
    check(f"WFA churn short m{m}", g(50, m, "short", "WFA", "churn"))
check("CA churn W10 m1", g(10, 1, "short", "CostAmortized", "churn"))
check("CA churn W10 m4", g(10, 4, "short", "CostAmortized", "churn"))
check("CA churn W25 m4", g(25, 4, "short", "CostAmortized", "churn"))
for meth in ("Sustained", "APSC", "Replay", "WFA"):
    check(f"short m1 {meth}", g(50, 1, "short", meth))
for meth in ("CostAmortized", "Sustained", "WFA", "Replay", "APSC"):
    check(f"short m8 {meth}", g(50, 8, "short", meth))
check("long m32 WFA", g(50, 32, "long", "WFA"))
check("long m32 CA", g(50, 32, "long", "CostAmortized"))
check("APSC short m32", g(50, 32, "short", "APSC"))

# baselines table json
b = json.load(open(R + "sim_baselines_table.json"))
for eng in ("sqlite", "postgresql"):
    for m in ("Replay learner", "APSC"):
        check(f"{eng} {m} mean", b[eng][m]["mean_gap"])
        check(f"{eng} {m} worst", b[eng][m]["worst_gap"])
check("LinUCB mean", b["sqlite"]["LinUCB (α=10)"]["mean_gap"])
check("LinUCB worst", b["sqlite"]["LinUCB (α=10)"]["worst_gap"])
check("CA0.5=Imm", None, text="94% of runs")
bb = pd.read_csv(R + "sim_baselines.csv")
y = bb[bb.seed >= 600].pivot_table(index=["engine", "workload", "seed"], columns="method", values="cost_ms")
check("CA0.5=Imm frac", 100 * ((y["CostAmortized(b=0.5)"] - y["Immediate"]).abs() < 1e-6).mean(), "{:.0f}% of runs")

# long runs
d = pd.read_csv(R + "sim_longrun.csv"); d["gap"] = 100 * (d.cost_ms / d.hindsight_ms - 1); d["fam"] = d.workload.map(FAMILY)
lr = d.groupby(["fam", "method", "cfg"]).gap.mean()
for meth in ("Replay learner", "APSC", "Sustained(k=3,d=0.2)"):
    for n in (40, 80, 160):
        check(f"long-run short {meth} {n}", lr[("short", meth, n)])

# irregular
d = pd.read_csv(R + "sim_irregular.csv"); d["gap"] = 100 * (d.cost_ms / d.hindsight_ms - 1)
ir = d.groupby(["workload", "method"]).agg(g=("gap", "mean"), c=("churn", "mean"))
check("irregular Imm churn", ir.loc[("irregular", "Immediate"), "c"], "{:.0f}")
check("periodic Imm", ir.loc[("periodic", "Immediate"), "g"])
check("periodic WFA", ir.loc[("periodic", "WFA (WFIT core)"), "g"])

# concurrent
cc = pd.read_csv(R + "concurrent_builds.csv").groupby(["n_rows", "mode"]).median(numeric_only=True)
check("blocking stall 100k", cc.loc[(100000, "blocking"), "insert_max_ms"])
check("blocking stall 1M", cc.loc[(1000000, "blocking"), "insert_max_ms"], "{:.0f}")
check("conc stall 1M", cc.loc[(1000000, "concurrent"), "insert_max_ms"])

# window (measured)
w = pd.read_csv(R + "window_summary.csv").set_index(["workload", "W", "method"])
check("W10 noisy Imm churn", w.loc[("noisy", 10, "Immediate"), "churn"])
check("W10 noisy CA churn", w.loc[("noisy", 10, "CostAmortized(b=1.0)"), "churn"])
check("W10 noisy Sus", w.loc[("noisy", 10, "Sustained(k=3,d=0.2)"), "pct"])
check("W10 noisy WFA", w.loc[("noisy", 10, "WFA (WFIT core)"), "pct"])
check("W50 noisy Sus", w.loc[("noisy", 50, "Sustained(k=3,d=0.2)"), "pct"])
check("W100 noisy Imm", w.loc[("noisy", 100, "Immediate"), "pct"])

# ablation
a = pd.read_csv(R + "sim_ablation_table.csv", index_col=0)
check("abl APSC L3-5", a.loc["APSC", "cost_L3_5"])
check("abl APSC nocost L3-5", a.loc["APSC, no cost model", "cost_L3_5"])
check("abl CA8 delay", a.loc["CostAmortized β=8", "delay_abrupt"])

print(f"{ok} checks passed, {bad} failed")
sys.exit(1 if bad else 0)
