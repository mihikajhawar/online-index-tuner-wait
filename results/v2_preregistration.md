# Upgrade phase: predictions recorded before any run

Recorded: 2026-10-28 (UTC), before the first run of the `v2` (SQLite) and `pg` (PostgreSQL) phases.

## What is new
- **APSC-v2**: the APSC policy of the earlier phase with one change, a cautious starting threshold k0 = 3
  instead of 2 (all other parameters unchanged: kmax = 6, history = 8, home_window = 20). Motivation: the
  post-hoc diagnosis of the APSC phase (k0 = 2 equals the length of 2-window bursts, the worst threshold).
- **WFA (WFIT core)**: the work function algorithm over the four single-index configurations, with costs learned
  online from the run's own measurements (index_policy.WorkFunction). It replaces the simplified CUSUM rule as
  the principled transition-cost baseline.
- **Second engine**: PostgreSQL 16.15, same generator, same 100,000-row data per seed, same window protocol.

## Design
- SQLite phase `v2`: seeds 400-409; PostgreSQL phase `pg`: seeds 300-309. Neither seed range was used before.
- Workloads (both): stable, abrupt, gradual, noisy, noisy_drift, noisy_drift_L1, L2, L3, L5.
- Methods (both): Immediate, Sustained(k=3, d=0.2), CostAmortized(b=1), CostAmortized(b=8) (offline
  calibration), WFA, APSC (k0 = 2), APSC-v2 (k0 = 3), Regime Oracle.
- Primary metric: measured cumulative cost, paired by seed within a phase; also churn and adaptation delay.

## Predictions (reported whether or not they hold)
- **Q1 (APSC-v2 fixes short bursts, SQLite).** On noisy, noisy_drift, L1 and L2, APSC-v2 is within 5% of
  Sustained (paired mean) and cheaper than APSC on noisy and L2.
- **Q2 (the price of caution, SQLite).** On abrupt and gradual drift APSC-v2 adapts as late as Sustained
  (delay 3 on abrupt) and costs more than APSC; on L3 it costs more than APSC.
- **Q3 (robustness, SQLite).** APSC-v2's worst-case cost above the cheapest method across the 9 workloads is
  no larger than APSC's, and smaller than that of every fixed policy (Immediate, Sustained, CostAmortized b=1, b=8, WFA).
- **Q4 (WFA, both engines).** Because a build costs less than one window of benefit, WFA follows bursts: on
  noisy and noisy_drift its churn is at least 70% of Immediate's, and it is more expensive than Sustained.
- **Q5 (second engine).** On PostgreSQL the main directions reproduce: Sustained is cheaper than Immediate on
  noisy, noisy_drift and L1; Immediate is cheaper than Sustained on L3 and L5; Immediate is cheaper than
  Sustained on abrupt; and the APSC variants have a smaller worst case than every fixed policy.

## Disclosure
Before writing these predictions, three timing test runs were made on PostgreSQL (seed 300, noisy_drift,
200,000 rows: Immediate, Sustained, WFA) to estimate the run time; WFA made as many index changes as Immediate
in that run. Those test runs are not part of the results (the phase uses 100,000 rows), but Q4 was written
after seeing them.
