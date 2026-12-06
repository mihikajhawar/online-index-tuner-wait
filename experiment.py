"""Run the index-adaptation experiments on a real SQLite database.

Usage (from this folder):
    python experiment.py --phase all            # everything (~1 h on a 2-vCPU machine)
    python experiment.py --phase main --seeds 3 # quicker subset
Phases: plans, insert, main, ablation, size, noise, replication, fairness, burstlen, apsc, v2, all
Results are appended to results/*.csv and are resumable (finished runs are skipped).
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import platform
import shutil
import sqlite3
import statistics
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

import index_policy as ip
from workload_generator import (INDEX_DDL, INDEX_FOR, TEMPLATE_FOR, TEMPLATE_SQL, TEMPLATES,
                                WorkloadConfig, _params, build_database, change_points,
                                generate_students, generate_workload)

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
DBDIR = Path(tempfile.gettempdir()) / "idxdrift_db"
CACHE_KIB = 65536          # SQLite page cache (64 MiB): the table stays in memory after warm-up
WORKLOADS = ("stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_chained", "noisy_drift_chained")
ABLATION_WORKLOADS = ("abrupt", "gradual", "noisy", "noisy_drift", "noisy_drift_chained")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def connect(path):
    con = sqlite3.connect(path, isolation_level=None)  # autocommit: each DDL commits on its own
    con.execute(f"PRAGMA cache_size=-{CACHE_KIB}")
    return con


def warm_up(con):
    for _ in range(2):
        con.execute("SELECT COUNT(*), AVG(cgpa), AVG(attendance), MAX(department) FROM student").fetchall()


def page_bytes(con):
    pc = con.execute("PRAGMA page_count").fetchone()[0]
    ps = con.execute("PRAGMA page_size").fetchone()[0]
    return pc * ps


def timed(con, sql, params=()):
    t0 = time.perf_counter_ns()
    con.execute(sql, params).fetchall()
    return (time.perf_counter_ns() - t0) / 1e6  # ms


def _row_count(path):
    try:
        con = sqlite3.connect(str(path))
        n = con.execute("SELECT COUNT(*) FROM student").fetchone()[0]
        con.close()
        return n
    except sqlite3.Error:
        return -1


def base_db(n_rows, seed):
    """Build the seeded base database atomically (temp file + rename) and verify its row count, so an
    interrupted build can never be reused. (An interrupted build once left an empty database for seed 102;
    its runs were discarded and re-run.)"""
    DBDIR.mkdir(parents=True, exist_ok=True)
    path = DBDIR / f"base_n{n_rows}_s{seed}.db"
    if path.exists() and _row_count(path) == n_rows:
        return path
    tmp = DBDIR / f"base_n{n_rows}_s{seed}.db.building"
    build_database(str(tmp), n_rows, seed)
    if _row_count(tmp) != n_rows:
        raise RuntimeError(f"database build for n={n_rows}, seed={seed} produced {_row_count(tmp)} rows")
    os.replace(tmp, path)
    return path


def fresh_copy(base_path, tag):
    dst = DBDIR / f"work_{tag}.db"
    shutil.copyfile(base_path, dst)
    return dst


def environment():
    return {
        "python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version,
        "platform": platform.platform(), "machine": platform.machine(),
        "processor": platform.processor() or "unknown", "cpu_count": os.cpu_count(),
        "numpy": np.__version__, "pandas": pd.__version__,
        "cache_kib": CACHE_KIB, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def append_csv(df, name):
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / name
    df.to_csv(path, mode="a", header=not path.exists(), index=False)


def done_keys(name, cols):
    path = RESULTS / name
    if not path.exists():
        return set()
    d = pd.read_csv(path, usecols=cols)
    return set(map(tuple, d[cols].astype(str).values))


# ---------------------------------------------------------------------------
# calibration (offline what-if estimates used only by CostAmortized) + query plans
# ---------------------------------------------------------------------------

def calibrate(base_path, seed, n_queries=40, reps=3):
    rng = np.random.default_rng([seed, 999])
    path = fresh_copy(base_path, f"calib_{seed}")
    con = connect(str(path))
    warm_up(con)
    scan = {t: statistics.median(timed(con, TEMPLATE_SQL[t], _params(t, rng)) for _ in range(n_queries))
            for t in TEMPLATES}
    build, size, idxlat, drop = {}, {}, {}, []
    for t in TEMPLATES:
        idx = INDEX_FOR[t]
        b = []
        for _ in range(reps):
            before = page_bytes(con)
            t0 = time.perf_counter_ns(); con.execute(INDEX_DDL[idx]); b.append((time.perf_counter_ns() - t0) / 1e6)
            size[t] = page_bytes(con) - before
            idxlat[t] = statistics.median(timed(con, TEMPLATE_SQL[t], _params(t, rng)) for _ in range(n_queries))
            t0 = time.perf_counter_ns(); con.execute(f"DROP INDEX {idx}"); drop.append((time.perf_counter_ns() - t0) / 1e6)
            con.execute("VACUUM")  # return freed pages so the next size measurement starts clean
            warm_up(con)
        build[t] = statistics.median(b)
    con.close(); os.remove(path)
    return {"scan_ms": scan, "idx_ms": idxlat,
            "save_ms": {t: max(0.0, scan[t] - idxlat[t]) for t in TEMPLATES},
            "build_ms": build, "drop_ms": statistics.median(drop), "index_bytes": size}


def plan_check(n_rows=100_000, seed=0):
    """EXPLAIN QUERY PLAN for each template under each single-index configuration,
    without and with ANALYZE statistics."""
    base = base_db(n_rows, seed)
    rng = np.random.default_rng(1)
    rows = []
    for stats in (False, True):
        for idx in [None, *INDEX_DDL]:
            path = fresh_copy(base, "plans")
            con = connect(str(path))
            if idx:
                con.execute(INDEX_DDL[idx])
            if stats:
                con.execute("ANALYZE")
            for t in TEMPLATES:
                plan = con.execute("EXPLAIN QUERY PLAN " + TEMPLATE_SQL[t], _params(t, rng)).fetchall()
                detail = " | ".join(r[-1] for r in plan)
                rows.append({"analyze": stats, "index": idx or "none", "template": t, "plan": detail,
                             "uses_own_index": INDEX_FOR[t] in detail,
                             "full_scan": detail.startswith("SCAN")})
            con.close(); os.remove(path)
    df = pd.DataFrame(rows)
    RESULTS.mkdir(exist_ok=True)
    df.to_csv(RESULTS / "query_plans.csv", index=False)
    return df


def selectivity(n_rows=100_000, seed=0, n=400):
    """Measured fraction of rows matched by each template's predicate (mean over n random queries)."""
    base = base_db(n_rows, seed)
    con = connect(str(base))
    rng = np.random.default_rng(7)
    out = {}
    for t in TEMPLATES:
        cnt = [con.execute(TEMPLATE_SQL[t], _params(t, rng)).fetchone()[0] for _ in range(n)]
        out[t] = {"mean_rows": float(np.mean(cnt)), "mean_fraction": float(np.mean(cnt) / n_rows),
                  "median_rows": float(np.median(cnt))}
    con.close()
    return out


