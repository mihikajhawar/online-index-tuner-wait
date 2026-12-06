# Index Adaptation Under Noisy Workload Drift — BACSE202 research project

A small, reproducible experiment on a **real SQLite database**: how do simple index-adaptation
rules trade off adaptation delay against index churn, and what does that do to cumulative query cost?

Nothing here is simulated. Every query, `CREATE INDEX` and `DROP INDEX` runs on SQLite and is timed with
`time.perf_counter_ns()`. Query plans are checked with `EXPLAIN QUERY PLAN`.
SQLite results do **not** automatically generalise to PostgreSQL, MySQL or distributed databases.

## Files

| File | What it does |
| --- | --- |
| `workload_generator.py` | Synthetic `student` table (seeded), 3 query templates, 12 workload types (stable, abrupt, gradual, noisy, noisy_drift, the chained-burst variants noisy_chained and noisy_drift_chained, and noisy_drift_L1…L5 with fixed burst lengths) |
| `index_policy.py` | Policies: NoIndex, Fixed (A), Immediate (B), Sustained (C, studied), CostAmortized (D, offline calibration), CostAmortizedOnline (D, matched information), Regime Oracle (reference; `Oracle` in result files) |
| `experiment_pg.py` | Same protocol on PostgreSQL 16 (second engine); plan check with EXPLAIN |
| `v2_analysis.py` | Upgrade phases: APSC-v2, WFA and PostgreSQL summaries, paired tests, prediction outcomes |
| `apsc_analysis.py` | Summary, paired tests and pre-registered prediction outcomes for the proposed policy APSC |
| `experiment.py` | Runs every phase on SQLite and appends results to `results/` (resumable) |
| `analysis.py` | Summary tables, paired statistics (bootstrap CI, Wilcoxon, Holm), figures in `figures/` |
| `replay_cost.py` | Calibrated replay cost (re-prices each run's decisions with its seed's calibration) and its validation against measured cost |
| `hindsight_and_grid.py` | Hindsight-optimal schedule (dynamic programming over calibrated costs) and the k × δ grid |
| `verify_tables.py` | Regenerates every table of the paper from `results/` (`python verify_tables.py > tables.md`) |
| `test_policies.py` | Checks Sustained(k=1, δ=0) ≡ Immediate, online ≡ offline CostAmortized under equal estimates, and generator determinism |
| `make_notebook.py` | Rebuilds `notebook.ipynb` from the scripts |
| `notebook.ipynb` | Colab notebook that writes the scripts and runs everything top to bottom |
| `results/`, `figures/` | Measured outputs used in the paper |

## Run on Google Colab (no installation)

1. Go to <https://colab.research.google.com> → **File → Upload notebook** → choose `notebook.ipynb`.
2. In the configuration cell, keep `QUICK = True` (3 seeds, ~40–60 min) or set `QUICK = False` (10 seeds, as in the paper, ~3.5–4.5 h). Don't run other heavy work meanwhile; it distorts timings.
3. **Runtime → Run all**. Keep the tab open.
4. The last cell downloads `results.zip` with all CSV files and figures.

Colab hardware differs from the paper's machine, so absolute milliseconds will differ. Compare methods relative to each other.

## Run locally

Requires Python 3.9+ with numpy, pandas, scipy, matplotlib (`pip install numpy pandas scipy matplotlib`).

```bash
python test_policies.py
python experiment.py --phase all --seeds 10   # or: --phase plans|insert|main|ablation|size|noise|replication|fairness|burstlen|apsc
python analysis.py
python replay_cost.py
python hindsight_and_grid.py main burstlen fairness
python apsc_analysis.py                     # proposed policy APSC, held-out seeds 200-209
python experiment.py --phase v2              # APSC-v2 and WFA on SQLite, seeds 400-409
python experiment_pg.py --phase plans        # PostgreSQL plan check (needs a local PostgreSQL server)
python experiment_pg.py --phase pg           # PostgreSQL replication, seeds 300-309
python v2_analysis.py                        # analysis of the v2 and pg phases
python verify_tables.py > tables.md
```

## Outputs

