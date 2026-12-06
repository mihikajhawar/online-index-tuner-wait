"""Synthetic student database and drifting SQL workloads for the index-adaptation study.

Everything here is deterministic given a seed. No real or identifiable student data is used.
"""
from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass, asdict, field

import numpy as np

# ---------------------------------------------------------------------------
# Schema, query templates and candidate indexes
# ---------------------------------------------------------------------------

N_DEPARTMENTS = 40
DEPARTMENTS = [f"D{i:02d}" for i in range(N_DEPARTMENTS)]

SCHEMA = """
CREATE TABLE student (
    student_id    INTEGER PRIMARY KEY,
    department    TEXT    NOT NULL,
    academic_year INTEGER NOT NULL,
    cgpa          REAL    NOT NULL,
    attendance    REAL    NOT NULL
);
"""

# Three query templates. Each is served by exactly one single-column B-tree index.
TEMPLATES = ("dept", "cgpa", "att")

TEMPLATE_SQL = {
    # equality on department, combined with academic_year (served by idx_dept)
    "dept": "SELECT COUNT(*), AVG(cgpa) FROM student WHERE department = ? AND academic_year = ?",
    # narrow range on cgpa (served by idx_cgpa)
    "cgpa": "SELECT COUNT(*), AVG(attendance) FROM student WHERE cgpa BETWEEN ? AND ?",
    # narrow range on attendance (served by idx_att)
    "att": "SELECT COUNT(*), AVG(cgpa) FROM student WHERE attendance BETWEEN ? AND ?",
}

INDEX_FOR = {"dept": "idx_dept", "cgpa": "idx_cgpa", "att": "idx_att"}
TEMPLATE_FOR = {v: k for k, v in INDEX_FOR.items()}
INDEX_DDL = {
    "idx_dept": "CREATE INDEX idx_dept ON student(department)",
    "idx_cgpa": "CREATE INDEX idx_cgpa ON student(cgpa)",
    "idx_att": "CREATE INDEX idx_att ON student(attendance)",
}

CGPA_MEAN, CGPA_SD = 7.2, 1.1
CGPA_WIDTH = 0.04      # width of a cgpa range predicate (cgpa scale 4-10)
ATT_WIDTH = 0.4        # width of an attendance range predicate (attendance scale 30-100)


# ---------------------------------------------------------------------------
# Data generation
# ---------------------------------------------------------------------------

def generate_students(n_rows: int, seed: int):
    """Return a list of row tuples. Rows are inserted in random order, so no
    column is physically clustered and a predicate without an index needs a full scan."""
    rng = np.random.default_rng(seed)
    # skewed (Zipf-like) department sizes: largest ~6%, smallest ~1% of students
    w = 1.0 / np.arange(1, N_DEPARTMENTS + 1) ** 0.8
    w = w / w.sum()
    dept = rng.choice(N_DEPARTMENTS, size=n_rows, p=w)
    year = rng.choice([1, 2, 3, 4, 5], size=n_rows, p=[0.27, 0.25, 0.23, 0.20, 0.05])
    cgpa = np.round(np.clip(rng.normal(CGPA_MEAN, CGPA_SD, n_rows), 4.0, 10.0), 2)
    att = np.round(np.clip(100 * rng.beta(8, 2, n_rows), 30.0, 100.0), 1)
    return [
        (i + 1, DEPARTMENTS[dept[i]], int(year[i]), float(cgpa[i]), float(att[i]))
        for i in range(n_rows)
    ]


def build_database(path: str, n_rows: int, seed: int) -> None:
    """Create a SQLite file holding the student table (primary key only, no secondary indexes)."""
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO student VALUES (?,?,?,?,?)", generate_students(n_rows, seed))
    con.commit()
    con.close()


# ---------------------------------------------------------------------------
# Workload generation
# ---------------------------------------------------------------------------

@dataclass
class WorkloadConfig:
    n_windows: int = 40            # observation windows per workload
    window_size: int = 50          # queries per window (2,000 queries total by default)
    dominant_share: float = 0.8    # share of the dominant template in a window's mixture
    drift_window: int = 20         # abrupt drift: first window of the new regime
    gradual_start: int = 12        # gradual drift: mixture starts moving here ...
    gradual_end: int = 28          # ... and finishes here (crossover at the midpoint, window 20)
    burst_prob: float = 0.30       # chance that a (non-burst) window starts a transient burst
    burst_len_probs: tuple = (0.6, 0.4)  # burst lasts 1 window w.p. 0.6, 2 windows w.p. 0.4
    quiet_prefix: int = 2          # first windows are never bursts (gives every method the same start)
    burst_gap: int = 1             # regime windows required after a burst before the next can start.
                                   # The *_chained workloads use 0: bursts may follow each other directly,
                                   # so one off-regime template can dominate 3-4 consecutive windows.

    def to_dict(self):
        return asdict(self)