# ---------------------------------------------------------------------------
# one run = one (database copy, workload, policy)
# ---------------------------------------------------------------------------

def run_single(base_path, windows, sched, policy, tag):
    path = fresh_copy(base_path, tag)
    con = connect(str(path))
    warm_up(con)
    policy.reset()
    current = None
    win_rows, q_rows = [], []
    build_ms = drop_ms = pol_ms = 0.0
    creates = drops = spurious = 0
    n_w = len(windows)
    for w, queries in enumerate(windows):
        in_effect = current
        counts = {t: 0 for t in TEMPLATES}
        lat_sum = 0.0
        served = 0
        for t, p in queries:
            ms = timed(con, TEMPLATE_SQL[t], p)
            counts[t] += 1
            lat_sum += ms
            hit = in_effect == INDEX_FOR[t]
            served += hit
            q_rows.append((w, t, round(ms * 1000, 1), int(hit)))
        # feedback for policies that learn from their own measurements (not timed as policy cost;
        # the estimate computation itself happens inside observe() and is timed)
        policy.observe_queries(w, [(r[1], r[2] / 1000.0, bool(r[3])) for r in q_rows[-len(queries):]])
        b = d = 0.0
        if w < n_w - 1:                     # no reconfiguration after the final window
            t0 = time.perf_counter_ns()
            target = policy.observe(w, counts)
            pol_ms += (time.perf_counter_ns() - t0) / 1e6
            if target != current:
                if current is not None:
                    t0 = time.perf_counter_ns(); con.execute(f"DROP INDEX {current}")
                    d = (time.perf_counter_ns() - t0) / 1e6; drops += 1
                if target is not None:
                    t0 = time.perf_counter_ns(); con.execute(INDEX_DDL[target])
                    b = (time.perf_counter_ns() - t0) / 1e6; creates += 1
                    if target != INDEX_FOR[sched[w + 1]["regime"]]:
                        spurious += 1
                current = target
        policy.observe_reconfig(b, d)
        build_ms += b; drop_ms += d
        win_rows.append({"window": w, "index_in_effect": in_effect or "none",
                         "regime": sched[w]["regime"], "is_burst": sched[w]["is_burst"],
                         "query_ms": lat_sum, "build_ms": b, "drop_ms": d, "served": served,
                         **{f"n_{t}": counts[t] for t in TEMPLATES}})
    con.close(); os.remove(path)

    wdf = pd.DataFrame(win_rows)
    if hasattr(policy, "k_trace"):   # APSC: threshold chosen after each window (none after the last window)
        wdf["apsc_k"] = list(policy.k_trace) + [np.nan] * (len(wdf) - len(policy.k_trace))
    else:   # same columns for every method, so appended CSVs keep one schema
        wdf["apsc_k"] = np.nan
    total_q = wdf.query_ms.sum()
    cps = change_points(sched)
    delays = []
    for cp in cps:
        target = INDEX_FOR[sched[cp]["regime"]]
        ok = wdf[(wdf.window >= cp) & (wdf.index_in_effect == target)]
        delays.append(int(ok.window.min() - cp) if len(ok) else n_w - cp)
    qarr = np.array([r[2] for r in q_rows]) / 1000.0
    wins = np.array([r[0] for r in q_rows])
    m = {"total_query_ms": total_q, "build_ms": build_ms, "drop_ms": drop_ms, "policy_ms": pol_ms,
         "cumulative_ms": total_q + build_ms + drop_ms + pol_ms,
         "creates": creates, "drops": drops, "churn": creates + drops, "spurious_creates": spurious,
         "served_fraction": wdf.served.sum() / len(q_rows),
         "median_latency_ms": float(np.median(qarr)), "p95_latency_ms": float(np.percentile(qarr, 95)),
         "adaptation_delay_windows": delays[0] if delays else np.nan, "n_change_points": len(cps),
         "median_latency_pre_ms": np.nan, "median_latency_post_ms": np.nan, "mean_latency_post10_ms": np.nan}
    if cps:
        cp = cps[0]
        m["median_latency_pre_ms"] = float(np.median(qarr[wins < cp]))
        m["median_latency_post_ms"] = float(np.median(qarr[wins >= cp]))
        m["mean_latency_post10_ms"] = float(np.mean(qarr[(wins >= cp) & (wins < cp + 10)]))
    return m, wdf, q_rows


