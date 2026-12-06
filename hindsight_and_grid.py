"""Model-based references computed from each run's realised query counts (no extra SQLite runs):

1. Hindsight-optimal schedule: dynamic programming over the window sequence. State = index in effect
   during a window (none, idx_dept, idx_cgpa, idx_att). Window cost = sum_t n_t * (idx_ms[t] if served
   else scan_ms[t]); a change between windows costs build_ms[new] (+ drop_ms if an index existed).
   Window 0 has no index (every policy starts empty); no change after the last window. This is the true
   minimum of the calibrated replay cost (replay_cost.py) for that query stream.

2. k x delta grid for the Sustained policy, evaluated by replaying its decisions on the same counts.

Both use per-seed calibration and are therefore model estimates, labelled as such in the paper.
Outputs: results/hindsight_<phase>.csv, results/grid_<phase>.csv
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import index_policy as ip
from workload_generator import TEMPLATES, INDEX_FOR, TEMPLATE_FOR

RES = Path(__file__).resolve().parent / "results"
STATES = ["none", "idx_dept", "idx_cgpa", "idx_att"]


def window_counts(phase):
    w = pd.read_csv(RES / f"windows_{phase}.csv")
    first = w.method.iloc[0]
    # counts are identical for every method within (workload, seed); take one method per group
    g = w.sort_values("window").groupby(["n_rows", "workload", "seed"])
    out = {}
    for key, d in g:
        m = d.method.iloc[0]
        d = d[d.method == m]
        out[key] = [{t: int(r[f"n_{t}"]) for t in TEMPLATES} for _, r in d.iterrows()]
    return out


def cal(n, seed):
    return json.loads((RES / f"calibration_n{n}_s{seed}.json").read_text())


def wcost(c, counts, state):
    return sum(counts[t] * (c["idx_ms"][t] if state == INDEX_FOR[t] else c["scan_ms"][t]) for t in TEMPLATES)


def tcost(c, a, b):
    if a == b:
        return 0.0
    return (c["drop_ms"] if a != "none" else 0.0) + (c["build_ms"][TEMPLATE_FOR[b]] if b != "none" else 0.0)


def hindsight(c, seq):
    n = len(seq)
    best = {s: (wcost(c, seq[0], s) if s == "none" else np.inf) for s in STATES}
    back = []
    for w in range(1, n):
        nb, bk = {}, {}
        for s in STATES:
            cands = [(best[p] + tcost(c, p, s), p) for p in STATES]
            v, p = min(cands)
            nb[s], bk[s] = v + wcost(c, seq[w], s), p
        best = nb
        back.append(bk)
    s = min(best, key=best.get)
    total = best[s]
    path = [s]
    for bk in reversed(back):
        s = bk[s]
        path.append(s)
    path.reverse()
    changes = sum(a != b for a, b in zip(path[:-1], path[1:]))
    return total, path, changes


def replay_policy(c, seq, policy, sched=None):
    policy.reset()
    cur, total, churn, path = "none", 0.0, 0, []
    for w, counts in enumerate(seq):
        path.append(cur)
        total += wcost(c, counts, cur)
        if w < len(seq) - 1:
            tgt = policy.observe(w, counts) or "none"
            if tgt != cur:
                total += tcost(c, cur, tgt)
                churn += (cur != "none") + (tgt != "none")
                cur = tgt
    return total, path, churn


def delay(path, regimes):
    cps = [i for i in range(1, len(regimes)) if regimes[i] != regimes[i - 1]]
    if not cps:
        return np.nan
    cp = cps[0]
    tgt = INDEX_FOR[regimes[cp]]
    for w in range(cp, len(path)):
        if path[w] == tgt:
            return w - cp
    return len(path) - cp


def run(phase, ks=(1, 2, 3, 4, 5, 6, 8), deltas=(0.0, 0.1, 0.2, 0.3, 0.4)):
    from workload_generator import generate_workload, WorkloadConfig
    wc = window_counts(phase)
    hrows, grows = [], []
    for (n, wl, seed), seq in wc.items():
        c = cal(n, seed)
        _, sched = generate_workload(wl, WorkloadConfig(), seed)
        regimes = [s["regime"] for s in sched]
        h, hpath, hch = hindsight(c, seq)
        o, opath, och = replay_policy(c, seq, ip.Oracle(sched))
        hrows.append({"phase": phase, "n_rows": n, "workload": wl, "seed": seed, "hindsight_ms": h,
                      "hindsight_changes": hch, "oracle_replay_ms": o,
                      "hindsight_indexed_burst_windows": sum(
                          1 for w, s in enumerate(sched) if s["is_burst"] and hpath[w] == INDEX_FOR[s["burst_template"]])})
        for k in ks:
            for d in deltas:
                v, path, ch = replay_policy(c, seq, ip.Sustained(k, d))
                grows.append({"phase": phase, "n_rows": n, "workload": wl, "seed": seed, "k": k, "delta": d,
                              "replay_ms": v, "churn": ch, "delay": delay(path, regimes),
                              "pct_above_hindsight": 100 * (v / h - 1), "pct_above_oracle": 100 * (v / o - 1)})
    pd.DataFrame(hrows).to_csv(RES / f"hindsight_{phase}.csv", index=False)
    pd.DataFrame(grows).to_csv(RES / f"grid_{phase}.csv", index=False)
    print("wrote hindsight/grid for", phase, len(hrows), "runs")


def check_replay_consistency(phase="main"):
    """Our replay of a policy must equal replay_cost.py's pricing of the executed decisions."""
    rp = pd.read_csv(RES / f"replay_{phase}.csv")
    wc = window_counts(phase)
    from workload_generator import generate_workload, WorkloadConfig
    diffs = []
    for (n, wl, seed), seq in list(wc.items())[:20]:
        c = cal(n, seed)
        v, _, _ = replay_policy(c, seq, ip.Immediate())
        r = rp[(rp.workload == wl) & (rp.seed == seed) & (rp.method == "Immediate") & (rp.n_rows == n)]
        if len(r):
            diffs.append(abs(v - r.replay_ms.iloc[0]))
    print("max |replayed Immediate - replay_cost.py| over 20 runs (ms):", round(max(diffs), 6))


if __name__ == "__main__":
    import sys
    for ph in sys.argv[1:] or ["main"]:
        run(ph)
    check_replay_consistency("main")
