# APSC: predictions recorded before any APSC run

Recorded: 2026-10-21 18:03 UTC, before the first APSC experiment.

Design and parameters fixed: kmax = 6, k0 = 2, history = 8, home_window = 20 (index_policy.py, class APSC).
Evaluation: fresh seeds 200-209 (never used in design or earlier phases), 100,000 rows, same SQLite testbed,
same workloads and measurement for every method. Methods: Immediate, Sustained(k=3, d=0.2), CostAmortized(b=1),
CostAmortized(b=8) (both offline-calibrated), APSC, APSC without cost model (ablation), Regime Oracle.
Workloads: stable, abrupt, gradual, noisy, noisy_drift, noisy_drift_chained, noisy_drift_L1 ... L5.

Primary metric: measured cumulative cost, paired by seed. Also adaptation delay and index churn.

Predictions (to be reported whether or not they hold):
P1. Short transients (noisy, noisy_drift, noisy_drift_L1, L2): APSC is within 5% of Sustained(k=3) and clearly
    cheaper than Immediate.
P2. Long transients (noisy_drift_L3, L4, L5): APSC is within 5% of Immediate and clearly cheaper than Sustained(k=3).
P3. Across all eleven workloads, APSC's worst-case cost relative to the best non-oracle method in each workload
    is lower than that of every fixed policy (Immediate, Sustained, CostAmortized b=1, b=8).
P4. Clean drift (abrupt, gradual): APSC adapts later than Immediate (k0 = 2) and costs more than Immediate,
    but less than Sustained(k=3).
P5. Ablation: without the cost model, APSC matches full APSC on short transients but is clearly worse on
    long transients (L3-L5), because it filters everything it has seen.