# ---------------------------------------------------------------------------
# method sets
# ---------------------------------------------------------------------------

def main_methods(est, sched):
    return [ip.NoIndex(), ip.Fixed(), ip.Immediate(), ip.Sustained(3, 0.2),
            ip.CostAmortized(est, 1.0), ip.Oracle(sched)]


def ablation_methods(est, sched):
    return [ip.Sustained(1, 0.2, "Sustained: no persistence (k=1,d=0.2)"),
            ip.Sustained(3, 0.0, "Sustained: no margin (k=3,d=0)"),
            # "neither component" (k=1, d=0) makes exactly Immediate's decisions (test_policies.py),
            # so Immediate's main-phase runs are used for that ablation cell.
            ip.Sustained(2, 0.2), ip.Sustained(4, 0.2), ip.Sustained(6, 0.2),
            ip.Sustained(3, 0.4),
            ip.CostAmortized(est, 0.0, "CostAmortized: no build cost (b=0)"),
            ip.CostAmortized(est, 4.0), ip.CostAmortized(est, 8.0), ip.CostAmortized(est, 16.0)]


def fairness_methods(est, sched):
    """Offline-calibrated D against the matched-information (online) D, with references."""
    return [ip.Immediate(), ip.Sustained(3, 0.2), ip.CostAmortized(est, 1.0), ip.CostAmortizedOnline(1.0),
            ip.CostAmortized(est, 8.0), ip.CostAmortizedOnline(8.0), ip.Oracle(sched)]


def burstlen_methods(est, sched):
    return [ip.Fixed(), ip.Immediate(), ip.Sustained(3, 0.2), ip.Sustained(6, 0.2),
            ip.CostAmortized(est, 8.0), ip.Oracle(sched)]