def _mixture(dominant: str, share: float) -> np.ndarray:
    p = np.full(len(TEMPLATES), (1 - share) / (len(TEMPLATES) - 1))
    p[TEMPLATES.index(dominant)] = share
    return p


def regime_schedule(kind: str, cfg: WorkloadConfig, rng: np.random.Generator):
    """Per-window description: mixture probabilities, the persistent regime
    (the template a hindsight oracle should index), and whether the window is a transient burst."""
    chained = kind.endswith("_chained")
    kind = kind.replace("_chained", "")
    gap = 0 if chained else cfg.burst_gap
    # noisy_drift_L<n>: every burst lasts exactly n windows; the start probability is scaled to
    # 0.42 / n so the expected share of burst windows stays at ~30%, as in noisy_drift.
    fixed_len = None
    burst_prob = cfg.burst_prob
    if kind.startswith("noisy_drift_L"):
        fixed_len = int(kind[len("noisy_drift_L"):])
        burst_prob = 0.42 / fixed_len
        kind = "noisy_drift"
    sched = []
    burst_left, burst_tpl, gap_left = 0, None, 0
    for w in range(cfg.n_windows):
        if kind == "stable":
            regime = "dept"
            probs = _mixture("dept", cfg.dominant_share)
        elif kind in ("abrupt", "noisy_drift"):
            regime = "dept" if w < cfg.drift_window else "cgpa"
            probs = _mixture(regime, cfg.dominant_share)
        elif kind == "gradual":
            a = np.clip((w - cfg.gradual_start) / (cfg.gradual_end - cfg.gradual_start), 0.0, 1.0)
            probs = (1 - a) * _mixture("dept", cfg.dominant_share) + a * _mixture("cgpa", cfg.dominant_share)
            regime = "dept" if a < 0.5 else "cgpa"
        elif kind == "noisy":
            regime = "dept"
            probs = _mixture("dept", cfg.dominant_share)
        else:
            raise ValueError(kind)

        is_burst = False
        if kind in ("noisy", "noisy_drift") and w >= cfg.quiet_prefix:
            if burst_left == 0 and gap_left > 0:
                gap_left -= 1                      # forced regime window after a burst
            elif burst_left == 0 and rng.random() < burst_prob:
                burst_left = 1 + int(rng.random() >= cfg.burst_len_probs[0])
                if fixed_len is not None:
                    burst_left = fixed_len
                others = [t for t in TEMPLATES if t != regime]
                burst_tpl = others[rng.integers(len(others))]
            if burst_left > 0:
                is_burst = True
                probs = _mixture(burst_tpl, cfg.dominant_share)
                burst_left -= 1
                if burst_left == 0:
                    gap_left = gap
        sched.append({"window": w, "regime": regime, "is_burst": is_burst,
                      "probs": probs.tolist(),
                      "burst_template": burst_tpl if is_burst else None})
    return sched


def _params(template: str, rng: np.random.Generator):
    if template == "dept":
        return (DEPARTMENTS[rng.integers(N_DEPARTMENTS)], int(rng.integers(1, 5)))
    if template == "cgpa":
        c = float(np.clip(rng.normal(CGPA_MEAN, CGPA_SD), 4.5, 9.8))
        return (round(c - CGPA_WIDTH / 2, 3), round(c + CGPA_WIDTH / 2, 3))
    if template == "att":
        c = float(np.clip(100 * rng.beta(8, 2), 40.0, 99.5))
        return (round(c - ATT_WIDTH / 2, 2), round(c + ATT_WIDTH / 2, 2))
    raise ValueError(template)


def generate_workload(kind: str, cfg: WorkloadConfig, seed: int):
    """Return (windows, schedule). windows[w] is a list of (template, params)."""
    rng = np.random.default_rng(_kind_seed(kind, seed))
    sched = regime_schedule(kind, cfg, rng)
    windows = []
    for s in sched:
        counts = rng.multinomial(cfg.window_size, s["probs"])
        tpls = [t for t, c in zip(TEMPLATES, counts) for _ in range(c)]
        rng.shuffle(tpls)
        windows.append([(t, _params(t, rng)) for t in tpls])
    return windows, sched


def _kind_seed(kind: str, seed: int):
    # stable, platform-independent seed per (workload kind, seed); Python's hash() is salted
    if kind.startswith("noisy_drift_L"):
        return np.random.SeedSequence([seed, 53, int(kind[len("noisy_drift_L"):])])
    code = {"stable": 11, "abrupt": 23, "gradual": 37, "noisy": 41, "noisy_drift": 53,
            "noisy_chained": 41, "noisy_drift_chained": 53}[kind]
    return np.random.SeedSequence([seed, code])


def change_points(sched):
    """Windows where the persistent regime changes (used for adaptation delay)."""
    return [s["window"] for i, s in enumerate(sched) if i > 0 and s["regime"] != sched[i - 1]["regime"]]
