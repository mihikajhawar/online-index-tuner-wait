"""Index adaptation policies.

Every policy sees only the per-template query counts of the window that just finished
(plus, for the cost-amortized policy, offline calibration estimates) and returns the name of
the single secondary index that should exist during the next window (or None).
The index budget is one secondary index.
"""
from __future__ import annotations

from workload_generator import TEMPLATES, INDEX_FOR


def dominant(counts: dict, prefer: str | None = None) -> str:
    """Template with the most queries in the window. Ties keep `prefer` if it is among them,
    otherwise the first template in TEMPLATES order (deterministic)."""
    best = max(counts.values())
    tied = [t for t in TEMPLATES if counts.get(t, 0) == best]
    if prefer in tied:
        return prefer
    return tied[0]


class Policy:
    name = "policy"

    def reset(self):
        pass

    # Optional feedback hooks, called by the executor with this run's own measurements.
    def observe_queries(self, window, obs):
        """obs: list of (template, latency_ms, served_by_index) for the window just executed."""
        pass

    def observe_reconfig(self, build_ms, drop_ms):
        pass

    def observe(self, window: int, counts: dict) -> str | None:
        raise NotImplementedError


class NoIndex(Policy):
    name = "NoIndex"

    def observe(self, window, counts):
        return None


class Fixed(Policy):
    """Method A: choose the index for the dominant template of the first window, never change."""
    name = "Fixed"

    def reset(self):
        self.choice = None

    def observe(self, window, counts):
        if self.choice is None:
            self.choice = dominant(counts)
        return INDEX_FOR[self.choice]


class Immediate(Policy):
    """Method B: index the dominant template of the last window, switching as soon as it changes."""
    name = "Immediate"

    def reset(self):
        self.current = None

    def observe(self, window, counts):
        self.current = dominant(counts, prefer=self.current)
        return INDEX_FOR[self.current]


class Sustained(Policy):
    """Method C (studied policy): switch only after the same challenger template has led the
    current one by at least `delta` (share points) for `k` consecutive windows.

    k = 1, delta = 0 reduces exactly to Immediate (checked in tests).
    """

    def __init__(self, k: int = 3, delta: float = 0.2, name: str | None = None):
        self.k, self.delta = k, delta
        self.name = name or f"Sustained(k={k},d={delta})"

    def reset(self):
        self.current, self.challenger, self.streak = None, None, 0

    def observe(self, window, counts):
        total = sum(counts.values()) or 1
        dom = dominant(counts, prefer=self.current)
        if self.current is None:            # cold start: nothing to protect yet
            self.current = dom
            return INDEX_FOR[dom]
        if dom == self.current:
            self.challenger, self.streak = None, 0
            return INDEX_FOR[self.current]
        margin = (counts.get(dom, 0) - counts.get(self.current, 0)) / total
        if margin >= self.delta:
            if dom == self.challenger:
                self.streak += 1
            else:
                self.challenger, self.streak = dom, 1
        else:
            self.challenger, self.streak = None, 0
        if self.streak >= self.k:
            self.current, self.challenger, self.streak = dom, None, 0
        return INDEX_FOR[self.current]


class CostAmortized(Policy):
    """Method D (comparison policy, inspired by ski-rental / work-function reasoning, NOT an
    implementation of WFIT): keep a CUSUM-style accumulated regret R_c for every alternative c,

        R_c <- max(0, R_c + n_c * save_c - n_cur * save_cur)

    where n_t is the window's query count for template t and save_t is the calibrated time an
    index saves per query of t. Switch to c when R_c >= beta * (build_c + drop_cost).
    beta = 0 removes the build-cost term (ablation).
    """

    def __init__(self, est: dict, beta: float = 1.0, name: str | None = None):
        self.est, self.beta = est, beta
        self.name = name or f"CostAmortized(b={beta})"

    def reset(self):
        self.current = None
        self.R = {t: 0.0 for t in TEMPLATES}

    def observe(self, window, counts):
        save = self.est["save_ms"]
        if self.current is None:
            self.current = dominant(counts)
            return INDEX_FOR[self.current]
        cur_val = counts.get(self.current, 0) * save[self.current]
        for t in TEMPLATES:
            if t == self.current:
                continue
            self.R[t] = max(0.0, self.R[t] + counts.get(t, 0) * save[t] - cur_val)
        cand = max((t for t in TEMPLATES if t != self.current), key=lambda t: self.R[t])
        threshold = self.beta * (self.est["build_ms"][cand] + self.est["drop_ms"])
        if self.R[cand] > 0 and self.R[cand] >= threshold:
            self.current = cand
            self.R = {t: 0.0 for t in TEMPLATES}
        return INDEX_FOR[self.current]


