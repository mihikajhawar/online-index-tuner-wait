"""Sanity checks: Sustained(k=1, delta=0) must make exactly the same decisions as Immediate,
and the workload generator must be deterministic."""
import numpy as np
import index_policy as ip
from workload_generator import WorkloadConfig, generate_workload, TEMPLATES

def decisions(policy, windows):
    policy.reset()
    out = []
    for w, q in enumerate(windows):
        counts = {t: 0 for t in TEMPLATES}
        for t, _ in q:
            counts[t] += 1
        out.append(policy.observe(w, counts))
    return out

def test_equivalence():
    for kind in ("stable", "abrupt", "gradual", "noisy", "noisy_drift"):
        for seed in range(20):
            win, _ = generate_workload(kind, WorkloadConfig(), seed)
            assert decisions(ip.Immediate(), win) == decisions(ip.Sustained(1, 0.0), win), (kind, seed)

def test_determinism():
    a, sa = generate_workload("noisy_drift", WorkloadConfig(), 3)
    b, sb = generate_workload("noisy_drift", WorkloadConfig(), 3)
    assert a == b and sa == sb

if __name__ == "__main__":
    test_equivalence(); test_determinism(); print("all policy tests passed")


def test_online_matches_offline_with_same_estimates():
    """CostAmortizedOnline must reduce to CostAmortized when its learned estimates equal the offline ones."""
    est = {"save_ms": {"dept": 4.4, "cgpa": 4.8, "att": 5.1}, "build_ms": {"dept": 60, "cgpa": 60, "att": 60},
           "drop_ms": 11.0}
    on = ip.CostAmortizedOnline(1.0)
    on.reset()
    on._estimates = lambda: est
    win, _ = generate_workload("noisy_drift", WorkloadConfig(), 0)
    assert decisions(ip.CostAmortized(est, 1.0), win) == decisions_keep(on, win)


def decisions_keep(policy, windows):
    out = []
    for w, q in enumerate(windows):
        counts = {t: 0 for t in TEMPLATES}
        for t, _ in q:
            counts[t] += 1
        out.append(policy.observe(w, counts))
    return out


if __name__ == "__main__":
    test_online_matches_offline_with_same_estimates(); print("online/offline equivalence test passed")


def _run_counts(policy, seq):
    """Feed a sequence of dominant templates (50-query windows, 80/10/10) with fixed learned costs."""
    from workload_generator import TEMPLATES as T
    policy.reset()
    est = {"save_ms": {t: 4.5 for t in T}, "build_ms": {t: 60.0 for t in T}, "drop_ms": 11.0}
    policy._estimates = lambda: est
    out = []
    for w, d in enumerate(seq):
        counts = {t: (40 if t == d else 5) for t in T}
        out.append(policy.observe(w, counts))
    return out


def test_apsc_learns_threshold():
    """Bursts of 1 window -> APSC learns k = 2 and ignores them; bursts of 4 windows -> k = 1 (follow)."""
    one = ["dept"] * 4 + sum((["cgpa"] + ["dept"] * 3 for _ in range(6)), [])
    p = ip.APSC(); _run_counts(p, one)
    assert p.k == 2, p.k_trace
    four = ["dept"] * 4 + sum((["att"] * 4 + ["dept"] * 4 for _ in range(4)), [])
    p = ip.APSC(); _run_counts(p, four)
    assert p.k == 1, p.k_trace
    p = ip.APSC(use_cost=False); _run_counts(p, four)
    assert p.k == 5, p.k_trace


if __name__ == "__main__":
    test_apsc_learns_threshold(); print("APSC threshold-learning test passed")


def _simulate(policy, seq, scan=5.0, idx=0.6, build=60.0, drop=11.0):
    """Feed dominant-template sequence with synthetic per-query latencies and reconfiguration costs."""
    from workload_generator import TEMPLATES as T, INDEX_FOR as IF
    policy.reset()
    cur, out = None, []
    for w, d in enumerate(seq):
        counts = {t: (40 if t == d else 5) for t in T}
        obs = [(t, idx if cur == IF[t] else scan, cur == IF[t]) for t in T for _ in range(counts[t])]
        policy.observe_queries(w, obs)
        nxt = policy.observe(w, counts)
        b = build if (nxt != cur and nxt is not None) else 0.0
        dr = drop if (nxt != cur and cur is not None) else 0.0
        policy.observe_reconfig(b, dr)
        cur = nxt
        out.append(nxt)
    return out


def test_wfa_basic():
    """WFA builds the dominant index after window 0, keeps it on a stable workload, and follows an abrupt change."""
    out = _simulate(ip.WorkFunction(), ["dept"] * 12)
    assert set(out) == {"idx_dept"}, out
    out = _simulate(ip.WorkFunction(), ["dept"] * 10 + ["cgpa"] * 10)
    assert out[-1] == "idx_cgpa" and out.index("idx_cgpa") <= 12, out


if __name__ == "__main__":
    test_wfa_basic(); print("WFA basic test passed")
    print("WFA on 1-window bursts:", _simulate(ip.WorkFunction(), ["dept"] * 4 + ["cgpa"] + ["dept"] * 3 + ["att"] + ["dept"] * 3))
