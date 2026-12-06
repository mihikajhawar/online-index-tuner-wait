"""Irregular workloads that break the generator's simplifications (Reviewer 2, comment 2).

The main generator uses clean 80/10/10 windows, bursts of fixed length that always take dominance, and a regime
that always returns to the same home template. These workloads relax all three:

* irregular   - the persistent regime moves between all three templates as a Markov process (segment lengths
                geometric, mean 12 windows), so there is no fixed home template; each window's mixture is drawn
                afresh (dominant share uniform in [0.45, 0.85], the remainder split by a Dirichlet draw); bursts start
                with probability 0.2, last a geometric number of windows (mean 2, at most 6), target a random
                non-regime template, and take only 45-85% of the window, so a burst does not always win dominance.
* periodic    - a stable regime with a reporting cycle: every 8 windows the att template rises to 60% for 2 windows.
* overlapping - two regimes share the load (55/35/10) and swap the leading role at random, bursts as in irregular.

Every workload returns (windows, sched) in the same format as workload_generator.generate_workload; sched
records the persistent regime of each window (the ground truth for delay and spurious creations).
"""
from __future__ import annotations

import numpy as np

from workload_generator import TEMPLATES, WorkloadConfig, _params

KINDS = ("irregular", "periodic", "overlapping")


def _draw(rng, probs, n):
    tpls = rng.choice(len(TEMPLATES), size=n, p=probs)
    return [(TEMPLATES[i], _params(TEMPLATES[i], rng)) for i in tpls]


def _mix(rng, dom, share):
    p = np.zeros(len(TEMPLATES))
    rest = [i for i in range(len(TEMPLATES)) if i != TEMPLATES.index(dom)]
    split = rng.dirichlet([1.0] * len(rest))
    p[TEMPLATES.index(dom)] = share
    for i, s in zip(rest, split):
        p[i] = (1 - share) * s
    return p


def generate(kind: str, cfg: WorkloadConfig, seed: int):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 97, KINDS.index(kind)]))
    n, W = cfg.n_windows, cfg.window_size
    windows, sched = [], []
    if kind == "periodic":
        for w in range(n):
            report = (w % 8) in (6, 7)
            p = _mix(rng, "att", 0.6) if report else _mix(rng, "dept", rng.uniform(0.6, 0.85))
            windows.append(_draw(rng, p, W))
            sched.append({"regime": "dept", "is_burst": report})
        return windows, sched
    regime = "dept"
    lead2 = "cgpa"
    seg_left = rng.geometric(1 / 12)
    burst_left, burst_tpl = 0, None
    for w in range(n):
        if seg_left <= 0 and w >= 2:
            regime = rng.choice([t for t in TEMPLATES if t != regime])
            lead2 = rng.choice([t for t in TEMPLATES if t != regime])
            seg_left = rng.geometric(1 / 12)
        seg_left -= 1
        if burst_left == 0 and w >= 2 and rng.random() < 0.2:
            burst_left = min(6, rng.geometric(1 / 2))
            burst_tpl = rng.choice([t for t in TEMPLATES if t != regime])
        if burst_left > 0:
            p = _mix(rng, burst_tpl, rng.uniform(0.45, 0.85))
            burst_left -= 1
            is_burst = True
        elif kind == "overlapping":
            p = np.zeros(len(TEMPLATES))
            other = [t for t in TEMPLATES if t not in (regime, lead2)][0]
            p[TEMPLATES.index(regime)], p[TEMPLATES.index(lead2)], p[TEMPLATES.index(other)] = 0.55, 0.35, 0.10
            is_burst = False
        else:
            p = _mix(rng, regime, rng.uniform(0.45, 0.85))
            is_burst = False
        windows.append(_draw(rng, p, W))
        sched.append({"regime": regime, "is_burst": is_burst})
    return windows, sched