| File | Content |
| --- | --- |
| `results/environment.json`, `results/workload_config.json` | Machine, versions, workload parameters |
| `results/query_plans.csv`, `results/selectivity.json` | EXPLAIN QUERY PLAN per template × index (with/without ANALYZE); measured selectivity |
| `results/calibration_n*_s*.json` | Offline per-seed estimates used only by CostAmortized |
| `results/runs_<phase>.csv` | One row per run: cumulative cost, build/drop time, churn, adaptation delay, latency |
| `results/windows_<phase>.csv` | One row per window: index in effect, query time, template counts |
| `results/queries_main.csv.gz` | Every query latency of the main phase |
| `results/insert_overhead.csv` | INSERT/UPDATE time with 0–3 secondary indexes |
| `results/summary_*.csv`, `results/paired_*.csv` | Aggregates and paired statistics produced by `analysis.py` |
| `results/replay_*.csv`, `results/replay_validation_main.json` | Calibrated replay cost per run and its validation |
| `results/hindsight_*.csv`, `results/grid_*.csv` | Hindsight-optimal cost per workload instance; Sustained(k, δ) grid |
| `results/verified_tables.md` | Every paper table regenerated from the raw files |

## Experimental design (short)

* 100,000-row table (also 10k and 50k), single-index budget, windows of 50 queries, 40 windows per run.
* Same data and same query sequence for every method within a seed; method order shuffled per seed.
* Each run starts from a fresh copy of the database file, with a warm-up scan; 64 MiB SQLite page cache.
* 2,615 measured runs: main 420, ablation 500, size 150, noise 75, replication 120 (seeds 100–119), fairness 280, burstlen 300, apsc 770 (held-out seeds 200–209; predictions in results/apsc_preregistration.md written before the runs). Seeds 0–9 unless stated (size and noise: 0–4).
* Measured times drift between phases on a shared machine; compare measured times only within a phase, or use the replay cost.

## Known issue found and fixed during the study

The first burst generator let bursts follow each other directly, so one template could dominate 3–4 consecutive windows, contradicting the stated 1–2-window design. It was corrected (`burst_gap = 1`); the original behaviour is kept as the `noisy_chained` and `noisy_drift_chained` workloads, which reproduce the originally executed query sequences exactly.

## Revision (IEEE Access, Access-2026-56266)

New scripts added for the reviewers' requests:

| Script | What it does | Output |
| --- | --- | --- |
| `simulate.py` | replay simulator (window-by-window, calibrated prices, hindsight DP, bootstrap gaps) | – |
| `validate_sim.py` | simulator vs. 2,450 measured runs | `results/sim_validation.*` |
| `policies_extra.py` | Replay learner and LinUCB bandit | – |
| `sim_experiments.py ratio|baselines|longrun|irregular` | switch-cost × window grid, tuned baselines, long runs, irregular workloads | `results/sim_*.csv` |
| `sim_analysis.py`, `sim_table.py` | realistic/optimistic tuning, gaps with bootstrap CIs (Table IX) | `results/sim_baselines_table.json` |
| `sim_ablation.py` | ablation with replay cost throughout (Table XIII) | `results/sim_ablation_table.csv` |
| `irregular_workloads.py` | irregular, periodic and overlapping workload families | – |
| `experiment_window.py`, `window_analysis.py` | measured SQLite runs with W = 10/50/100, seeds 700–704 (420 runs) | `results/runs_window.csv`, `results/window_summary.csv` |
| `experiment_concurrent.py` | PostgreSQL blocking vs. CONCURRENTLY builds under a concurrent writer (Table XI) | `results/concurrent_builds.csv` |
| `revision_figures.py` | Fig. 6 | `figures/fig_cost_regime.*` |

`python verify_revision.py` recomputes every number added in the revision from the raw result files.

### SHA-256 of the prediction files (no external time stamp exists for when they were written)
```
ae1b6d76bcfcd23a8572ab7a6dcd3668817ff6928f234580daa38e92c52b65b1  results/apsc_preregistration.md
5890a97e7cd1ea41d7b69ca9974841fe0b0cf2d2986500cf62e7d83b97426007  results/v2_preregistration.md
b8a0302a68f67e6a82bd87482f1be9a2dcc711b440b37f8c212c901926da14f6  results/apsc_predictions.md
4728bb4d1d08c3f7aa08048f8fb76d55bd427af8af1a48b68735e6013d4e0e08  results/v2_predictions.md
```
