"""Replication of the index-adaptation experiment on PostgreSQL 16 (second engine).

The workload generator, the policies, the window protocol and the cost accounting are the same as in
experiment.py; only the database engine changes. Every run uses the same seeded table, drops all secondary
indexes before it starts, warms the buffer cache with two sequential scans, and then times every query,
every CREATE INDEX and every DROP INDEX with perf_counter_ns around the client call.

    python experiment_pg.py --phase plans      # EXPLAIN check: each template uses its own index when it exists
    python experiment_pg.py --phase pg         # held-out seeds 300-309, 100,000 rows (same data generator as SQLite)
Environment: PGHOST, PGPORT, PGUSER (defaults: /var/tmp/pgidx, 55432, postgres).
"""
from __future__ import annotations

import argparse
import io
import json
import os
import statistics
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2

import index_policy as ip
from workload_generator import (INDEX_DDL, INDEX_FOR, TEMPLATE_SQL, TEMPLATES, WorkloadConfig, _params,
                                change_points, generate_students, generate_workload)

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
N_ROWS = 100_000
PG = dict(host=os.environ.get("PGHOST", "/var/tmp/pgidx"), port=int(os.environ.get("PGPORT", 55432)),
          user=os.environ.get("PGUSER", "postgres"))
SQL = {t: s.replace("?", "%s") for t, s in TEMPLATE_SQL.items()}
SCHEMA = """CREATE TABLE student (student_id integer PRIMARY KEY, department text NOT NULL,
            academic_year integer NOT NULL, cgpa double precision NOT NULL, attendance double precision NOT NULL)"""
PG_WORKLOADS = ("stable", "abrupt", "gradual", "noisy", "noisy_drift",
                "noisy_drift_L1", "noisy_drift_L2", "noisy_drift_L3", "noisy_drift_L5")


def dbname(seed):
    return f"idx_s{seed}"


def connect(db="postgres"):
    con = psycopg2.connect(dbname=db, **PG)
    con.autocommit = True
    return con


def base_db(seed, n_rows=N_ROWS):
    """Create (once) the seeded database, load it with COPY, VACUUM ANALYZE, and check the row count."""
    admin = connect()
    cur = admin.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname(seed),))
    exists = cur.fetchone() is not None
    if exists:
        con = connect(dbname(seed))
        n = con.cursor(); n.execute("SELECT count(*) FROM student"); ok = n.fetchone()[0] == n_rows
        con.close()
        if ok:
            admin.close(); return
        cur.execute(f"DROP DATABASE {dbname(seed)}")
    cur.execute(f"CREATE DATABASE {dbname(seed)}")
    admin.close()
    con = connect(dbname(seed)); c = con.cursor()
    c.execute(SCHEMA)
    buf = io.StringIO()
    for r in generate_students(n_rows, seed):
        buf.write("\t".join(map(str, r)) + "\n")
    buf.seek(0)
    c.copy_from(buf, "student")
    c.execute("VACUUM ANALYZE student")
    c.execute("SELECT count(*) FROM student")
    if c.fetchone()[0] != n_rows:
        raise RuntimeError(f"PostgreSQL load for seed {seed} has the wrong row count")
    con.close()


def drop_all(c):
    for idx in INDEX_DDL:
        c.execute(f"DROP INDEX IF EXISTS {idx}")


def warm_up(c):
    for _ in range(2):
        c.execute("SELECT count(*), avg(cgpa), avg(attendance), max(department) FROM student"); c.fetchall()


def timed(c, sql, params=()):
    t0 = time.perf_counter_ns()
    c.execute(sql, params); c.fetchall()
    return (time.perf_counter_ns() - t0) / 1e6


def ddl(c, sql):
    t0 = time.perf_counter_ns(); c.execute(sql)
    return (time.perf_counter_ns() - t0) / 1e6


def calibrate(seed, n_queries=40, reps=3):
    rng = np.random.default_rng([seed, 999])
    con = connect(dbname(seed)); c = con.cursor()
    drop_all(c); warm_up(c)
    scan = {t: statistics.median(timed(c, SQL[t], _params(t, rng)) for _ in range(n_queries)) for t in TEMPLATES}
    build, idxlat, drop, size = {}, {}, [], {}
    for t in TEMPLATES:
        idx = INDEX_FOR[t]; b = []
        for _ in range(reps):
            b.append(ddl(c, INDEX_DDL[idx]))
            c.execute("SELECT pg_relation_size(%s)", (idx,)); size[t] = c.fetchone()[0]
            idxlat[t] = statistics.median(timed(c, SQL[t], _params(t, rng)) for _ in range(n_queries))
            drop.append(ddl(c, f"DROP INDEX {idx}"))
        build[t] = statistics.median(b)
    con.close()
    return {"scan_ms": scan, "idx_ms": idxlat, "save_ms": {t: max(0.0, scan[t] - idxlat[t]) for t in TEMPLATES},
            "build_ms": build, "drop_ms": statistics.median(drop), "index_bytes": size}


def plan_check(seed=300):
    base_db(seed)
    rng = np.random.default_rng(1)
    con = connect(dbname(seed)); c = con.cursor()
    rows = []
    for idx in [None, *INDEX_DDL]:
        drop_all(c)
        if idx:
            c.execute(INDEX_DDL[idx]); c.execute("ANALYZE student")
        for t in TEMPLATES:
            c.execute("EXPLAIN " + SQL[t], _params(t, rng))
            plan = " | ".join(r[0].strip() for r in c.fetchall())
            rows.append({"index": idx or "none", "template": t, "plan": plan,
                         "uses_own_index": INDEX_FOR[t] in plan, "uses_other_index": any(
                             i in plan for i in INDEX_DDL if i != INDEX_FOR[t]), "seq_scan": "Seq Scan" in plan})
    drop_all(c); con.close()
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "pg_query_plans.csv", index=False)
    return df