class CostAmortizedOnline(CostAmortized):
    """Matched-information variant of D: the same decision rule, but every estimate comes only from
    this run's own measurements; no offline calibration.

    * scan_ms[t]: running mean of t's latency when t had no index.
    * idx_ms[t]:  running mean of t's latency when served by its index; before t has ever been served,
                  the pooled mean of all served queries so far (same table, similar selectivity).
    * build_ms:   running mean of builds observed in this run (one build always happens after window 0,
                  before the first possible switch); drop_ms: running mean of observed drops, 0 until
                  the first drop has been observed.
    """

    def __init__(self, beta: float = 1.0, name: str | None = None):
        super().__init__(est=None, beta=beta, name=name or f"CostAmortizedOnline(b={beta})")

    def reset(self):
        super().reset()
        self.sums = {(t, s): [0.0, 0] for t in TEMPLATES for s in (0, 1)}
        self.builds, self.drops = [], []

    def observe_queries(self, window, obs):
        for t, ms, served in obs:
            acc = self.sums[(t, int(served))]
            acc[0] += ms
            acc[1] += 1

    def observe_reconfig(self, build_ms, drop_ms):
        if build_ms > 0:
            self.builds.append(build_ms)
        if drop_ms > 0:
            self.drops.append(drop_ms)

    def _estimates(self):
        pooled_s = sum(self.sums[(t, 1)][0] for t in TEMPLATES)
        pooled_n = sum(self.sums[(t, 1)][1] for t in TEMPLATES)
        pooled = pooled_s / pooled_n if pooled_n else 0.0
        save = {}
        for t in TEMPLATES:
            ss, sn = self.sums[(t, 0)]
            scan = ss / sn if sn else 0.0
            is_, in_ = self.sums[(t, 1)]
            idx = is_ / in_ if in_ else pooled
            save[t] = max(0.0, scan - idx)
        build = sum(self.builds) / len(self.builds) if self.builds else 0.0
        drop = sum(self.drops) / len(self.drops) if self.drops else 0.0
        return {"save_ms": save, "build_ms": {t: build for t in TEMPLATES}, "drop_ms": drop}

    def observe(self, window, counts):
        self.est = self._estimates()
        return super().observe(window, counts)