def apsc_methods(est, sched):
    return [ip.Immediate(), ip.Sustained(3, 0.2), ip.CostAmortized(est, 1.0), ip.CostAmortized(est, 8.0),
            ip.APSC(), ip.APSC(use_cost=False), ip.Oracle(sched)]


APSC_WORKLOADS = ("stable", "abrupt", "gradual", "noisy", "noisy_drift", "noisy_drift_chained",
                  "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3", "noisy_drift_L4", "noisy_drift_L5")


def v2_methods(est, sched):
    """Upgrade phase: the revised APSC (cautious start k0 = 3) and a work-function (WFIT-core) baseline."""
    return [ip.Immediate(), ip.Sustained(3, 0.2), ip.CostAmortized(est, 1.0), ip.CostAmortized(est, 8.0),
            ip.WorkFunction(), ip.APSC(), ip.APSC(k0=3, name="APSC-v2 (k0=3)"), ip.Oracle(sched)]


V2_WORKLOADS = ("stable", "abrupt", "gradual", "noisy", "noisy_drift",
                "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3", "noisy_drift_L5")


def compact_methods(est, sched):
    return [ip.Fixed(), ip.Immediate(), ip.Sustained(3, 0.2), ip.CostAmortized(est, 1.0), ip.Oracle(sched)]


# ---------------------------------------------------------------------------
# phases
# ---------------------------------------------------------------------------

def run_phase(phase, seeds, sizes, workloads, method_fn, cfg_fn, burst_probs=(None,)):
    runs_file, win_file, q_file = f"runs_{phase}.csv", f"windows_{phase}.csv", f"queries_{phase}.csv.gz"
    key_cols = ["n_rows", "workload", "burst_prob", "method", "seed"]
    done = done_keys(runs_file, key_cols)
    for n_rows in sizes:
        for seed in seeds:
            base = base_db(n_rows, seed)
            calib_path = RESULTS / f"calibration_n{n_rows}_s{seed}.json"
            if calib_path.exists():
                est = json.loads(calib_path.read_text())
            else:
                est = calibrate(base, seed)
                RESULTS.mkdir(exist_ok=True)
                calib_path.write_text(json.dumps(est, indent=1))
            for bp in burst_probs:
                for wl in workloads:
                    cfg = cfg_fn(bp)
                    windows, sched = generate_workload(wl, cfg, seed)
                    methods = method_fn(est, sched)
                    order = np.random.default_rng([seed, n_rows, 5]).permutation(len(methods))
                    for i in order:
                        pol = methods[i]
                        key = (str(n_rows), wl, str(cfg.burst_prob), pol.name, str(seed))
                        if key in done:
                            continue
                        m, wdf, q = run_single(base, windows, sched, pol, f"{phase}")
                        row = {"phase": phase, "n_rows": n_rows, "workload": wl, "burst_prob": cfg.burst_prob,
                               "method": pol.name, "seed": seed, **m}
                        append_csv(pd.DataFrame([row]), runs_file)
                        wdf.insert(0, "seed", seed); wdf.insert(0, "method", pol.name)
                        wdf.insert(0, "workload", wl); wdf.insert(0, "burst_prob", cfg.burst_prob)
                        wdf.insert(0, "n_rows", n_rows)
                        append_csv(wdf, win_file)
                        if phase == "main":
                            qdf = pd.DataFrame(q, columns=["window", "template", "latency_us", "served"])
                            qdf.insert(0, "seed", seed); qdf.insert(0, "method", pol.name); qdf.insert(0, "workload", wl)
                            qp = RESULTS / q_file
                            write_header = not qp.exists()
                            with gzip.open(qp, "at") as fh:
                                qdf.to_csv(fh, header=write_header, index=False)
                        print(f"[{phase}] n={n_rows} seed={seed} bp={cfg.burst_prob} {wl:12s} {pol.name:42s} "
                              f"cum={m['cumulative_ms']:9.1f} ms churn={m['churn']:3d} delay={m['adaptation_delay_windows']}",
                              flush=True)