def run_single(seed, windows, sched, policy):
    con = connect(dbname(seed)); c = con.cursor()
    drop_all(c); warm_up(c)
    policy.reset()
    current = None
    win_rows, q_rows = [], []
    build_ms = drop_ms = pol_ms = 0.0
    creates = drops = spurious = 0
    n_w = len(windows)
    for w, queries in enumerate(windows):
        in_effect = current
        counts = {t: 0 for t in TEMPLATES}
        lat_sum, served = 0.0, 0
        obs = []
        for t, p in queries:
            ms = timed(c, SQL[t], p)
            counts[t] += 1; lat_sum += ms
            hit = in_effect == INDEX_FOR[t]; served += hit
            obs.append((t, ms, hit)); q_rows.append((w, ms))
        policy.observe_queries(w, obs)
        b = d = 0.0
        if w < n_w - 1:
            t0 = time.perf_counter_ns()
            target = policy.observe(w, counts)
            pol_ms += (time.perf_counter_ns() - t0) / 1e6
            if target != current:
                if current is not None:
                    d = ddl(c, f"DROP INDEX {current}"); drops += 1
                if target is not None:
                    b = ddl(c, INDEX_DDL[target]); creates += 1
                    if target != INDEX_FOR[sched[w + 1]["regime"]]:
                        spurious += 1
                current = target
        policy.observe_reconfig(b, d)
        build_ms += b; drop_ms += d
        win_rows.append({"window": w, "index_in_effect": in_effect or "none", "regime": sched[w]["regime"],
                         "is_burst": sched[w]["is_burst"], "query_ms": lat_sum, "build_ms": b, "drop_ms": d,
                         "served": served, **{f"n_{t}": counts[t] for t in TEMPLATES}})
    drop_all(c); con.close()
    wdf = pd.DataFrame(win_rows)
    kt = getattr(policy, "k_trace", None)
    wdf["apsc_k"] = (list(kt) + [np.nan] * (len(wdf) - len(kt))) if kt is not None else np.nan
    cps = change_points(sched)
    delays = []
    for cp in cps:
        target = INDEX_FOR[sched[cp]["regime"]]
        ok = wdf[(wdf.window >= cp) & (wdf.index_in_effect == target)]
        delays.append(int(ok.window.min() - cp) if len(ok) else n_w - cp)
    total_q = wdf.query_ms.sum()
    m = {"total_query_ms": total_q, "build_ms": build_ms, "drop_ms": drop_ms, "policy_ms": pol_ms,
         "cumulative_ms": total_q + build_ms + drop_ms + pol_ms, "creates": creates, "drops": drops,
         "churn": creates + drops, "spurious_creates": spurious,
         "served_fraction": wdf.served.sum() / sum(len(q) for q in windows),
         "adaptation_delay_windows": delays[0] if delays else np.nan, "n_change_points": len(cps)}
    return m, wdf


def methods(est, sched):
    return [ip.Immediate(), ip.Sustained(3, 0.2), ip.CostAmortized(est, 1.0), ip.CostAmortized(est, 8.0),
            ip.WorkFunction(), ip.APSC(), ip.APSC(k0=3, name="APSC-v2 (k0=3)"), ip.Oracle(sched)]


def append_csv(df, name):
    path = RESULTS / name
    df.to_csv(path, mode="a", header=not path.exists(), index=False)


def run_phase(seeds, workloads=PG_WORKLOADS, phase="pg"):
    runs_file, win_file = f"runs_{phase}.csv", f"windows_{phase}.csv"
    done = set()
    if (RESULTS / runs_file).exists():
        d = pd.read_csv(RESULTS / runs_file, usecols=["workload", "method", "seed"])
        done = set(map(tuple, d.astype(str).values))
    cfg = WorkloadConfig()
    for seed in seeds:
        base_db(seed)
        cp = RESULTS / f"pg_calibration_s{seed}.json"
        if cp.exists():
            est = json.loads(cp.read_text())
        else:
            est = calibrate(seed); cp.write_text(json.dumps(est, indent=1))
        for wl in workloads:
            windows, sched = generate_workload(wl, cfg, seed)
            ms = methods(est, sched)
            for i in np.random.default_rng([seed, N_ROWS, 5]).permutation(len(ms)):
                pol = ms[i]
                if (wl, pol.name, str(seed)) in done:
                    continue
                m, wdf = run_single(seed, windows, sched, pol)
                append_csv(pd.DataFrame([{"phase": phase, "engine": "postgresql", "n_rows": N_ROWS, "workload": wl,
                                          "method": pol.name, "seed": seed, **m}]), runs_file)
                for col, val in (("seed", seed), ("method", pol.name), ("workload", wl)):
                    wdf.insert(0, col, val)
                append_csv(wdf, win_file)
                print(f"[{phase}] seed={seed} {wl:15s} {pol.name:24s} cum={m['cumulative_ms']:9.1f} ms "
                      f"churn={m['churn']:3d} delay={m['adaptation_delay_windows']}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="pg")
    a = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)
    con = connect(); c = con.cursor(); c.execute("SHOW server_version"); ver = c.fetchone()[0]
    c.execute("SHOW shared_buffers"); sb = c.fetchone()[0]; con.close()
    (RESULTS / "pg_environment.json").write_text(json.dumps(
        {"postgresql": ver, "shared_buffers": sb, "max_parallel_workers_per_gather": 0, "jit": "off",
         "n_rows": N_ROWS, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1))
    t0 = time.time()
    if a.phase == "plans":
        print(plan_check().to_string())
    elif a.phase == "pg":
        run_phase(list(range(300, 310)))
    print(f"phase {a.phase} finished in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