class APSC(CostAmortizedOnline):
    """Adaptive-Persistence Sustained Change (APSC), the policy proposed in this study.

    Switching works like Sustained with delta = 0: a challenger template must dominate k consecutive windows.
    Unlike Sustained, k is re-chosen after every window from two things the policy learns during the run:

    1. Transient lengths. From the sequence of dominant templates it records every completed transient: a run of
       L windows of template X between two windows of the home template Y (pattern Y, X x L, Y), where the home
       template is the most frequent dominant template of the last `home_window` windows. It keeps the last
       `history` transients, and counts a run of more than `kmax` windows that has not reverted as persistent.
    2. Costs, learned online exactly as in CostAmortizedOnline (no offline calibration): s = build + drop, and
       g = the mean per-window regret of a transient window, n_X * save_X - n_Y * save_Y.

    Following a transient of length L with threshold k (k <= L) serves L - k of its windows, costs one switch in
    and one switch back (2s), and leaves the burst's index in place for k windows after the old template returns.
    Relative to ignoring it, that costs (2k - L) * g + 2s; a transient shorter than k costs nothing extra.
    A persistent change costs k * g for threshold k (k windows of late adaptation). APSC chooses
        k* = argmin_k  sum_transients [ L >= k ] * ((2k - L) * g + 2s)  +  sum_persistent k * g
    over k in 1..kmax, smallest k on ties. With no completed transient yet, it uses k0.
    With use_cost=False (ablation), it uses k = 1 + the longest recorded transient instead (filter everything seen).

    Parameters were fixed before any APSC run: kmax = 6, k0 = 2, history = 8, home_window = 20.
    """

    def __init__(self, kmax: int = 6, k0: int = 2, history: int = 8, home_window: int = 20, use_cost: bool = True,
                 name: str | None = None):
        super().__init__(beta=1.0, name=name or ("APSC" if use_cost else "APSC: no cost model"))
        self.kmax, self.k0, self.history, self.use_cost = kmax, k0, history, use_cost
        self.home_window = home_window

    def reset(self):
        super().reset()
        self.dom_hist = []          # (dominant template, counts) per window
        self.transients = []        # (length L, mean per-window regret g)
        self.persistent = 0
        self.counted_persistent = set()
        self.challenger, self.streak = None, 0
        self.k = self.k0
        self.k_trace = []

    def _gain(self, counts, x, y, save):
        return counts.get(x, 0) * save[x] - counts.get(y, 0) * save[y]

    def _update_history(self, est):
        h = [d for d, _ in self.dom_hist]
        n = len(h)
        if n >= 3 and h[-1] != h[-2]:
            x, j = h[-2], n - 2
            while j - 1 >= 0 and h[j - 1] == x:
                j -= 1
            L = n - 1 - j
            recent = h[max(0, n - self.home_window):n]
            home = max(TEMPLATES, key=lambda t: (recent.count(t), t == h[-1]))
            if j - 1 >= 0 and h[j - 1] == h[-1] == home and L <= self.kmax:
                y = h[-1]
                g = sum(self._gain(c, x, y, est["save_ms"]) for _, c in self.dom_hist[j:n - 1]) / L
                self.transients.append((L, max(g, 0.0)))
                self.transients = self.transients[-self.history:]
        # a run longer than kmax that has not reverted counts once as a persistent change
        if n >= self.kmax + 2:
            x = h[-1]
            run = 1
            while run < n and h[n - 1 - run] == x:
                run += 1
            if run == self.kmax + 1 and n - run - 1 >= 0 and h[n - run - 1] != x:
                start = n - run
                if start not in self.counted_persistent:
                    self.counted_persistent.add(start)
                    self.persistent += 1

    def _choose_k(self, est):
        if not self.transients:
            return self.k0
        if not self.use_cost:
            return min(self.kmax, 1 + max(L for L, _ in self.transients))
        g = sum(gg for _, gg in self.transients) / len(self.transients)
        s = sum(est["build_ms"].values()) / len(est["build_ms"]) + est["drop_ms"]
        best_k, best_c = None, None
        for k in range(1, self.kmax + 1):
            c = sum((2 * k - L) * g + 2 * s for L, _ in self.transients if L >= k) + self.persistent * k * g
            if best_c is None or c < best_c - 1e-9:
                best_k, best_c = k, c
        return best_k

    def observe(self, window, counts):
        est = self._estimates()
        dom = dominant(counts, prefer=self.current)
        self.dom_hist.append((dom, dict(counts)))
        self._update_history(est)
        self.k = self._choose_k(est)
        self.k_trace.append(self.k)
        if self.current is None:
            self.current = dom
            return INDEX_FOR[dom]
        if dom == self.current:
            self.challenger, self.streak = None, 0
            return INDEX_FOR[self.current]
        if dom == self.challenger:
            self.streak += 1
        else:
            self.challenger, self.streak = dom, 1
        if self.streak >= self.k:
            self.current, self.challenger, self.streak = dom, None, 0
        return INDEX_FOR[self.current]


