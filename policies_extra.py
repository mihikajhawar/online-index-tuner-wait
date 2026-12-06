"""Baselines added in the revision (reviewer requests).

* ReplayLearner  - learns the persistence threshold k directly from experience: after every window it replays
                   Sustained(k, delta=0) for k = 1..kmax on the history observed so far, priced with the run's own
                   online cost estimates, and uses the k with the lowest replayed cost. It is APSC without the
                   transient/persistent accounting of Eq. (2) (Reviewer 2, comment 3).
* LinUCBTuner    - a contextual linear bandit in the style of DBA Bandits (C2UCB): arms are the four
                   configurations, the context of an arm is the last window's query counts of the template it
                   serves plus a switch indicator, and the reward is the negative cost of the next window
                   (queries plus any build and drop). A shared ridge-regression model with an upper-confidence
                   bonus picks the arm (Reviewer 2, comment 6).
"""
from __future__ import annotations

import numpy as np

from index_policy import CostAmortizedOnline, dominant
from workload_generator import INDEX_FOR, TEMPLATES

STATES = [None, *TEMPLATES]


class ReplayLearner(CostAmortizedOnline):
    def __init__(self, kmax: int = 6, k0: int = 2, name: str | None = None):
        super().__init__(beta=1.0, name=name or "Replay learner")
        self.kmax, self.k0 = kmax, k0

    def reset(self):
        super().reset()
        self.hist = []
        self.challenger, self.streak = None, 0
        self.k = self.k0
        self.k_trace = []

    @staticmethod
    def _replay(hist, k, save, switch):
        """Relative cost of Sustained(k, 0) on the counts in hist: -(saved query time) + switches * switch."""
        cur, ch, st, cost = None, None, 0, 0.0
        for w, c in enumerate(hist):
            if cur is not None:
                cost -= c.get(cur, 0) * save[cur]
            dom = dominant(c, prefer=cur)
            if cur is None:
                cur = dom
                continue
            if dom == cur:
                ch, st = None, 0
                continue
            if dom == ch:
                st += 1
            else:
                ch, st = dom, 1
            if st >= k:
                cur, ch, st = dom, None, 0
                cost += switch
        return cost

    def observe(self, window, counts):
        est = self._estimates()
        self.hist.append(dict(counts))
        switch = sum(est["build_ms"].values()) / len(est["build_ms"]) + est["drop_ms"]
        if len(self.hist) >= 2 and switch > 0:
            costs = [self._replay(self.hist, k, est["save_ms"], switch) for k in range(1, self.kmax + 1)]
            best = min(costs)
            cands = [k for k, c in zip(range(1, self.kmax + 1), costs) if c <= best + 1e-9]
            self.k = self.k if self.k in cands else cands[0]
        self.k_trace.append(self.k)
        dom = dominant(counts, prefer=self.current)
        if self.current is None:
            self.current = dom
            return INDEX_FOR[dom]
        if dom == self.current:
            self.challenger, self.streak = None, 0
        else:
            if dom == self.challenger:
                self.streak += 1
            else:
                self.challenger, self.streak = dom, 1
            if self.streak >= self.k:
                self.current, self.challenger, self.streak = dom, None, 0
        return INDEX_FOR[self.current]


class LinUCBTuner(CostAmortizedOnline):
    """Shared-parameter linear UCB over configurations.

    Feature vector of configuration s for a window with counts n: [n_t for each template t] (base scan work),
    [n_t * 1(s serves t) for each t] (queries the index would serve), [1(s != current)] (switch).
    Reward = -(measured window cost + reconfiguration cost). theta is fitted by ridge regression on all
    observed (feature, reward) pairs; the arm maximising theta.x + alpha * sqrt(x' A^-1 x) is chosen, where x
    uses the last window's counts as the forecast of the next window.
    """

    def __init__(self, alpha: float = 1.0, lam: float = 1.0, name: str | None = None):
        super().__init__(beta=1.0, name=name or "LinUCB bandit")
        self.alpha, self.lam = alpha, lam

    def reset(self):
        super().reset()
        d = 2 * len(TEMPLATES) + 1
        self.A = self.lam * np.eye(d)
        self.b = np.zeros(d)
        self.prev_x = None          # features of the configuration in force during the window being observed
        self.last_cost = 0.0
        self.pending_switch = 0.0

    def _x(self, counts, s, cur):
        n = [counts.get(t, 0) for t in TEMPLATES]
        served = [counts.get(t, 0) if s == t else 0 for t in TEMPLATES]
        return np.array(n + served + [1.0 if s != cur else 0.0], dtype=float)

    def observe_queries(self, window, obs):
        super().observe_queries(window, obs)
        self.last_cost = sum(ms for _, ms, _ in obs)

    def observe_reconfig(self, build_ms, drop_ms):
        super().observe_reconfig(build_ms, drop_ms)
        self.pending_switch = build_ms + drop_ms

    def observe(self, window, counts):
        # learn from the window just executed: its actual features and its realised cost
        if self.prev_x is not None:
            x = self.prev_x.copy()
            x[:2 * len(TEMPLATES)] = self._x(counts, self.prev_state, None)[:2 * len(TEMPLATES)]
            r = -(self.last_cost + self.prev_switch_cost)
            self.A += np.outer(x, x)
            self.b += r * x
        if self.current is None:                       # shared cold start
            self.current = dominant(counts)
            self.prev_state, self.prev_x, self.prev_switch_cost = self.current, self._x(counts, self.current, None), 0.0
            self.prev_x[-1] = 1.0
            return INDEX_FOR[self.current]
        Ainv = np.linalg.inv(self.A)
        theta = Ainv @ self.b
        best, best_v = self.current, None
        for s in STATES:
            x = self._x(counts, s, self.current)
            v = theta @ x + self.alpha * np.sqrt(max(x @ Ainv @ x, 0.0))
            if best_v is None or v > best_v + 1e-9:
                best, best_v = s, v
        switched = best != self.current
        self.prev_x = self._x(counts, best, self.current)
        self.prev_state = best
        self.prev_switch_cost = 0.0
        self.current = best
        self._switched = switched
        return INDEX_FOR[best] if best is not None else None

    def observe_reconfig(self, build_ms, drop_ms):  # noqa: F811  (keep the cost of the switch for the update)
        super().observe_reconfig(build_ms, drop_ms)
        self.prev_switch_cost = build_ms + drop_ms
