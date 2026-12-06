"""Replay simulator: runs any policy on a workload with calibrated, deterministic costs (no database).

Given a query stream (from workload_generator), a decision window of W queries and a cost table
    scan_ms[t], idx_ms[t]  (per query),  build_ms[t], drop_ms  (per operation, scaled by build_mult),
it executes the same window protocol as experiment.py: queries of window w are priced with the index in force,
the policy sees the window's counts (and, for online-cost policies, the modeled latencies) and names the index
for window w + 1, and the switch is priced with the build and drop cost. Because every policy decision is a
deterministic function of the counts and the costs, this replay cost is noise-free; measured wall-clock costs
are used to validate it (replay_validation.py).

The decision window may differ from the generator's window: the generator's query stream is re-cut into windows
of W queries (W must divide the number of queries), so burst lengths stay fixed in queries while the decision
granularity changes. This is how the ratio of switch cost to window benefit is varied (Reviewers 1 and 2).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from workload_generator import INDEX_FOR, TEMPLATES

TPL_OF_INDEX = {v: k for k, v in INDEX_FOR.items()}


@dataclass
class Costs:
    scan_ms: dict
    idx_ms: dict
    build_ms: dict
    drop_ms: float

    def scaled(self, build_mult: float = 1.0):
        return Costs(self.scan_ms, self.idx_ms, {t: v * build_mult for t, v in self.build_ms.items()},
                     self.drop_ms * build_mult)

    def as_estimates(self):
        """Offline calibration estimates in the format CostAmortized expects."""
        return {"save_ms": {t: max(0.0, self.scan_ms[t] - self.idx_ms[t]) for t in TEMPLATES},
                "build_ms": dict(self.build_ms), "drop_ms": self.drop_ms}


def from_calibration(cal: dict) -> Costs:
    return Costs(cal["scan_ms"], cal["idx_ms"], cal["build_ms"], cal["drop_ms"])


def rechunk(windows, W):
    """Flatten the generator's windows into one query stream and cut it into windows of W queries."""
    stream = [q for win in windows for q in win]
    if len(stream) % W:
        raise ValueError("W must divide the number of queries")
    return [stream[i:i + W] for i in range(0, len(stream), W)]


def regime_per_query(windows, sched):
    return [sched[w]["regime"] for w, win in enumerate(windows) for _ in win]


def run(policy, windows, costs: Costs, regimes=None):
    """Simulate one run. windows: list of lists of (template, params). Returns metrics dict.
    regimes (optional): regime template per window, for delay and spurious-creation metrics."""
    policy.reset()
    cur = None
    q = b_ms = d_ms = 0.0
    creates = drops = spurious = 0
    held = []
    n = len(windows)
    for w, win in enumerate(windows):
        held.append(cur)
        counts = {t: 0 for t in TEMPLATES}
        obs = []
        for t, _ in win:
            counts[t] += 1
            hit = cur == INDEX_FOR[t]
            ms = costs.idx_ms[t] if hit else costs.scan_ms[t]
            q += ms
            obs.append((t, ms, hit))
        policy.observe_queries(w, obs)
        b = d = 0.0
        if w < n - 1:
            tgt = policy.observe(w, counts)
            if tgt != cur:
                if cur is not None:
                    d = costs.drop_ms; drops += 1
                if tgt is not None:
                    b = costs.build_ms[TPL_OF_INDEX[tgt]]; creates += 1
                    if regimes is not None and tgt != INDEX_FOR[regimes[w + 1]]:
                        spurious += 1
                cur = tgt
        policy.observe_reconfig(b, d)
        b_ms += b; d_ms += d
    out = {"cost_ms": q + b_ms + d_ms, "query_ms": q, "reconfig_ms": b_ms + d_ms, "churn": creates + drops,
           "creates": creates, "spurious": spurious}
    if regimes is not None:
        cps = [w for w in range(1, n) if regimes[w] != regimes[w - 1]]
        if cps:
            cp = cps[0]
            target = INDEX_FOR[regimes[cp]]
            ok = [w for w in range(cp, n) if held[w] == target]
            out["delay"] = (ok[0] - cp) if ok else n - cp
    return out


def hindsight(windows, costs: Costs):
    """Hindsight-optimal schedule (dynamic programming over the four configurations), same protocol:
    the configuration of window 0 is 'none' and every change happens between windows."""
    states = [None, *TEMPLATES]
    INF = float("inf")

    def task(win, s):
        return sum(costs.idx_ms[t] if s == t else costs.scan_ms[t] for t, _ in win)

    def trans(a, b):
        if a == b:
            return 0.0
        return (costs.drop_ms if a is not None else 0.0) + (costs.build_ms[b] if b is not None else 0.0)

    best = {s: (task(windows[0], None) if s is None else INF) for s in states}
    for win in windows[1:]:
        best = {s: min(best[p] + trans(p, s) for p in states) + task(win, s) for s in states}
    return min(best.values())


def regimes_for(windows_orig, sched, W):
    """Regime of each re-cut window: the regime of its first query."""
    per_q = regime_per_query(windows_orig, sched)
    return [per_q[i] for i in range(0, len(per_q), W)]


def bootstrap_gap(table, n_boot=10000, seed=0):
    """table: DataFrame indexed by (workload, seed) with one column per method (cost).
    Returns per method: mean gap and worst-case gap (in %) to the cheapest method per workload, with 95% CIs
    from resampling seeds within each workload."""
    rng = np.random.default_rng(seed)
    wls = table.index.get_level_values(0).unique()
    arr = {wl: table.loc[wl].values for wl in wls}
    methods = list(table.columns)

    def gaps(means):
        m = np.vstack(means)                       # workloads x methods
        g = 100 * (m / m.min(axis=1, keepdims=True) - 1)
        return g.mean(axis=0), g.max(axis=0)

    point = gaps([arr[wl].mean(axis=0) for wl in wls])
    boots_mean, boots_max = [], []
    for _ in range(n_boot):
        means = []
        for wl in wls:
            a = arr[wl]
            idx = rng.integers(0, len(a), len(a))
            means.append(a[idx].mean(axis=0))
        m, x = gaps(means)
        boots_mean.append(m); boots_max.append(x)
    bm, bx = np.array(boots_mean), np.array(boots_max)
    out = {}
    for j, meth in enumerate(methods):
        out[meth] = {"mean_gap": point[0][j], "mean_lo": np.percentile(bm[:, j], 2.5),
                     "mean_hi": np.percentile(bm[:, j], 97.5), "worst_gap": point[1][j],
                     "worst_lo": np.percentile(bx[:, j], 2.5), "worst_hi": np.percentile(bx[:, j], 97.5)}
    return out