class WorkFunction(CostAmortizedOnline):
    """Baseline W: the work function algorithm (WFA) for metrical task systems, the decision core of WFIT
    (Schnaitter & Polyzotis, PVLDB 2012). With three candidate indexes and a budget of one, WFIT's candidate
    selection and partitioning are trivial, so the remaining decision rule is plain WFA over the four
    configurations S = {none, idx_dept, idx_cgpa, idx_att}.

    * Task cost of window t in configuration s: sum over templates of n_t * (idx_t if s serves t else scan_t),
      with costs learned online from this run's own measurements, exactly as in CostAmortizedOnline.
    * Transition cost d(s, s'): build cost of s' (if s' is an index and differs from s) plus the drop cost
      (if s is an index and differs from s').
    * Work function: w_0(s) = d(none, s); after window t,
          w_t(s) = min_{s'} [ w_{t-1}(s') + task_t(s') + d(s', s) ].
      The work function is recomputed from the whole history with the current estimates each window.
    * Next configuration: argmin_s [ w_t(s) + d(s, current) ] (the standard WFA rule; note the direction of d,
      which matters because builds cost more than drops), ties keep the current configuration.
    * Cold start as for every adaptive policy: the dominant template of window 0 is indexed first.
    Not the full WFIT system (no candidate mining, no DBA feedback); a faithful WFA for this design space.
    """

    def __init__(self, name: str | None = None):
        super().__init__(beta=1.0, name=name or "WFA (WFIT core)")

    def reset(self):
        super().reset()
        self.history = []

    def _d(self, a, b, est):
        if a == b:
            return 0.0
        c = 0.0
        if a is not None:
            c += est["drop_ms"]
        if b is not None:
            c += est["build_ms"][b]
        return c

    def _task(self, counts, s, est, scan, idx):
        return sum(counts.get(t, 0) * (idx[t] if s == t else scan[t]) for t in TEMPLATES)

    def observe(self, window, counts):
        est = self._estimates()
        self.history.append(dict(counts))
        if self.current is None and len(self.history) == 1:
            # cold start shared by every adaptive policy: index the dominant template after window 0
            # (this is also what gives the policy its first measured build cost)
            self.current = dominant(counts)
            return INDEX_FOR[self.current]
        # per-template scan / indexed latency estimates (same sources as save_ms)
        pooled_s = sum(self.sums[(t, 1)][0] for t in TEMPLATES)
        pooled_n = sum(self.sums[(t, 1)][1] for t in TEMPLATES)
        pooled = pooled_s / pooled_n if pooled_n else 0.0
        scan, idx = {}, {}
        for t in TEMPLATES:
            ss, sn = self.sums[(t, 0)]
            is_, in_ = self.sums[(t, 1)]
            idx[t] = is_ / in_ if in_ else pooled
            scan[t] = ss / sn if sn else idx[t]     # never scanned: no evidence of any saving
        states = [None, *TEMPLATES]
        w = {s: self._d(None, s, est) for s in states}
        for c in self.history:
            task = {s: self._task(c, s, est, scan, idx) for s in states}
            prev = w
            w = {s: min(prev[p] + task[p] + self._d(p, s, est) for p in states) for s in states}
        cur = self.current
        score = {s: w[s] + self._d(s, cur, est) for s in states}
        lo = min(score.values())
        cands = [s for s in states if score[s] <= lo + 1e-6]
        # standard WFA tie rule: among minimisers, prefer a configuration whose work function was reached by
        # staying in it (w_t(s) = w_{t-1}(s) + task_t(s)); then prefer the current configuration
        stay = [s for s in cands if abs(w[s] - (prev[s] + task[s])) <= 1e-6]
        pool = stay or cands
        best = cur if cur in pool else pool[0]
        self.current = best
        return INDEX_FOR[best] if best is not None else None


class Oracle(Policy):
    """"Regime Oracle" in the paper. Reference only (not deployable), and NOT a lower bound on cost:
    it knows the generator's persistent regime schedule
    (but not individual queries) and switches at the true change point with zero delay.
    It ignores transient bursts by construction."""
    name = "Oracle"

    def __init__(self, schedule):
        self.schedule = schedule

    def observe(self, window, counts):
        nxt = min(window + 1, len(self.schedule) - 1)
        return INDEX_FOR[self.schedule[nxt]["regime"]]