def insert_benchmark(n_rows=100_000, seed=0, batch=5000, reps=5):
    base = base_db(n_rows, seed)
    new_rows = generate_students(batch, seed + 10_000)
    new_rows = [(n_rows + 1 + i, *r[1:]) for i, r in enumerate(new_rows)]
    sets = [[], ["idx_dept"], ["idx_dept", "idx_cgpa"], ["idx_dept", "idx_cgpa", "idx_att"]]
    out = []
    for rep in range(reps):
        for s in sets:
            path = fresh_copy(base, "insert")
            con = connect(str(path))
            for idx in s:
                con.execute(INDEX_DDL[idx])
            warm_up(con)
            t0 = time.perf_counter_ns()
            con.execute("BEGIN")
            con.executemany("INSERT INTO student VALUES (?,?,?,?,?)", new_rows)
            con.execute("COMMIT")
            ms = (time.perf_counter_ns() - t0) / 1e6
            t0 = time.perf_counter_ns()
            con.execute("BEGIN")
            con.execute("UPDATE student SET cgpa = ROUND(cgpa + 0.01, 2), attendance = attendance WHERE student_id % 50 = 0")
            con.execute("COMMIT")
            ums = (time.perf_counter_ns() - t0) / 1e6
            con.close(); os.remove(path)
            out.append({"rep": rep, "n_indexes": len(s), "indexes": "+".join(s) or "none",
                        "insert_batch_rows": batch, "insert_ms": ms, "insert_us_per_row": ms * 1000 / batch,
                        "update_rows": n_rows // 50, "update_ms": ums})
    df = pd.DataFrame(out)
    RESULTS.mkdir(exist_ok=True)
    df.to_csv(RESULTS / "insert_overhead.csv", index=False)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="all")
    ap.add_argument("--seeds", type=int, default=10, help="seeds for main/ablation (size/noise use half)")
    ap.add_argument("--n", type=int, default=100_000, help="rows for main/ablation/noise phases")
    a = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "environment.json").write_text(json.dumps(environment(), indent=1))
    (RESULTS / "workload_config.json").write_text(json.dumps(WorkloadConfig().to_dict(), indent=1))
    seeds = list(range(a.seeds))
    half = list(range(max(2, a.seeds // 2)))
    phases = ["plans", "insert", "main", "ablation", "size", "noise", "replication", "fairness", "burstlen", "apsc", "v2"] if a.phase == "all" else [a.phase]
    default_cfg = lambda bp: WorkloadConfig()
    for ph in phases:
        t0 = time.time()
        if ph == "plans":
            print(plan_check(a.n).to_string())
            sel = selectivity(a.n)
            (RESULTS / "selectivity.json").write_text(json.dumps(sel, indent=1)); print(sel)
        elif ph == "insert":
            print(insert_benchmark(a.n).groupby("indexes", sort=False)[["insert_ms", "update_ms"]].median())
        elif ph == "main":
            run_phase("main", seeds, [a.n], WORKLOADS, main_methods, default_cfg)
        elif ph == "ablation":
            run_phase("ablation", seeds, [a.n], ABLATION_WORKLOADS, ablation_methods, default_cfg)
        elif ph == "size":
            run_phase("size", half, [10_000, 50_000], ("abrupt", "noisy", "noisy_drift"), compact_methods, default_cfg)
        elif ph == "noise":
            run_phase("noise", half, [a.n], ("noisy_drift",), compact_methods,
                      lambda bp: WorkloadConfig(burst_prob=bp), burst_probs=(0.1, 0.2, 0.45))
        elif ph == "fairness":
            run_phase("fairness", seeds, [a.n], ("abrupt", "gradual", "noisy", "noisy_drift"),
                      fairness_methods, default_cfg)
        elif ph == "burstlen":
            run_phase("burstlen", seeds, [a.n], tuple(f"noisy_drift_L{L}" for L in range(1, 6)),
                      burstlen_methods, default_cfg)
        elif ph == "apsc":
            # held-out evaluation of the proposed policy on fresh seeds 200-209
            run_phase("apsc", list(range(200, 210)), [a.n], APSC_WORKLOADS, apsc_methods, default_cfg)
        elif ph == "v2":
            # upgrade phase on fresh seeds 400-409 (predictions in results/v2_preregistration.md)
            run_phase("v2", list(range(400, 410)), [a.n], V2_WORKLOADS, v2_methods, default_cfg)
        elif ph == "replication":
            # Pre-declared confirmatory run on 20 fresh seeds (100-119) for H1:
            # Sustained vs Immediate on the noisy workloads. Reported whatever the outcome.
            run_phase("replication", list(range(100, 120)), [a.n], ("noisy", "noisy_drift"),
                      lambda est, sched: [ip.Fixed(), ip.Immediate(), ip.Sustained(3, 0.2)], default_cfg)
        print(f"phase {ph} finished in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
