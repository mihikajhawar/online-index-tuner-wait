"""Concurrent-build experiment on PostgreSQL 16 (Reviewer 2, minor comment 3).

What does one index switch cost when other sessions are running? For each index and table size we build the
index while a writer session inserts single rows (autocommit, one every 2 ms) and a reader session runs the
template query the index serves, with either a blocking CREATE INDEX or CREATE INDEX CONCURRENTLY, then drop
it. We record the build time, the writer's insert latencies during the build (blocking builds hold a SHARE lock
that blocks writes), and the reader's latencies.

    python experiment_concurrent.py            # writes results/concurrent_builds.csv
"""
from __future__ import annotations

import statistics
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd

import experiment_pg as E
from workload_generator import INDEX_DDL, INDEX_FOR, TEMPLATES, _params

RES = Path(__file__).resolve().parent / "results"


def writer(seed, stop, lat, start_id):
    con = E.connect(E.dbname(seed)); c = con.cursor()
    i = start_id
    while not stop.is_set():
        t0 = time.perf_counter_ns()
        c.execute("INSERT INTO student VALUES (%s, 'D00', 1, 7.0, 80.0)", (i,))
        lat.append(((t0 - T0[0]) / 1e6, (time.perf_counter_ns() - t0) / 1e6))
        i += 1
        time.sleep(0.002)
    con.close()


def reader(seed, stop, lat, tpl, rng):
    con = E.connect(E.dbname(seed)); c = con.cursor()
    while not stop.is_set():
        t0 = time.perf_counter_ns()
        c.execute(E.SQL[tpl], _params(tpl, rng)); c.fetchall()
        lat.append(((t0 - T0[0]) / 1e6, (time.perf_counter_ns() - t0) / 1e6))
    con.close()


T0 = [0]


def one(seed, idx, mode, rep, next_id):
    tpl = {v: k for k, v in INDEX_FOR.items()}[idx]
    con = E.connect(E.dbname(seed)); c = con.cursor()
    E.drop_all(c)
    stop = threading.Event()
    wl, rl = [], []
    T0[0] = time.perf_counter_ns()
    tw = threading.Thread(target=writer, args=(seed, stop, wl, next_id))
    tr = threading.Thread(target=reader, args=(seed, stop, rl, tpl, np.random.default_rng([seed, rep])))
    tw.start(); tr.start()
    time.sleep(0.5)                                  # steady state before the build
    ddl = INDEX_DDL[idx].replace("CREATE INDEX", "CREATE INDEX CONCURRENTLY") if mode == "concurrent" else INDEX_DDL[idx]
    b0 = (time.perf_counter_ns() - T0[0]) / 1e6
    c.execute(ddl)
    b1 = (time.perf_counter_ns() - T0[0]) / 1e6
    time.sleep(0.5)
    stop.set(); tw.join(); tr.join()
    c.execute(f"DROP INDEX {idx}")
    c.execute("DELETE FROM student WHERE student_id >= %s", (10_000_000,))
    con.close()
    during_w = [l for t, l in wl if b0 <= t <= b1]
    before_w = [l for t, l in wl if t < b0]
    during_r = [l for t, l in rl if b0 <= t <= b1]
    return {"seed": seed, "index": idx, "mode": mode, "rep": rep, "build_ms": b1 - b0,
            "inserts_before_p50_ms": statistics.median(before_w) if before_w else np.nan,
            "inserts_during_build": len(during_w),
            "insert_max_ms": max([l for t, l in wl if t >= b0 - 50] or [np.nan]),
            "insert_p99_during_ms": float(np.percentile(during_w, 99)) if during_w else np.nan,
            "reader_queries_during_build": len(during_r),
            "reader_p50_during_ms": statistics.median(during_r) if during_r else np.nan}


def main():
    rows = []
    for n_rows, seed in ((100_000, 300), (1_000_000, 390)):
        E.base_db(seed, n_rows)
        for rep in range(5):
            for idx in INDEX_DDL:
                for mode in ("blocking", "concurrent"):
                    r = one(seed, idx, mode, rep, 10_000_000)
                    r["n_rows"] = n_rows
                    rows.append(r)
                    print(r, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(RES / "concurrent_builds.csv", index=False)
    print(df.groupby(["n_rows", "mode"])[["build_ms", "inserts_during_build", "insert_max_ms",
                                         "insert_p99_during_ms", "reader_p50_during_ms"]].median())


if __name__ == "__main__":
    RES.mkdir(exist_ok=True)
    main()
