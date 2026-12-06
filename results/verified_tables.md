# Tables regenerated from results/

## Table 2. Calibration, 100,000 rows, mean (min-max) over seeds 0-9

| template | scan_ms | idx_ms | build_ms | index_MB |
| --- | --- | --- | --- | --- |
| dept | 5.00 (4.44-5.46) | 0.61 (0.52-0.72) | 43.89 (37.82-53.10) | 1.18 |
| cgpa | 5.35 (4.35-8.62) | 0.55 (0.47-0.81) | 62.56 (53.66-70.75) | 1.67 |
| att | 5.65 (4.88-8.84) | 0.57 (0.50-0.86) | 69.28 (61.01-100.31) | 1.61 |

drop: 11.5 ms (10.2-12.7); seeds: 10

## Table 3. Insert/update overhead, median of 5 repetitions

| indexes | insert_ms | insert_us_per_row | update_ms |
| --- | --- | --- | --- |
| none | 11.3 | 2.3 | 23.6 |
| idx_dept | 15.5 | 3.1 | 24.0 |
| idx_dept+idx_cgpa | 30.4 | 6.1 | 40.5 |
| idx_dept+idx_cgpa+idx_att | 46.6 | 9.3 | 54.5 |

## Figure 2 data. Mean cumulative cost (s) and % above Regime Oracle, main phase

| workload | CostAmortized(b=1.0) | Fixed | Immediate | NoIndex | Oracle | Sustained(k=3,d=0.2) |
| --- | --- | --- | --- | --- | --- | --- |
| abrupt | 3.60 | 6.63 | 3.61 | 10.84 | 3.49 | 4.02 |
| gradual | 4.21 | 6.46 | 4.15 | 10.46 | 4.17 | 4.54 |
| noisy | 7.75 | 5.94 | 7.52 | 11.06 | 5.74 | 5.79 |
| noisy_chained | 7.19 | 6.16 | 7.25 | 10.75 | 6.19 | 6.35 |
| noisy_drift | 7.12 | 7.35 | 7.28 | 10.74 | 5.53 | 5.97 |
| noisy_drift_chained | 6.98 | 7.08 | 7.17 | 10.81 | 5.83 | 6.44 |
| stable | 3.79 | 3.68 | 3.77 | 10.64 | 3.74 | 3.71 |

| workload | CostAmortized(b=1.0) | Fixed | Immediate | NoIndex | Oracle | Sustained(k=3,d=0.2) |
| --- | --- | --- | --- | --- | --- | --- |
| abrupt | 3.3 | 90.1 | 3.5 | 210.6 | 0.0 | 15.3 |
| gradual | 0.9 | 54.8 | -0.5 | 150.7 | 0.0 | 8.7 |
| noisy | 35.0 | 3.5 | 31.0 | 92.7 | 0.0 | 0.8 |
| noisy_chained | 16.2 | -0.5 | 17.1 | 73.8 | 0.0 | 2.5 |
| noisy_drift | 28.8 | 33.0 | 31.8 | 94.3 | 0.0 | 7.9 |
| noisy_drift_chained | 19.7 | 21.5 | 22.9 | 85.4 | 0.0 | 10.4 |
| stable | 1.2 | -1.7 | 0.8 | 184.2 | 0.0 | -0.8 |

## Table 4. Churn and spurious creations, mean per run

| ('workload', '') | ('churn', 'CostAmortized(b=1.0)') | ('churn', 'Fixed') | ('churn', 'Immediate') | ('churn', 'NoIndex') | ('churn', 'Oracle') | ('churn', 'Sustained(k=3,d=0.2)') | ('spurious_creates', 'CostAmortized(b=1.0)') | ('spurious_creates', 'Fixed') | ('spurious_creates', 'Immediate') | ('spurious_creates', 'NoIndex') | ('spurious_creates', 'Oracle') | ('spurious_creates', 'Sustained(k=3,d=0.2)') |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abrupt | 3.0 | 1.0 | 3.0 | 0.0 | 3.0 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| gradual | 3.0 | 1.0 | 4.2 | 0.0 | 3.0 | 3.0 | 0.0 | 0.0 | 0.3 | 0.0 | 0.0 | 0.0 |
| noisy | 32.6 | 1.0 | 32.6 | 0.0 | 1.0 | 1.0 | 8.1 | 0.0 | 8.1 | 0.0 | 0.0 | 0.0 |
| noisy_chained | 31.4 | 1.0 | 31.4 | 0.0 | 1.0 | 3.2 | 8.6 | 0.0 | 8.6 | 0.0 | 0.0 | 0.7 |
| noisy_drift | 30.0 | 1.0 | 30.0 | 0.0 | 3.0 | 3.0 | 7.5 | 0.0 | 7.5 | 0.0 | 0.0 | 0.0 |
| noisy_drift_chained | 29.2 | 1.0 | 29.2 | 0.0 | 3.0 | 5.2 | 7.7 | 0.0 | 7.7 | 0.0 | 0.0 | 0.9 |
| stable | 1.0 | 1.0 | 1.0 | 0.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

## Table 5. Delay (mean [min-max]) and paired difference Sustained vs Immediate

| workload | delay_I | delay_S | diff_pct | S_cheaper | p | p_holm |
| --- | --- | --- | --- | --- | --- | --- |
| stable | - | - | -1.4 [-4.9, 2.7] | 7/10 | 0.375 | 0.375 |
| abrupt | 1.0 [1-1] | 3.0 [3-3] | +11.7 [7.7, 16.2] | 0/10 | 0.002 | 0.014 |
| gradual | 0.8 [0-2] | 6.1 [5-7] | +10.0 [2.6, 18.3] | 1/10 | 0.049 | 0.146 |
| noisy_chained | - | - | -12.5 [-18.5, -6.7] | 8/10 | 0.010 | 0.039 |
| noisy_drift_chained | 1.0 [0-3] | 4.9 [0-19] | -8.9 [-15.9, -0.8] | 8/10 | 0.049 | 0.146 |
| noisy | - | - | -22.8 [-26.5, -19.2] | 10/10 | 0.002 | 0.014 |
| noisy_drift | 1.6 [1-3] | 7.6 [3-18] | -17.9 [-22.2, -13.2] | 10/10 | 0.002 | 0.014 |

## Table 6. Replication, seeds 100-119

| workload | method | mean_s | sd_s | churn |
| --- | --- | --- | --- | --- |
| noisy | Fixed | 5.82 | 0.59 | 1.00 |
| noisy | Immediate | 7.79 | 0.82 | 33.90 |
| noisy | Sustained(k=3,d=0.2) | 5.67 | 0.50 | 1.00 |
| noisy_drift | Fixed | 7.54 | 1.12 | 1.00 |
| noisy_drift | Immediate | 7.68 | 0.86 | 33.90 |
| noisy_drift | Sustained(k=3,d=0.2) | 6.32 | 0.49 | 3.00 |

| workload | n_pairs | mean_pct_diff | ci_lo | ci_hi | wins |
| --- | --- | --- | --- | --- | --- |
| noisy | 20 | -26.8 | -29.5 | -23.9 | 20 |
| noisy_drift | 20 | -17.1 | -20.4 | -13.6 | 20 |

## Table 7. size: Sustained vs Immediate (paired, %)

| n_rows | workload | diff | wins | churn_I | delay_I | delay_S |
| --- | --- | --- | --- | --- | --- | --- |
| 10000 | abrupt | +1.6 [-10.5, 15.9] | 3/5 | 3.0 | 1.0 | 3.0 |
| 10000 | noisy | -26.3 [-35.9, -17.5] | 5/5 | 31.8 |  |  |
| 10000 | noisy_drift | -16.0 [-19.9, -11.5] | 5/5 | 32.6 | 1.4 | 7.8 |
| 50000 | abrupt | +3.1 [-0.4, 5.6] | 1/5 | 3.0 | 1.0 | 3.0 |
| 50000 | noisy | -22.0 [-28.9, -11.0] | 5/5 | 31.8 |  |  |
| 50000 | noisy_drift | -14.0 [-21.7, -6.8] | 5/5 | 32.6 | 1.4 | 7.8 |
| 100000 | abrupt | +10.7 [6.1, 16.9] | 0/5 | 3.0 | 1.0 | 3.0 |
| 100000 | noisy | -22.5 [-26.8, -17.6] | 5/5 | 31.8 |  |  |
| 100000 | noisy_drift | -18.8 [-24.2, -14.1] | 5/5 | 32.6 | 1.4 | 7.8 |

## Table 8. noise: Sustained vs Immediate (paired, %)

| burst_prob | workload | diff | wins | churn_I | delay_I | delay_S |
| --- | --- | --- | --- | --- | --- | --- |
| 0.1 | noisy_drift | -12.5 [-15.9, -9.6] | 5/5 | 16.2 | 1.0 | 3.6 |
| 0.2 | noisy_drift | -8.2 [-15.4, -0.3] | 4/5 | 29.8 | 1.0 | 5.2 |
| 0.3 | noisy_drift | -18.8 [-24.2, -14.1] | 5/5 | 32.6 | 1.4 | 7.8 |
| 0.5 | noisy_drift | -16.5 [-20.8, -11.4] | 5/5 | 39.8 | 1.8 | 10.2 |

## Table 9. Matched information (fairness phase, measured): % above Regime Oracle and decision metrics

| workload | method | churn | spurious | delay | pct_above_oracle |
| --- | --- | --- | --- | --- | --- |
| abrupt | CostAmortized(b=1.0) | 3.0 | 0.0 | 1.0 | 3.9 |
| abrupt | CostAmortized(b=8.0) | 3.0 | 0.0 | 4.2 | 19.2 |
| abrupt | CostAmortizedOnline(b=1.0) | 3.0 | 0.0 | 1.0 | 3.6 |
| abrupt | CostAmortizedOnline(b=8.0) | 3.0 | 0.0 | 3.4 | 13.8 |
| abrupt | Immediate | 3.0 | 0.0 | 1.0 | 3.6 |
| abrupt | Oracle | 3.0 | 0.0 | 0.0 | 0.0 |
| abrupt | Sustained(k=3,d=0.2) | 3.0 | 0.0 | 3.0 | 11.1 |
| gradual | CostAmortized(b=1.0) | 3.0 | 0.0 | 3.3 | 4.7 |
| gradual | CostAmortized(b=8.0) | 3.0 | 0.0 | 8.3 | 12.3 |
| gradual | CostAmortizedOnline(b=1.0) | 3.0 | 0.0 | 2.9 | 8.1 |
| gradual | CostAmortizedOnline(b=8.0) | 3.0 | 0.0 | 7.5 | 8.6 |
| gradual | Immediate | 4.2 | 0.3 | 0.8 | -2.4 |
| gradual | Oracle | 3.0 | 0.0 | 0.0 | 0.0 |
| gradual | Sustained(k=3,d=0.2) | 3.0 | 0.0 | 6.1 | -1.6 |
| noisy | CostAmortized(b=1.0) | 32.6 | 8.1 |  | 35.7 |
| noisy | CostAmortized(b=8.0) | 1.0 | 0.0 |  | 1.5 |
| noisy | CostAmortizedOnline(b=1.0) | 32.6 | 8.1 |  | 36.4 |
| noisy | CostAmortizedOnline(b=8.0) | 3.2 | 0.6 |  | 8.8 |
| noisy | Immediate | 32.6 | 8.1 |  | 29.5 |
| noisy | Oracle | 1.0 | 0.0 |  | 0.0 |
| noisy | Sustained(k=3,d=0.2) | 1.0 | 0.0 |  | 2.4 |
| noisy_drift | CostAmortized(b=1.0) | 30.0 | 7.5 | 1.6 | 25.9 |
| noisy_drift | CostAmortized(b=8.0) | 3.4 | 0.3 | 8.6 | 13.1 |
| noisy_drift | CostAmortizedOnline(b=1.0) | 30.0 | 7.5 | 1.6 | 34.1 |
| noisy_drift | CostAmortizedOnline(b=8.0) | 3.4 | 0.3 | 8.1 | 6.6 |
| noisy_drift | Immediate | 30.0 | 7.5 | 1.6 | 28.0 |
| noisy_drift | Oracle | 3.0 | 0.0 | 0.0 | 0.0 |
| noisy_drift | Sustained(k=3,d=0.2) | 3.0 | 0.0 | 7.6 | 5.4 |

| workload | method | reference | mean_pct_diff | ci_lo | ci_hi | wins | wilcoxon_p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| abrupt | CostAmortizedOnline(b=1.0) | CostAmortized(b=1.0) | -0.3 | -3.7 | 3.2 | 6 | 0.8 |
| gradual | CostAmortizedOnline(b=1.0) | CostAmortized(b=1.0) | 3.8 | -2.0 | 11.1 | 5 | 0.6 |
| noisy | CostAmortizedOnline(b=1.0) | CostAmortized(b=1.0) | 0.8 | -3.0 | 4.8 | 4 | 0.8 |
| noisy_drift | CostAmortizedOnline(b=1.0) | CostAmortized(b=1.0) | 6.7 | 2.0 | 11.2 | 1 | 0.0 |

| workload | method | reference | mean_pct_diff | ci_lo | ci_hi | wins | wilcoxon_p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| abrupt | CostAmortizedOnline(b=8.0) | CostAmortized(b=8.0) | -3.7 | -11.6 | 4.6 | 6 | 0.5 |
| gradual | CostAmortizedOnline(b=8.0) | CostAmortized(b=8.0) | -2.0 | -12.2 | 10.4 | 7 | 0.4 |
| noisy | CostAmortizedOnline(b=8.0) | CostAmortized(b=8.0) | 7.6 | -1.7 | 17.2 | 4 | 0.2 |
| noisy_drift | CostAmortizedOnline(b=8.0) | CostAmortized(b=8.0) | -4.9 | -11.3 | 1.4 | 7 | 0.1 |

| workload | method | reference | mean_pct_diff | ci_lo | ci_hi | wins | wilcoxon_p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| abrupt | Sustained(k=3,d=0.2) | Immediate | 8.0 | 1.3 | 14.5 | 2 | 0.1 |
| gradual | Sustained(k=3,d=0.2) | Immediate | 1.5 | -5.4 | 8.1 | 3 | 0.5 |
| noisy | Sustained(k=3,d=0.2) | Immediate | -20.1 | -26.3 | -12.7 | 9 | 0.0 |
| noisy_drift | Sustained(k=3,d=0.2) | Immediate | -17.7 | -21.6 | -13.7 | 10 | 0.0 |


## Table 10. Replay cost above the hindsight optimum (%), main phase

| workload | CostAmortized(b=1.0) | Fixed | Immediate | NoIndex | Oracle | Sustained(k=3,d=0.2) |
| --- | --- | --- | --- | --- | --- | --- |
| abrupt | 4.8 | 95.0 | 4.8 | 204.2 | -0.0 | 14.5 |
| gradual | 2.9 | 64.4 | 2.4 | 161.6 | 1.1 | 10.2 |
| noisy | 58.2 | 21.3 | 58.2 | 134.8 | 21.3 | 21.3 |
| noisy_chained | 56.1 | 32.6 | 55.8 | 136.7 | 32.6 | 39.4 |
| noisy_drift | 57.2 | 63.7 | 57.2 | 144.5 | 21.5 | 34.5 |
| noisy_drift_chained | 56.0 | 69.2 | 56.0 | 145.4 | 32.5 | 47.9 |
| stable | 0.0 | 0.0 | 0.0 | 197.4 | 0.0 | 0.0 |

| workload | hindsight_changes | hindsight_indexed_burst_windows |
| --- | --- | --- |
| abrupt | 2.0 | 0.0 |
| gradual | 2.0 | 0.0 |
| noisy | 15.1 | 11.2 |
| noisy_chained | 15.8 | 14.4 |
| noisy_drift | 14.0 | 10.5 |
| noisy_drift_chained | 13.8 | 13.2 |
| stable | 1.0 | 0.0 |

## Table 11. Burst length (measured): paired differences vs Immediate (%)

| workload | churn_I | spurious_S3 | I_vs_oracle_pct | Sustained(k=3,d=0.2) | Sustained(k=6,d=0.2) | CostAmortized(b=8.0) |
| --- | --- | --- | --- | --- | --- | --- |
| noisy_drift_L1 | 41.6 | 0.0 | 51.5 | -25.7 [-30.3, -21.2] 10/10 | -15.3 [-19.8, -11.4] 10/10 | -29.5 [-33.7, -25.0] 10/10 |
| noisy_drift_L2 | 25.6 | 0.0 | 11.5 | -3.1 [-7.3, 1.6] 7/10 | +5.1 [-2.1, 11.5] 3/10 | +4.4 [-3.4, 14.5] 6/10 |
| noisy_drift_L3 | 14.4 | 2.6 | -4.1 | +32.0 [24.4, 42.1] 0/10 | +22.3 [15.9, 29.4] 0/10 | +24.2 [11.8, 38.4] 1/10 |
| noisy_drift_L4 | 12.4 | 2.2 | -6.7 | +34.9 [23.1, 46.5] 0/10 | +23.7 [19.5, 28.0] 0/10 | +31.7 [23.0, 40.6] 0/10 |
| noisy_drift_L5 | 10.6 | 2.1 | -16.4 | +35.3 [30.0, 40.0] 0/10 | +42.4 [36.0, 49.6] 0/10 | +53.4 [38.0, 71.2] 0/10 |

## Tables 12-13. Ablation: replay cost % above Regime Oracle, churn, spurious, delay (means)

| workload | method | churn | spurious | delay | pct_above_oracle |
| --- | --- | --- | --- | --- | --- |
| abrupt | CostAmortized(b=1.0) | 3.0 | 0.0 | 1.0 | 4.9 |
| abrupt | CostAmortized(b=16.0) | 3.0 | 0.0 | 8.0 | 37.0 |
| abrupt | CostAmortized(b=4.0) | 3.0 | 0.0 | 2.4 | 11.1 |
| abrupt | CostAmortized(b=8.0) | 3.0 | 0.0 | 4.2 | 19.6 |
| abrupt | CostAmortized: no build cost (b=0) | 3.0 | 0.0 | 1.0 | 4.9 |
| abrupt | Fixed | 1.0 | 0.0 | 20.0 | 97.3 |
| abrupt | Immediate | 3.0 | 0.0 | 1.0 | 4.9 |
| abrupt | NoIndex | 0.0 | 0.0 | 20.0 | 205.3 |
| abrupt | Oracle | 3.0 | 0.0 | 0.0 | 0.0 |
| abrupt | Sustained(k=2,d=0.2) | 3.0 | 0.0 | 2.0 | 9.9 |
| abrupt | Sustained(k=3,d=0.2) | 3.0 | 0.0 | 3.0 | 14.9 |
| abrupt | Sustained(k=3,d=0.4) | 3.0 | 0.0 | 3.0 | 14.9 |
| abrupt | Sustained(k=4,d=0.2) | 3.0 | 0.0 | 4.0 | 20.2 |
| abrupt | Sustained(k=6,d=0.2) | 3.0 | 0.0 | 6.0 | 29.8 |
| abrupt | Sustained: no margin (k=3,d=0) | 3.0 | 0.0 | 3.0 | 14.9 |
| abrupt | Sustained: no persistence (k=1,d=0.2) | 3.0 | 0.0 | 1.0 | 4.9 |
| gradual | CostAmortized(b=1.0) | 3.0 | 0.0 | 3.3 | 1.7 |
| gradual | CostAmortized(b=16.0) | 3.0 | 0.0 | 12.5 | 31.0 |
| gradual | CostAmortized(b=4.0) | 3.0 | 0.0 | 6.1 | 8.0 |
| gradual | CostAmortized(b=8.0) | 3.0 | 0.0 | 8.3 | 15.3 |
| gradual | CostAmortized: no build cost (b=0) | 4.6 | 0.5 | 1.0 | 1.2 |
| gradual | Fixed | 1.0 | 0.0 | 20.0 | 64.3 |
| gradual | Immediate | 4.2 | 0.3 | 0.8 | 1.5 |
| gradual | NoIndex | 0.0 | 0.0 | 20.0 | 159.7 |
| gradual | Oracle | 3.0 | 0.0 | 0.0 | 0.0 |
| gradual | Sustained(k=2,d=0.2) | 3.0 | 0.0 | 5.1 | 6.4 |
| gradual | Sustained(k=3,d=0.2) | 3.0 | 0.0 | 6.1 | 9.3 |
| gradual | Sustained(k=3,d=0.4) | 3.0 | 0.0 | 9.3 | 21.8 |
| gradual | Sustained(k=4,d=0.2) | 3.0 | 0.0 | 7.1 | 12.1 |
| gradual | Sustained(k=6,d=0.2) | 3.0 | 0.0 | 9.1 | 19.7 |
| gradual | Sustained: no margin (k=3,d=0) | 3.0 | 0.0 | 3.2 | 2.9 |
| gradual | Sustained: no persistence (k=1,d=0.2) | 3.0 | 0.0 | 2.3 | 1.4 |
| noisy | CostAmortized(b=1.0) | 32.6 | 8.1 |  | 30.4 |
| noisy | CostAmortized(b=16.0) | 1.0 | 0.0 |  | 0.0 |
| noisy | CostAmortized(b=4.0) | 8.2 | 1.8 |  | 13.9 |
| noisy | CostAmortized(b=8.0) | 1.0 | 0.0 |  | 0.0 |
| noisy | CostAmortized: no build cost (b=0) | 32.6 | 8.1 |  | 30.4 |
| noisy | Fixed | 1.0 | 0.0 |  | 0.0 |
| noisy | Immediate | 32.6 | 8.1 |  | 30.4 |
| noisy | NoIndex | 0.0 | 0.0 |  | 90.9 |
| noisy | Oracle | 1.0 | 0.0 |  | 0.0 |
| noisy | Sustained(k=2,d=0.2) | 12.4 | 3.1 |  | 23.3 |
| noisy | Sustained(k=3,d=0.2) | 1.0 | 0.0 |  | 0.0 |
| noisy | Sustained(k=3,d=0.4) | 1.0 | 0.0 |  | 0.0 |
| noisy | Sustained(k=4,d=0.2) | 1.0 | 0.0 |  | 0.0 |
| noisy | Sustained(k=6,d=0.2) | 1.0 | 0.0 |  | 0.0 |
| noisy | Sustained: no margin (k=3,d=0) | 1.0 | 0.0 |  | 0.0 |
| noisy | Sustained: no persistence (k=1,d=0.2) | 32.6 | 8.1 |  | 30.4 |
| noisy_drift | CostAmortized(b=1.0) | 30.0 | 7.5 | 1.6 | 29.2 |
| noisy_drift | CostAmortized(b=16.0) | 2.8 | 0.0 | 14.1 | 22.7 |
| noisy_drift | CostAmortized(b=4.0) | 11.0 | 2.3 | 6.2 | 22.7 |
| noisy_drift | CostAmortized(b=8.0) | 3.4 | 0.3 | 8.6 | 13.3 |
| noisy_drift | CostAmortized: no build cost (b=0) | 30.0 | 7.5 | 1.6 | 29.2 |
| noisy_drift | Fixed | 1.0 | 0.0 | 20.0 | 35.0 |
| noisy_drift | Immediate | 30.0 | 7.5 | 1.6 | 29.2 |
| noisy_drift | NoIndex | 0.0 | 0.0 | 20.0 | 100.8 |
| noisy_drift | Oracle | 3.0 | 0.0 | 0.0 | 0.0 |
| noisy_drift | Sustained(k=2,d=0.2) | 12.6 | 2.9 | 5.1 | 25.2 |
| noisy_drift | Sustained(k=3,d=0.2) | 3.0 | 0.0 | 7.6 | 10.8 |
| noisy_drift | Sustained(k=3,d=0.4) | 3.0 | 0.0 | 7.6 | 10.8 |
| noisy_drift | Sustained(k=4,d=0.2) | 2.6 | 0.0 | 10.4 | 16.4 |
| noisy_drift | Sustained(k=6,d=0.2) | 2.2 | 0.0 | 14.8 | 25.1 |
| noisy_drift | Sustained: no margin (k=3,d=0) | 3.0 | 0.0 | 7.6 | 10.8 |
| noisy_drift | Sustained: no persistence (k=1,d=0.2) | 30.0 | 7.5 | 1.6 | 29.2 |
| noisy_drift_chained | CostAmortized(b=1.0) | 29.2 | 7.7 | 1.0 | 17.7 |
| noisy_drift_chained | CostAmortized(b=16.0) | 3.0 | 0.2 | 14.9 | 19.9 |
| noisy_drift_chained | CostAmortized(b=4.0) | 13.0 | 3.2 | 3.8 | 18.0 |
| noisy_drift_chained | CostAmortized(b=8.0) | 4.0 | 0.7 | 8.3 | 11.2 |
| noisy_drift_chained | CostAmortized: no build cost (b=0) | 29.2 | 7.7 | 1.0 | 17.7 |
| noisy_drift_chained | Fixed | 1.0 | 0.0 | 20.0 | 28.6 |
| noisy_drift_chained | Immediate | 29.2 | 7.7 | 1.0 | 17.7 |
| noisy_drift_chained | NoIndex | 0.0 | 0.0 | 20.0 | 85.6 |
| noisy_drift_chained | Oracle | 3.0 | 0.0 | 0.0 | 0.0 |
| noisy_drift_chained | Sustained(k=2,d=0.2) | 15.8 | 3.8 | 1.8 | 23.4 |
| noisy_drift_chained | Sustained(k=3,d=0.2) | 5.2 | 0.9 | 4.9 | 11.6 |
| noisy_drift_chained | Sustained(k=3,d=0.4) | 5.0 | 0.8 | 6.9 | 11.3 |
| noisy_drift_chained | Sustained(k=4,d=0.2) | 3.8 | 0.5 | 9.5 | 16.2 |
| noisy_drift_chained | Sustained(k=6,d=0.2) | 1.8 | 0.0 | 15.1 | 21.4 |
| noisy_drift_chained | Sustained: no margin (k=3,d=0) | 5.2 | 0.9 | 4.9 | 11.6 |
| noisy_drift_chained | Sustained: no persistence (k=1,d=0.2) | 29.2 | 7.7 | 1.0 | 17.7 |

## Table 14. Gradual: Sustained(k, delta) replay cost above hindsight optimum (%)

| k | 0.0 | 0.1 | 0.2 | 0.3 | 0.4 |
| --- | --- | --- | --- | --- | --- |
| 1 | 2.4 | 1.8 | 2.4 | 5.9 | 8.8 |
| 2 | 2.2 | 5.2 | 7.3 | 10.4 | 14.1 |
| 3 | 3.7 | 8.4 | 10.2 | 13.5 | 22.2 |
| 4 | 6.8 | 11.1 | 13.0 | 16.8 | 26.4 |
| 5 | 9.1 | 14.4 | 16.3 | 20.7 | 30.5 |
| 6 | 12.4 | 17.9 | 20.4 | 25.2 | 34.4 |
| 8 | 19.5 | 26.1 | 29.2 | 33.5 | 42.8 |

max effect of delta on any (workload, k) cell outside gradual: 0.33 points

## fairness: runs summary

| workload | method | cumulative_ms | churn | spurious_creates | adaptation_delay_windows |
| --- | --- | --- | --- | --- | --- |
| abrupt | CostAmortized(b=1.0) | 3684.3 | 3.0 | 0.0 | 1.0 |
| abrupt | CostAmortized(b=8.0) | 4227.2 | 3.0 | 0.0 | 4.2 |
| abrupt | CostAmortizedOnline(b=1.0) | 3672.7 | 3.0 | 0.0 | 1.0 |
| abrupt | CostAmortizedOnline(b=8.0) | 4034.7 | 3.0 | 0.0 | 3.4 |
| abrupt | Immediate | 3672.4 | 3.0 | 0.0 | 1.0 |
| abrupt | Oracle | 3546.0 | 3.0 | 0.0 | 0.0 |
| abrupt | Sustained(k=3,d=0.2) | 3940.2 | 3.0 | 0.0 | 3.0 |
| gradual | CostAmortized(b=1.0) | 4581.1 | 3.0 | 0.0 | 3.3 |
| gradual | CostAmortized(b=8.0) | 4914.6 | 3.0 | 0.0 | 8.3 |
| gradual | CostAmortizedOnline(b=1.0) | 4727.6 | 3.0 | 0.0 | 2.9 |
| gradual | CostAmortizedOnline(b=8.0) | 4749.6 | 3.0 | 0.0 | 7.5 |
| gradual | Immediate | 4270.0 | 4.2 | 0.3 | 0.8 |
| gradual | Oracle | 4375.1 | 3.0 | 0.0 | 0.0 |
| gradual | Sustained(k=3,d=0.2) | 4306.8 | 3.0 | 0.0 | 6.1 |
| noisy | CostAmortized(b=1.0) | 7396.0 | 32.6 | 8.1 |  |
| noisy | CostAmortized(b=8.0) | 5533.4 | 1.0 | 0.0 |  |
| noisy | CostAmortizedOnline(b=1.0) | 7437.3 | 32.6 | 8.1 |  |
| noisy | CostAmortizedOnline(b=8.0) | 5927.8 | 3.2 | 0.6 |  |
| noisy | Immediate | 7056.2 | 32.6 | 8.1 |  |
| noisy | Oracle | 5450.8 | 1.0 | 0.0 |  |
| noisy | Sustained(k=3,d=0.2) | 5581.0 | 1.0 | 0.0 |  |
| noisy_drift | CostAmortized(b=1.0) | 6852.5 | 30.0 | 7.5 | 1.6 |
| noisy_drift | CostAmortized(b=8.0) | 6157.8 | 3.4 | 0.3 | 8.6 |
| noisy_drift | CostAmortizedOnline(b=1.0) | 7302.2 | 30.0 | 7.5 | 1.6 |
| noisy_drift | CostAmortizedOnline(b=8.0) | 5801.0 | 3.4 | 0.3 | 8.1 |
| noisy_drift | Immediate | 6967.4 | 30.0 | 7.5 | 1.6 |
| noisy_drift | Oracle | 5443.8 | 3.0 | 0.0 | 0.0 |
| noisy_drift | Sustained(k=3,d=0.2) | 5738.3 | 3.0 | 0.0 | 7.6 |

## fairness: hindsight summary

| workload | hindsight_ms | oracle_replay_ms | hindsight_changes | hindsight_indexed_burst_windows |
| --- | --- | --- | --- | --- |
| abrupt | 3420.3 | 3420.3 | 2.0 | 0.0 |
| gradual | 3972.6 | 4018.8 | 2.0 | 0.0 |
| noisy | 4450.6 | 5436.7 | 15.1 | 11.2 |
| noisy_drift | 4304.7 | 5246.1 | 14.0 | 10.5 |

## fairness: grid summary

| workload | k | delta | pct_above_hindsight | churn | delay |
| --- | --- | --- | --- | --- | --- |
| abrupt | 1 | 0.0 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.1 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.2 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.3 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.4 | 4.8 | 3.0 | 1.0 |
| abrupt | 2 | 0.0 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.1 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.2 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.3 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.4 | 9.6 | 3.0 | 2.0 |
| abrupt | 3 | 0.0 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.1 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.2 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.3 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.4 | 14.5 | 3.0 | 3.0 |
| abrupt | 4 | 0.0 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.1 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.2 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.3 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.4 | 19.8 | 3.0 | 4.0 |
| abrupt | 5 | 0.0 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.1 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.2 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.3 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.4 | 24.3 | 3.0 | 5.0 |
| abrupt | 6 | 0.0 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.1 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.2 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.3 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.4 | 29.2 | 3.0 | 6.0 |
| abrupt | 8 | 0.0 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.1 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.2 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.3 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.4 | 39.1 | 3.0 | 8.0 |
| gradual | 1 | 0.0 | 2.4 | 4.2 | 0.8 |
| gradual | 1 | 0.1 | 1.8 | 3.0 | 1.8 |
| gradual | 1 | 0.2 | 2.4 | 3.0 | 2.3 |
| gradual | 1 | 0.3 | 5.9 | 3.0 | 4.5 |
| gradual | 1 | 0.4 | 8.8 | 3.0 | 5.7 |
| gradual | 2 | 0.0 | 2.2 | 3.0 | 2.2 |
| gradual | 2 | 0.1 | 5.2 | 3.0 | 4.1 |
| gradual | 2 | 0.2 | 7.3 | 3.0 | 5.1 |
| gradual | 2 | 0.3 | 10.4 | 3.0 | 6.2 |
| gradual | 2 | 0.4 | 14.1 | 3.0 | 7.3 |
| gradual | 3 | 0.0 | 3.7 | 3.0 | 3.2 |
| gradual | 3 | 0.1 | 8.4 | 3.0 | 5.4 |
| gradual | 3 | 0.2 | 10.2 | 3.0 | 6.1 |
| gradual | 3 | 0.3 | 13.5 | 3.0 | 7.2 |
| gradual | 3 | 0.4 | 22.2 | 3.0 | 9.3 |
| gradual | 4 | 0.0 | 6.8 | 3.0 | 4.6 |
| gradual | 4 | 0.1 | 11.1 | 3.0 | 6.4 |
| gradual | 4 | 0.2 | 13.0 | 3.0 | 7.1 |
| gradual | 4 | 0.3 | 16.8 | 3.0 | 8.2 |
| gradual | 4 | 0.4 | 26.4 | 3.0 | 10.3 |
| gradual | 5 | 0.0 | 9.1 | 3.0 | 5.6 |
| gradual | 5 | 0.1 | 14.4 | 3.0 | 7.4 |
| gradual | 5 | 0.2 | 16.3 | 3.0 | 8.1 |
| gradual | 5 | 0.3 | 20.7 | 3.0 | 9.2 |
| gradual | 5 | 0.4 | 30.5 | 3.0 | 11.3 |
| gradual | 6 | 0.0 | 12.4 | 3.0 | 6.6 |
| gradual | 6 | 0.1 | 17.9 | 3.0 | 8.4 |
| gradual | 6 | 0.2 | 20.4 | 3.0 | 9.1 |
| gradual | 6 | 0.3 | 25.2 | 3.0 | 10.2 |
| gradual | 6 | 0.4 | 34.4 | 3.0 | 12.3 |
| gradual | 8 | 0.0 | 19.5 | 3.0 | 8.6 |
| gradual | 8 | 0.1 | 26.1 | 3.0 | 10.4 |
| gradual | 8 | 0.2 | 29.2 | 3.0 | 11.1 |
| gradual | 8 | 0.3 | 33.5 | 3.0 | 12.2 |
| gradual | 8 | 0.4 | 42.8 | 3.0 | 14.3 |
| noisy | 1 | 0.0 | 58.2 | 32.6 |  |
| noisy | 1 | 0.1 | 58.2 | 32.6 |  |
| noisy | 1 | 0.2 | 58.2 | 32.6 |  |
| noisy | 1 | 0.3 | 58.2 | 32.6 |  |
| noisy | 1 | 0.4 | 58.2 | 32.6 |  |
| noisy | 2 | 0.0 | 49.5 | 12.4 |  |
| noisy | 2 | 0.1 | 49.5 | 12.4 |  |
| noisy | 2 | 0.2 | 49.5 | 12.4 |  |
| noisy | 2 | 0.3 | 49.5 | 12.4 |  |
| noisy | 2 | 0.4 | 49.5 | 12.4 |  |
| noisy | 3 | 0.0 | 21.3 | 1.0 |  |
| noisy | 3 | 0.1 | 21.3 | 1.0 |  |
| noisy | 3 | 0.2 | 21.3 | 1.0 |  |
| noisy | 3 | 0.3 | 21.3 | 1.0 |  |
| noisy | 3 | 0.4 | 21.3 | 1.0 |  |
| noisy | 4 | 0.0 | 21.3 | 1.0 |  |
| noisy | 4 | 0.1 | 21.3 | 1.0 |  |
| noisy | 4 | 0.2 | 21.3 | 1.0 |  |
| noisy | 4 | 0.3 | 21.3 | 1.0 |  |
| noisy | 4 | 0.4 | 21.3 | 1.0 |  |
| noisy | 5 | 0.0 | 21.3 | 1.0 |  |
| noisy | 5 | 0.1 | 21.3 | 1.0 |  |
| noisy | 5 | 0.2 | 21.3 | 1.0 |  |
| noisy | 5 | 0.3 | 21.3 | 1.0 |  |
| noisy | 5 | 0.4 | 21.3 | 1.0 |  |
| noisy | 6 | 0.0 | 21.3 | 1.0 |  |
| noisy | 6 | 0.1 | 21.3 | 1.0 |  |
| noisy | 6 | 0.2 | 21.3 | 1.0 |  |
| noisy | 6 | 0.3 | 21.3 | 1.0 |  |
| noisy | 6 | 0.4 | 21.3 | 1.0 |  |
| noisy | 8 | 0.0 | 21.3 | 1.0 |  |
| noisy | 8 | 0.1 | 21.3 | 1.0 |  |
| noisy | 8 | 0.2 | 21.3 | 1.0 |  |
| noisy | 8 | 0.3 | 21.3 | 1.0 |  |
| noisy | 8 | 0.4 | 21.3 | 1.0 |  |
| noisy_drift | 1 | 0.0 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.1 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.2 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.3 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.4 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 2 | 0.0 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.1 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.2 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.3 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.4 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 3 | 0.0 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.1 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.2 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.3 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.4 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 4 | 0.0 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.1 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.2 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.3 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.4 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 5 | 0.0 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.1 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.2 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.3 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.4 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 6 | 0.0 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.1 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.2 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.3 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.4 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 8 | 0.0 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.1 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.2 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.3 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.4 | 63.7 | 1.0 | 20.0 |

## burstlen: runs summary

| workload | method | cumulative_ms | churn | spurious_creates | adaptation_delay_windows |
| --- | --- | --- | --- | --- | --- |
| noisy_drift_L1 | CostAmortized(b=8.0) | 5763.8 | 3.0 | 0.0 | 6.5 |
| noisy_drift_L1 | Fixed | 7466.5 | 1.0 | 0.0 | 20.0 |
| noisy_drift_L1 | Immediate | 8236.1 | 41.6 | 10.1 | 1.2 |
| noisy_drift_L1 | Oracle | 5437.7 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L1 | Sustained(k=3,d=0.2) | 6098.7 | 2.8 | 0.0 | 8.6 |
| noisy_drift_L1 | Sustained(k=6,d=0.2) | 6929.7 | 1.6 | 0.0 | 16.8 |
| noisy_drift_L2 | CostAmortized(b=8.0) | 6469.4 | 3.8 | 0.5 | 7.8 |
| noisy_drift_L2 | Fixed | 7159.5 | 1.0 | 0.0 | 20.0 |
| noisy_drift_L2 | Immediate | 6191.3 | 25.6 | 6.2 | 1.8 |
| noisy_drift_L2 | Oracle | 5554.1 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L2 | Sustained(k=3,d=0.2) | 6006.3 | 2.8 | 0.0 | 6.8 |
| noisy_drift_L2 | Sustained(k=6,d=0.2) | 6469.6 | 2.2 | 0.0 | 14.4 |
| noisy_drift_L3 | CostAmortized(b=8.0) | 5962.3 | 5.8 | 0.9 | 7.2 |
| noisy_drift_L3 | Fixed | 6613.6 | 1.0 | 0.0 | 20.0 |
| noisy_drift_L3 | Immediate | 4801.4 | 14.4 | 3.4 | 1.6 |
| noisy_drift_L3 | Oracle | 5004.8 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L3 | Sustained(k=3,d=0.2) | 6352.4 | 11.8 | 2.6 | 3.7 |
| noisy_drift_L3 | Sustained(k=6,d=0.2) | 5855.1 | 3.0 | 0.0 | 9.5 |
| noisy_drift_L4 | CostAmortized(b=8.0) | 6084.5 | 7.6 | 1.5 | 4.8 |
| noisy_drift_L4 | Fixed | 6677.7 | 1.0 | 0.0 | 20.0 |
| noisy_drift_L4 | Immediate | 4626.8 | 12.4 | 2.7 | 0.8 |
| noisy_drift_L4 | Oracle | 4960.6 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L4 | Sustained(k=3,d=0.2) | 6218.6 | 10.4 | 2.2 | 2.9 |
| noisy_drift_L4 | Sustained(k=6,d=0.2) | 5691.9 | 2.6 | 0.0 | 10.7 |
| noisy_drift_L5 | CostAmortized(b=8.0) | 6692.7 | 8.6 | 2.1 | 6.4 |
| noisy_drift_L5 | Fixed | 6849.3 | 1.0 | 0.0 | 20.0 |
| noisy_drift_L5 | Immediate | 4350.9 | 10.6 | 2.3 | 1.3 |
| noisy_drift_L5 | Oracle | 5204.8 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L5 | Sustained(k=3,d=0.2) | 5884.2 | 9.2 | 2.1 | 4.4 |
| noisy_drift_L5 | Sustained(k=6,d=0.2) | 6202.4 | 2.6 | 0.0 | 8.5 |

## burstlen: hindsight summary

| workload | hindsight_ms | oracle_replay_ms | hindsight_changes | hindsight_indexed_burst_windows |
| --- | --- | --- | --- | --- |
| noisy_drift_L1 | 4792.6 | 5213.8 | 17.3 | 8.8 |
| noisy_drift_L2 | 4124.1 | 5478.0 | 13.2 | 12.5 |
| noisy_drift_L3 | 3813.3 | 5223.5 | 7.9 | 10.5 |
| noisy_drift_L4 | 3705.5 | 5108.5 | 6.7 | 10.5 |
| noisy_drift_L5 | 3648.6 | 5395.5 | 6.0 | 12.2 |

## burstlen: grid summary

| workload | k | delta | pct_above_hindsight | churn | delay |
| --- | --- | --- | --- | --- | --- |
| noisy_drift_L1 | 1 | 0.0 | 69.7 | 41.6 | 1.2 |
| noisy_drift_L1 | 1 | 0.1 | 69.7 | 41.6 | 1.2 |
| noisy_drift_L1 | 1 | 0.2 | 69.7 | 41.6 | 1.2 |
| noisy_drift_L1 | 1 | 0.3 | 69.7 | 41.6 | 1.2 |
| noisy_drift_L1 | 1 | 0.4 | 69.3 | 41.4 | 1.2 |
| noisy_drift_L1 | 2 | 0.0 | 17.4 | 3.0 | 4.6 |
| noisy_drift_L1 | 2 | 0.1 | 17.4 | 3.0 | 4.6 |
| noisy_drift_L1 | 2 | 0.2 | 17.4 | 3.0 | 4.6 |
| noisy_drift_L1 | 2 | 0.3 | 17.4 | 3.0 | 4.6 |
| noisy_drift_L1 | 2 | 0.4 | 17.4 | 3.0 | 4.6 |
| noisy_drift_L1 | 3 | 0.0 | 25.0 | 2.8 | 8.6 |
| noisy_drift_L1 | 3 | 0.1 | 25.0 | 2.8 | 8.6 |
| noisy_drift_L1 | 3 | 0.2 | 25.0 | 2.8 | 8.6 |
| noisy_drift_L1 | 3 | 0.3 | 25.0 | 2.8 | 8.6 |
| noisy_drift_L1 | 3 | 0.4 | 25.0 | 2.8 | 8.6 |
| noisy_drift_L1 | 4 | 0.0 | 30.1 | 2.6 | 10.9 |
| noisy_drift_L1 | 4 | 0.1 | 30.1 | 2.6 | 10.9 |
| noisy_drift_L1 | 4 | 0.2 | 30.1 | 2.6 | 10.9 |
| noisy_drift_L1 | 4 | 0.3 | 30.1 | 2.6 | 10.9 |
| noisy_drift_L1 | 4 | 0.4 | 30.1 | 2.6 | 10.9 |
| noisy_drift_L1 | 5 | 0.0 | 38.3 | 1.6 | 15.9 |
| noisy_drift_L1 | 5 | 0.1 | 38.3 | 1.6 | 15.9 |
| noisy_drift_L1 | 5 | 0.2 | 38.3 | 1.6 | 15.9 |
| noisy_drift_L1 | 5 | 0.3 | 38.3 | 1.6 | 15.9 |
| noisy_drift_L1 | 5 | 0.4 | 38.3 | 1.6 | 15.9 |
| noisy_drift_L1 | 6 | 0.0 | 40.1 | 1.6 | 16.8 |
| noisy_drift_L1 | 6 | 0.1 | 40.1 | 1.6 | 16.8 |
| noisy_drift_L1 | 6 | 0.2 | 40.1 | 1.6 | 16.8 |
| noisy_drift_L1 | 6 | 0.3 | 40.1 | 1.6 | 16.8 |
| noisy_drift_L1 | 6 | 0.4 | 40.1 | 1.6 | 16.8 |
| noisy_drift_L1 | 8 | 0.0 | 44.8 | 1.0 | 20.0 |
| noisy_drift_L1 | 8 | 0.1 | 44.8 | 1.0 | 20.0 |
| noisy_drift_L1 | 8 | 0.2 | 44.8 | 1.0 | 20.0 |
| noisy_drift_L1 | 8 | 0.3 | 44.8 | 1.0 | 20.0 |
| noisy_drift_L1 | 8 | 0.4 | 44.8 | 1.0 | 20.0 |
| noisy_drift_L2 | 1 | 0.0 | 50.7 | 25.6 | 1.8 |
| noisy_drift_L2 | 1 | 0.1 | 50.7 | 25.6 | 1.8 |
| noisy_drift_L2 | 1 | 0.2 | 50.7 | 25.6 | 1.8 |
| noisy_drift_L2 | 1 | 0.3 | 50.7 | 25.6 | 1.8 |
| noisy_drift_L2 | 1 | 0.4 | 50.7 | 25.6 | 1.8 |
| noisy_drift_L2 | 2 | 0.0 | 86.0 | 21.6 | 2.6 |
| noisy_drift_L2 | 2 | 0.1 | 86.0 | 21.6 | 2.6 |
| noisy_drift_L2 | 2 | 0.2 | 86.0 | 21.6 | 2.6 |
| noisy_drift_L2 | 2 | 0.3 | 86.0 | 21.6 | 2.6 |
| noisy_drift_L2 | 2 | 0.4 | 86.0 | 21.6 | 2.6 |
| noisy_drift_L2 | 3 | 0.0 | 45.6 | 2.8 | 6.8 |
| noisy_drift_L2 | 3 | 0.1 | 45.6 | 2.8 | 6.8 |
| noisy_drift_L2 | 3 | 0.2 | 45.6 | 2.8 | 6.8 |
| noisy_drift_L2 | 3 | 0.3 | 45.6 | 2.8 | 6.8 |
| noisy_drift_L2 | 3 | 0.4 | 45.6 | 2.8 | 6.8 |
| noisy_drift_L2 | 4 | 0.0 | 49.8 | 2.6 | 9.1 |
| noisy_drift_L2 | 4 | 0.1 | 49.8 | 2.6 | 9.1 |
| noisy_drift_L2 | 4 | 0.2 | 49.8 | 2.6 | 9.1 |
| noisy_drift_L2 | 4 | 0.3 | 49.8 | 2.6 | 9.1 |
| noisy_drift_L2 | 4 | 0.4 | 49.8 | 2.6 | 9.1 |
| noisy_drift_L2 | 5 | 0.0 | 54.1 | 2.6 | 10.8 |
| noisy_drift_L2 | 5 | 0.1 | 54.1 | 2.6 | 10.8 |
| noisy_drift_L2 | 5 | 0.2 | 54.1 | 2.6 | 10.8 |
| noisy_drift_L2 | 5 | 0.3 | 54.1 | 2.6 | 10.8 |
| noisy_drift_L2 | 5 | 0.4 | 54.1 | 2.6 | 10.8 |
| noisy_drift_L2 | 6 | 0.0 | 63.0 | 2.2 | 14.4 |
| noisy_drift_L2 | 6 | 0.1 | 63.0 | 2.2 | 14.4 |
| noisy_drift_L2 | 6 | 0.2 | 63.0 | 2.2 | 14.4 |
| noisy_drift_L2 | 6 | 0.3 | 63.0 | 2.2 | 14.4 |
| noisy_drift_L2 | 6 | 0.4 | 63.0 | 2.2 | 14.4 |
| noisy_drift_L2 | 8 | 0.0 | 70.6 | 1.8 | 17.2 |
| noisy_drift_L2 | 8 | 0.1 | 70.6 | 1.8 | 17.2 |
| noisy_drift_L2 | 8 | 0.2 | 70.6 | 1.8 | 17.2 |
| noisy_drift_L2 | 8 | 0.3 | 70.6 | 1.8 | 17.2 |
| noisy_drift_L2 | 8 | 0.4 | 70.6 | 1.8 | 17.2 |
| noisy_drift_L3 | 1 | 0.0 | 28.6 | 14.4 | 1.6 |
| noisy_drift_L3 | 1 | 0.1 | 28.6 | 14.4 | 1.6 |
| noisy_drift_L3 | 1 | 0.2 | 28.6 | 14.4 | 1.6 |
| noisy_drift_L3 | 1 | 0.3 | 28.6 | 14.4 | 1.6 |
| noisy_drift_L3 | 1 | 0.4 | 28.6 | 14.4 | 1.6 |
| noisy_drift_L3 | 2 | 0.0 | 53.9 | 13.2 | 2.8 |
| noisy_drift_L3 | 2 | 0.1 | 53.9 | 13.2 | 2.8 |
| noisy_drift_L3 | 2 | 0.2 | 53.9 | 13.2 | 2.8 |
| noisy_drift_L3 | 2 | 0.3 | 53.9 | 13.2 | 2.8 |
| noisy_drift_L3 | 2 | 0.4 | 53.9 | 13.2 | 2.8 |
| noisy_drift_L3 | 3 | 0.0 | 75.1 | 11.8 | 3.7 |
| noisy_drift_L3 | 3 | 0.1 | 75.1 | 11.8 | 3.7 |
| noisy_drift_L3 | 3 | 0.2 | 75.1 | 11.8 | 3.7 |
| noisy_drift_L3 | 3 | 0.3 | 75.1 | 11.8 | 3.7 |
| noisy_drift_L3 | 3 | 0.4 | 75.1 | 11.8 | 3.7 |
| noisy_drift_L3 | 4 | 0.0 | 48.3 | 3.0 | 6.8 |
| noisy_drift_L3 | 4 | 0.1 | 48.3 | 3.0 | 6.8 |
| noisy_drift_L3 | 4 | 0.2 | 48.3 | 3.0 | 6.8 |
| noisy_drift_L3 | 4 | 0.3 | 48.3 | 3.0 | 6.8 |
| noisy_drift_L3 | 4 | 0.4 | 48.3 | 3.0 | 6.8 |
| noisy_drift_L3 | 5 | 0.0 | 54.2 | 3.0 | 8.5 |
| noisy_drift_L3 | 5 | 0.1 | 54.2 | 3.0 | 8.5 |
| noisy_drift_L3 | 5 | 0.2 | 54.2 | 3.0 | 8.5 |
| noisy_drift_L3 | 5 | 0.3 | 54.2 | 3.0 | 8.5 |
| noisy_drift_L3 | 5 | 0.4 | 54.2 | 3.0 | 8.5 |
| noisy_drift_L3 | 6 | 0.0 | 58.5 | 3.0 | 9.5 |
| noisy_drift_L3 | 6 | 0.1 | 58.5 | 3.0 | 9.5 |
| noisy_drift_L3 | 6 | 0.2 | 58.5 | 3.0 | 9.5 |
| noisy_drift_L3 | 6 | 0.3 | 58.5 | 3.0 | 9.5 |
| noisy_drift_L3 | 6 | 0.4 | 58.5 | 3.0 | 9.5 |
| noisy_drift_L3 | 8 | 0.0 | 69.8 | 2.6 | 12.7 |
| noisy_drift_L3 | 8 | 0.1 | 69.8 | 2.6 | 12.7 |
| noisy_drift_L3 | 8 | 0.2 | 69.8 | 2.6 | 12.7 |
| noisy_drift_L3 | 8 | 0.3 | 69.8 | 2.6 | 12.7 |
| noisy_drift_L3 | 8 | 0.4 | 69.8 | 2.6 | 12.7 |
| noisy_drift_L4 | 1 | 0.0 | 24.8 | 12.4 | 0.8 |
| noisy_drift_L4 | 1 | 0.1 | 24.8 | 12.4 | 0.8 |
| noisy_drift_L4 | 1 | 0.2 | 24.8 | 12.4 | 0.8 |
| noisy_drift_L4 | 1 | 0.3 | 24.8 | 12.4 | 0.8 |
| noisy_drift_L4 | 1 | 0.4 | 24.8 | 12.4 | 0.8 |
| noisy_drift_L4 | 2 | 0.0 | 44.3 | 10.8 | 1.4 |
| noisy_drift_L4 | 2 | 0.1 | 44.3 | 10.8 | 1.4 |
| noisy_drift_L4 | 2 | 0.2 | 44.3 | 10.8 | 1.4 |
| noisy_drift_L4 | 2 | 0.3 | 44.3 | 10.8 | 1.4 |
| noisy_drift_L4 | 2 | 0.4 | 44.3 | 10.8 | 1.4 |
| noisy_drift_L4 | 3 | 0.0 | 65.9 | 10.4 | 2.9 |
| noisy_drift_L4 | 3 | 0.1 | 65.9 | 10.4 | 2.9 |
| noisy_drift_L4 | 3 | 0.2 | 65.9 | 10.4 | 2.9 |
| noisy_drift_L4 | 3 | 0.3 | 65.9 | 10.4 | 2.9 |
| noisy_drift_L4 | 3 | 0.4 | 65.9 | 10.4 | 2.9 |
| noisy_drift_L4 | 4 | 0.0 | 85.6 | 9.8 | 3.8 |
| noisy_drift_L4 | 4 | 0.1 | 85.6 | 9.8 | 3.8 |
| noisy_drift_L4 | 4 | 0.2 | 85.6 | 9.8 | 3.8 |
| noisy_drift_L4 | 4 | 0.3 | 85.6 | 9.8 | 3.8 |
| noisy_drift_L4 | 4 | 0.4 | 85.6 | 9.8 | 3.8 |
| noisy_drift_L4 | 5 | 0.0 | 55.5 | 2.6 | 9.0 |
| noisy_drift_L4 | 5 | 0.1 | 55.5 | 2.6 | 9.0 |
| noisy_drift_L4 | 5 | 0.2 | 55.5 | 2.6 | 9.0 |
| noisy_drift_L4 | 5 | 0.3 | 55.5 | 2.6 | 9.0 |
| noisy_drift_L4 | 5 | 0.4 | 55.5 | 2.6 | 9.0 |
| noisy_drift_L4 | 6 | 0.0 | 61.2 | 2.6 | 10.7 |
| noisy_drift_L4 | 6 | 0.1 | 61.2 | 2.6 | 10.7 |
| noisy_drift_L4 | 6 | 0.2 | 61.2 | 2.6 | 10.7 |
| noisy_drift_L4 | 6 | 0.3 | 61.2 | 2.6 | 10.7 |
| noisy_drift_L4 | 6 | 0.4 | 61.2 | 2.6 | 10.7 |
| noisy_drift_L4 | 8 | 0.0 | 68.4 | 2.4 | 12.8 |
| noisy_drift_L4 | 8 | 0.1 | 68.4 | 2.4 | 12.8 |
| noisy_drift_L4 | 8 | 0.2 | 68.4 | 2.4 | 12.8 |
| noisy_drift_L4 | 8 | 0.3 | 68.4 | 2.4 | 12.8 |
| noisy_drift_L4 | 8 | 0.4 | 68.4 | 2.4 | 12.8 |
| noisy_drift_L5 | 1 | 0.0 | 22.0 | 10.6 | 1.3 |
| noisy_drift_L5 | 1 | 0.1 | 22.0 | 10.6 | 1.3 |
| noisy_drift_L5 | 1 | 0.2 | 22.0 | 10.6 | 1.3 |
| noisy_drift_L5 | 1 | 0.3 | 22.0 | 10.6 | 1.3 |
| noisy_drift_L5 | 1 | 0.4 | 22.0 | 10.6 | 1.3 |
| noisy_drift_L5 | 2 | 0.0 | 41.7 | 10.0 | 2.1 |
| noisy_drift_L5 | 2 | 0.1 | 41.7 | 10.0 | 2.1 |
| noisy_drift_L5 | 2 | 0.2 | 41.7 | 10.0 | 2.1 |
| noisy_drift_L5 | 2 | 0.3 | 41.7 | 10.0 | 2.1 |
| noisy_drift_L5 | 2 | 0.4 | 41.7 | 10.0 | 2.1 |
| noisy_drift_L5 | 3 | 0.0 | 60.2 | 9.2 | 4.4 |
| noisy_drift_L5 | 3 | 0.1 | 60.2 | 9.2 | 4.4 |
| noisy_drift_L5 | 3 | 0.2 | 60.2 | 9.2 | 4.4 |
| noisy_drift_L5 | 3 | 0.3 | 60.2 | 9.2 | 4.4 |
| noisy_drift_L5 | 3 | 0.4 | 60.2 | 9.2 | 4.4 |
| noisy_drift_L5 | 4 | 0.0 | 76.1 | 8.6 | 6.1 |
| noisy_drift_L5 | 4 | 0.1 | 76.1 | 8.6 | 6.1 |
| noisy_drift_L5 | 4 | 0.2 | 76.1 | 8.6 | 6.1 |
| noisy_drift_L5 | 4 | 0.3 | 76.1 | 8.6 | 6.1 |
| noisy_drift_L5 | 4 | 0.4 | 76.1 | 8.6 | 6.1 |
| noisy_drift_L5 | 5 | 0.0 | 93.0 | 8.6 | 5.9 |
| noisy_drift_L5 | 5 | 0.1 | 93.0 | 8.6 | 5.9 |
| noisy_drift_L5 | 5 | 0.2 | 93.0 | 8.6 | 5.9 |
| noisy_drift_L5 | 5 | 0.3 | 93.0 | 8.6 | 5.9 |
| noisy_drift_L5 | 5 | 0.4 | 93.0 | 8.6 | 5.9 |
| noisy_drift_L5 | 6 | 0.0 | 65.1 | 2.6 | 8.5 |
| noisy_drift_L5 | 6 | 0.1 | 65.1 | 2.6 | 8.5 |
| noisy_drift_L5 | 6 | 0.2 | 65.1 | 2.6 | 8.5 |
| noisy_drift_L5 | 6 | 0.3 | 65.1 | 2.6 | 8.5 |
| noisy_drift_L5 | 6 | 0.4 | 65.1 | 2.6 | 8.5 |
| noisy_drift_L5 | 8 | 0.0 | 71.3 | 2.2 | 13.1 |
| noisy_drift_L5 | 8 | 0.1 | 71.3 | 2.2 | 13.1 |
| noisy_drift_L5 | 8 | 0.2 | 71.3 | 2.2 | 13.1 |
| noisy_drift_L5 | 8 | 0.3 | 71.3 | 2.2 | 13.1 |
| noisy_drift_L5 | 8 | 0.4 | 71.3 | 2.2 | 13.1 |

## main: runs summary

| workload | method | cumulative_ms | churn | spurious_creates | adaptation_delay_windows |
| --- | --- | --- | --- | --- | --- |
| abrupt | CostAmortized(b=1.0) | 3604.6 | 3.0 | 0.0 | 1.0 |
| abrupt | Fixed | 6634.1 | 1.0 | 0.0 | 20.0 |
| abrupt | Immediate | 3611.2 | 3.0 | 0.0 | 1.0 |
| abrupt | NoIndex | 10841.9 | 0.0 | 0.0 | 20.0 |
| abrupt | Oracle | 3490.6 | 3.0 | 0.0 | 0.0 |
| abrupt | Sustained(k=3,d=0.2) | 4023.7 | 3.0 | 0.0 | 3.0 |
| gradual | CostAmortized(b=1.0) | 4213.1 | 3.0 | 0.0 | 3.3 |
| gradual | Fixed | 6462.6 | 1.0 | 0.0 | 20.0 |
| gradual | Immediate | 4151.9 | 4.2 | 0.3 | 0.8 |
| gradual | NoIndex | 10462.5 | 0.0 | 0.0 | 20.0 |
| gradual | Oracle | 4174.0 | 3.0 | 0.0 | 0.0 |
| gradual | Sustained(k=3,d=0.2) | 4538.1 | 3.0 | 0.0 | 6.1 |
| noisy | CostAmortized(b=1.0) | 7746.3 | 32.6 | 8.1 |  |
| noisy | Fixed | 5941.8 | 1.0 | 0.0 |  |
| noisy | Immediate | 7519.3 | 32.6 | 8.1 |  |
| noisy | NoIndex | 11056.5 | 0.0 | 0.0 |  |
| noisy | Oracle | 5738.2 | 1.0 | 0.0 |  |
| noisy | Sustained(k=3,d=0.2) | 5786.8 | 1.0 | 0.0 |  |
| noisy_chained | CostAmortized(b=1.0) | 7192.3 | 31.4 | 8.6 |  |
| noisy_chained | Fixed | 6156.0 | 1.0 | 0.0 |  |
| noisy_chained | Immediate | 7249.2 | 31.4 | 8.6 |  |
| noisy_chained | NoIndex | 10754.6 | 0.0 | 0.0 |  |
| noisy_chained | Oracle | 6188.5 | 1.0 | 0.0 |  |
| noisy_chained | Sustained(k=3,d=0.2) | 6345.0 | 3.2 | 0.7 |  |
| noisy_drift | CostAmortized(b=1.0) | 7121.9 | 30.0 | 7.5 | 1.6 |
| noisy_drift | Fixed | 7353.3 | 1.0 | 0.0 | 20.0 |
| noisy_drift | Immediate | 7284.8 | 30.0 | 7.5 | 1.6 |
| noisy_drift | NoIndex | 10741.5 | 0.0 | 0.0 | 20.0 |
| noisy_drift | Oracle | 5528.8 | 3.0 | 0.0 | 0.0 |
| noisy_drift | Sustained(k=3,d=0.2) | 5968.3 | 3.0 | 0.0 | 7.6 |
| noisy_drift_chained | CostAmortized(b=1.0) | 6982.0 | 29.2 | 7.7 | 1.0 |
| noisy_drift_chained | Fixed | 7084.3 | 1.0 | 0.0 | 20.0 |
| noisy_drift_chained | Immediate | 7166.3 | 29.2 | 7.7 | 1.0 |
| noisy_drift_chained | NoIndex | 10812.2 | 0.0 | 0.0 | 20.0 |
| noisy_drift_chained | Oracle | 5830.9 | 3.0 | 0.0 | 0.0 |
| noisy_drift_chained | Sustained(k=3,d=0.2) | 6436.2 | 5.2 | 0.9 | 4.9 |
| stable | CostAmortized(b=1.0) | 3789.6 | 1.0 | 0.0 |  |
| stable | Fixed | 3679.4 | 1.0 | 0.0 |  |
| stable | Immediate | 3773.2 | 1.0 | 0.0 |  |
| stable | NoIndex | 10641.6 | 0.0 | 0.0 |  |
| stable | Oracle | 3744.1 | 1.0 | 0.0 |  |
| stable | Sustained(k=3,d=0.2) | 3714.8 | 1.0 | 0.0 |  |

## main: hindsight summary

| workload | hindsight_ms | oracle_replay_ms | hindsight_changes | hindsight_indexed_burst_windows |
| --- | --- | --- | --- | --- |
| abrupt | 3420.3 | 3420.3 | 2.0 | 0.0 |
| gradual | 3972.6 | 4018.8 | 2.0 | 0.0 |
| noisy | 4450.6 | 5436.7 | 15.1 | 11.2 |
| noisy_chained | 4442.8 | 5926.6 | 15.8 | 14.4 |
| noisy_drift | 4304.7 | 5246.1 | 14.0 | 10.5 |
| noisy_drift_chained | 4297.3 | 5703.4 | 13.8 | 13.2 |
| stable | 3470.7 | 3470.7 | 1.0 | 0.0 |

## main: grid summary

| workload | k | delta | pct_above_hindsight | churn | delay |
| --- | --- | --- | --- | --- | --- |
| abrupt | 1 | 0.0 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.1 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.2 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.3 | 4.8 | 3.0 | 1.0 |
| abrupt | 1 | 0.4 | 4.8 | 3.0 | 1.0 |
| abrupt | 2 | 0.0 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.1 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.2 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.3 | 9.6 | 3.0 | 2.0 |
| abrupt | 2 | 0.4 | 9.6 | 3.0 | 2.0 |
| abrupt | 3 | 0.0 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.1 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.2 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.3 | 14.5 | 3.0 | 3.0 |
| abrupt | 3 | 0.4 | 14.5 | 3.0 | 3.0 |
| abrupt | 4 | 0.0 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.1 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.2 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.3 | 19.8 | 3.0 | 4.0 |
| abrupt | 4 | 0.4 | 19.8 | 3.0 | 4.0 |
| abrupt | 5 | 0.0 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.1 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.2 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.3 | 24.3 | 3.0 | 5.0 |
| abrupt | 5 | 0.4 | 24.3 | 3.0 | 5.0 |
| abrupt | 6 | 0.0 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.1 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.2 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.3 | 29.2 | 3.0 | 6.0 |
| abrupt | 6 | 0.4 | 29.2 | 3.0 | 6.0 |
| abrupt | 8 | 0.0 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.1 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.2 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.3 | 39.1 | 3.0 | 8.0 |
| abrupt | 8 | 0.4 | 39.1 | 3.0 | 8.0 |
| gradual | 1 | 0.0 | 2.4 | 4.2 | 0.8 |
| gradual | 1 | 0.1 | 1.8 | 3.0 | 1.8 |
| gradual | 1 | 0.2 | 2.4 | 3.0 | 2.3 |
| gradual | 1 | 0.3 | 5.9 | 3.0 | 4.5 |
| gradual | 1 | 0.4 | 8.8 | 3.0 | 5.7 |
| gradual | 2 | 0.0 | 2.2 | 3.0 | 2.2 |
| gradual | 2 | 0.1 | 5.2 | 3.0 | 4.1 |
| gradual | 2 | 0.2 | 7.3 | 3.0 | 5.1 |
| gradual | 2 | 0.3 | 10.4 | 3.0 | 6.2 |
| gradual | 2 | 0.4 | 14.1 | 3.0 | 7.3 |
| gradual | 3 | 0.0 | 3.7 | 3.0 | 3.2 |
| gradual | 3 | 0.1 | 8.4 | 3.0 | 5.4 |
| gradual | 3 | 0.2 | 10.2 | 3.0 | 6.1 |
| gradual | 3 | 0.3 | 13.5 | 3.0 | 7.2 |
| gradual | 3 | 0.4 | 22.2 | 3.0 | 9.3 |
| gradual | 4 | 0.0 | 6.8 | 3.0 | 4.6 |
| gradual | 4 | 0.1 | 11.1 | 3.0 | 6.4 |
| gradual | 4 | 0.2 | 13.0 | 3.0 | 7.1 |
| gradual | 4 | 0.3 | 16.8 | 3.0 | 8.2 |
| gradual | 4 | 0.4 | 26.4 | 3.0 | 10.3 |
| gradual | 5 | 0.0 | 9.1 | 3.0 | 5.6 |
| gradual | 5 | 0.1 | 14.4 | 3.0 | 7.4 |
| gradual | 5 | 0.2 | 16.3 | 3.0 | 8.1 |
| gradual | 5 | 0.3 | 20.7 | 3.0 | 9.2 |
| gradual | 5 | 0.4 | 30.5 | 3.0 | 11.3 |
| gradual | 6 | 0.0 | 12.4 | 3.0 | 6.6 |
| gradual | 6 | 0.1 | 17.9 | 3.0 | 8.4 |
| gradual | 6 | 0.2 | 20.4 | 3.0 | 9.1 |
| gradual | 6 | 0.3 | 25.2 | 3.0 | 10.2 |
| gradual | 6 | 0.4 | 34.4 | 3.0 | 12.3 |
| gradual | 8 | 0.0 | 19.5 | 3.0 | 8.6 |
| gradual | 8 | 0.1 | 26.1 | 3.0 | 10.4 |
| gradual | 8 | 0.2 | 29.2 | 3.0 | 11.1 |
| gradual | 8 | 0.3 | 33.5 | 3.0 | 12.2 |
| gradual | 8 | 0.4 | 42.8 | 3.0 | 14.3 |
| noisy | 1 | 0.0 | 58.2 | 32.6 |  |
| noisy | 1 | 0.1 | 58.2 | 32.6 |  |
| noisy | 1 | 0.2 | 58.2 | 32.6 |  |
| noisy | 1 | 0.3 | 58.2 | 32.6 |  |
| noisy | 1 | 0.4 | 58.2 | 32.6 |  |
| noisy | 2 | 0.0 | 49.5 | 12.4 |  |
| noisy | 2 | 0.1 | 49.5 | 12.4 |  |
| noisy | 2 | 0.2 | 49.5 | 12.4 |  |
| noisy | 2 | 0.3 | 49.5 | 12.4 |  |
| noisy | 2 | 0.4 | 49.5 | 12.4 |  |
| noisy | 3 | 0.0 | 21.3 | 1.0 |  |
| noisy | 3 | 0.1 | 21.3 | 1.0 |  |
| noisy | 3 | 0.2 | 21.3 | 1.0 |  |
| noisy | 3 | 0.3 | 21.3 | 1.0 |  |
| noisy | 3 | 0.4 | 21.3 | 1.0 |  |
| noisy | 4 | 0.0 | 21.3 | 1.0 |  |
| noisy | 4 | 0.1 | 21.3 | 1.0 |  |
| noisy | 4 | 0.2 | 21.3 | 1.0 |  |
| noisy | 4 | 0.3 | 21.3 | 1.0 |  |
| noisy | 4 | 0.4 | 21.3 | 1.0 |  |
| noisy | 5 | 0.0 | 21.3 | 1.0 |  |
| noisy | 5 | 0.1 | 21.3 | 1.0 |  |
| noisy | 5 | 0.2 | 21.3 | 1.0 |  |
| noisy | 5 | 0.3 | 21.3 | 1.0 |  |
| noisy | 5 | 0.4 | 21.3 | 1.0 |  |
| noisy | 6 | 0.0 | 21.3 | 1.0 |  |
| noisy | 6 | 0.1 | 21.3 | 1.0 |  |
| noisy | 6 | 0.2 | 21.3 | 1.0 |  |
| noisy | 6 | 0.3 | 21.3 | 1.0 |  |
| noisy | 6 | 0.4 | 21.3 | 1.0 |  |
| noisy | 8 | 0.0 | 21.3 | 1.0 |  |
| noisy | 8 | 0.1 | 21.3 | 1.0 |  |
| noisy | 8 | 0.2 | 21.3 | 1.0 |  |
| noisy | 8 | 0.3 | 21.3 | 1.0 |  |
| noisy | 8 | 0.4 | 21.3 | 1.0 |  |
| noisy_chained | 1 | 0.0 | 55.8 | 31.4 |  |
| noisy_chained | 1 | 0.1 | 55.8 | 31.4 |  |
| noisy_chained | 1 | 0.2 | 55.8 | 31.4 |  |
| noisy_chained | 1 | 0.3 | 55.8 | 31.4 |  |
| noisy_chained | 1 | 0.4 | 55.8 | 31.4 |  |
| noisy_chained | 2 | 0.0 | 57.2 | 13.8 |  |
| noisy_chained | 2 | 0.1 | 57.2 | 13.8 |  |
| noisy_chained | 2 | 0.2 | 57.2 | 13.8 |  |
| noisy_chained | 2 | 0.3 | 57.2 | 13.8 |  |
| noisy_chained | 2 | 0.4 | 57.2 | 13.8 |  |
| noisy_chained | 3 | 0.0 | 39.4 | 3.2 |  |
| noisy_chained | 3 | 0.1 | 39.4 | 3.2 |  |
| noisy_chained | 3 | 0.2 | 39.4 | 3.2 |  |
| noisy_chained | 3 | 0.3 | 39.4 | 3.2 |  |
| noisy_chained | 3 | 0.4 | 39.4 | 3.2 |  |
| noisy_chained | 4 | 0.0 | 36.6 | 2.0 |  |
| noisy_chained | 4 | 0.1 | 36.6 | 2.0 |  |
| noisy_chained | 4 | 0.2 | 36.6 | 2.0 |  |
| noisy_chained | 4 | 0.3 | 36.6 | 2.0 |  |
| noisy_chained | 4 | 0.4 | 36.6 | 2.0 |  |
| noisy_chained | 5 | 0.0 | 33.7 | 1.2 |  |
| noisy_chained | 5 | 0.1 | 33.7 | 1.2 |  |
| noisy_chained | 5 | 0.2 | 33.7 | 1.2 |  |
| noisy_chained | 5 | 0.3 | 33.7 | 1.2 |  |
| noisy_chained | 5 | 0.4 | 33.7 | 1.2 |  |
| noisy_chained | 6 | 0.0 | 32.6 | 1.0 |  |
| noisy_chained | 6 | 0.1 | 32.6 | 1.0 |  |
| noisy_chained | 6 | 0.2 | 32.6 | 1.0 |  |
| noisy_chained | 6 | 0.3 | 32.6 | 1.0 |  |
| noisy_chained | 6 | 0.4 | 32.6 | 1.0 |  |
| noisy_chained | 8 | 0.0 | 32.6 | 1.0 |  |
| noisy_chained | 8 | 0.1 | 32.6 | 1.0 |  |
| noisy_chained | 8 | 0.2 | 32.6 | 1.0 |  |
| noisy_chained | 8 | 0.3 | 32.6 | 1.0 |  |
| noisy_chained | 8 | 0.4 | 32.6 | 1.0 |  |
| noisy_drift | 1 | 0.0 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.1 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.2 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.3 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 1 | 0.4 | 57.2 | 30.0 | 1.6 |
| noisy_drift | 2 | 0.0 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.1 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.2 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.3 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 2 | 0.4 | 52.2 | 12.6 | 5.1 |
| noisy_drift | 3 | 0.0 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.1 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.2 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.3 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 3 | 0.4 | 34.5 | 3.0 | 7.6 |
| noisy_drift | 4 | 0.0 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.1 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.2 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.3 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 4 | 0.4 | 41.2 | 2.6 | 10.4 |
| noisy_drift | 5 | 0.0 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.1 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.2 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.3 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 5 | 0.4 | 45.9 | 2.6 | 11.8 |
| noisy_drift | 6 | 0.0 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.1 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.2 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.3 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 6 | 0.4 | 52.1 | 2.2 | 14.8 |
| noisy_drift | 8 | 0.0 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.1 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.2 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.3 | 63.7 | 1.0 | 20.0 |
| noisy_drift | 8 | 0.4 | 63.7 | 1.0 | 20.0 |
| noisy_drift_chained | 1 | 0.0 | 56.0 | 29.2 | 1.0 |
| noisy_drift_chained | 1 | 0.1 | 56.0 | 29.2 | 1.0 |
| noisy_drift_chained | 1 | 0.2 | 56.0 | 29.2 | 1.0 |
| noisy_drift_chained | 1 | 0.3 | 56.0 | 29.2 | 1.0 |
| noisy_drift_chained | 1 | 0.4 | 56.0 | 29.2 | 1.0 |
| noisy_drift_chained | 2 | 0.0 | 63.3 | 15.8 | 1.8 |
| noisy_drift_chained | 2 | 0.1 | 63.3 | 15.8 | 1.8 |
| noisy_drift_chained | 2 | 0.2 | 63.3 | 15.8 | 1.8 |
| noisy_drift_chained | 2 | 0.3 | 63.3 | 15.8 | 1.8 |
| noisy_drift_chained | 2 | 0.4 | 63.0 | 15.6 | 2.7 |
| noisy_drift_chained | 3 | 0.0 | 47.9 | 5.2 | 4.9 |
| noisy_drift_chained | 3 | 0.1 | 47.9 | 5.2 | 4.9 |
| noisy_drift_chained | 3 | 0.2 | 47.9 | 5.2 | 4.9 |
| noisy_drift_chained | 3 | 0.3 | 47.9 | 5.2 | 4.9 |
| noisy_drift_chained | 3 | 0.4 | 47.5 | 5.0 | 6.9 |
| noisy_drift_chained | 4 | 0.0 | 54.3 | 3.8 | 9.5 |
| noisy_drift_chained | 4 | 0.1 | 54.3 | 3.8 | 9.5 |
| noisy_drift_chained | 4 | 0.2 | 54.3 | 3.8 | 9.5 |
| noisy_drift_chained | 4 | 0.3 | 54.3 | 3.8 | 9.5 |
| noisy_drift_chained | 4 | 0.4 | 54.3 | 3.8 | 9.5 |
| noisy_drift_chained | 5 | 0.0 | 57.7 | 2.2 | 13.9 |
| noisy_drift_chained | 5 | 0.1 | 57.7 | 2.2 | 13.9 |
| noisy_drift_chained | 5 | 0.2 | 57.7 | 2.2 | 13.9 |
| noisy_drift_chained | 5 | 0.3 | 57.7 | 2.2 | 13.9 |
| noisy_drift_chained | 5 | 0.4 | 57.7 | 2.2 | 13.9 |
| noisy_drift_chained | 6 | 0.0 | 60.9 | 1.8 | 15.1 |
| noisy_drift_chained | 6 | 0.1 | 60.9 | 1.8 | 15.1 |
| noisy_drift_chained | 6 | 0.2 | 60.9 | 1.8 | 15.1 |
| noisy_drift_chained | 6 | 0.3 | 60.9 | 1.8 | 15.1 |
| noisy_drift_chained | 6 | 0.4 | 60.9 | 1.8 | 15.1 |
| noisy_drift_chained | 8 | 0.0 | 66.6 | 1.2 | 18.7 |
| noisy_drift_chained | 8 | 0.1 | 66.6 | 1.2 | 18.7 |
| noisy_drift_chained | 8 | 0.2 | 66.6 | 1.2 | 18.7 |
| noisy_drift_chained | 8 | 0.3 | 66.6 | 1.2 | 18.7 |
| noisy_drift_chained | 8 | 0.4 | 66.6 | 1.2 | 18.7 |
| stable | 1 | 0.0 | 0.0 | 1.0 |  |
| stable | 1 | 0.1 | 0.0 | 1.0 |  |
| stable | 1 | 0.2 | 0.0 | 1.0 |  |
| stable | 1 | 0.3 | 0.0 | 1.0 |  |
| stable | 1 | 0.4 | 0.0 | 1.0 |  |
| stable | 2 | 0.0 | 0.0 | 1.0 |  |
| stable | 2 | 0.1 | 0.0 | 1.0 |  |
| stable | 2 | 0.2 | 0.0 | 1.0 |  |
| stable | 2 | 0.3 | 0.0 | 1.0 |  |
| stable | 2 | 0.4 | 0.0 | 1.0 |  |
| stable | 3 | 0.0 | 0.0 | 1.0 |  |
| stable | 3 | 0.1 | 0.0 | 1.0 |  |
| stable | 3 | 0.2 | 0.0 | 1.0 |  |
| stable | 3 | 0.3 | 0.0 | 1.0 |  |
| stable | 3 | 0.4 | 0.0 | 1.0 |  |
| stable | 4 | 0.0 | 0.0 | 1.0 |  |
| stable | 4 | 0.1 | 0.0 | 1.0 |  |
| stable | 4 | 0.2 | 0.0 | 1.0 |  |
| stable | 4 | 0.3 | 0.0 | 1.0 |  |
| stable | 4 | 0.4 | 0.0 | 1.0 |  |
| stable | 5 | 0.0 | 0.0 | 1.0 |  |
| stable | 5 | 0.1 | 0.0 | 1.0 |  |
| stable | 5 | 0.2 | 0.0 | 1.0 |  |
| stable | 5 | 0.3 | 0.0 | 1.0 |  |
| stable | 5 | 0.4 | 0.0 | 1.0 |  |
| stable | 6 | 0.0 | 0.0 | 1.0 |  |
| stable | 6 | 0.1 | 0.0 | 1.0 |  |
| stable | 6 | 0.2 | 0.0 | 1.0 |  |
| stable | 6 | 0.3 | 0.0 | 1.0 |  |
| stable | 6 | 0.4 | 0.0 | 1.0 |  |
| stable | 8 | 0.0 | 0.0 | 1.0 |  |
| stable | 8 | 0.1 | 0.0 | 1.0 |  |
| stable | 8 | 0.2 | 0.0 | 1.0 |  |
| stable | 8 | 0.3 | 0.0 | 1.0 |  |
| stable | 8 | 0.4 | 0.0 | 1.0 |  |

## v2: runs summary

| workload | method | cumulative_ms | churn | spurious_creates | adaptation_delay_windows |
| --- | --- | --- | --- | --- | --- |
| abrupt | APSC | 3683.3 | 3.0 | 0.0 | 2.0 |
| abrupt | APSC-v2 (k0=3) | 3729.3 | 3.0 | 0.0 | 3.0 |
| abrupt | CostAmortized(b=1.0) | 3532.5 | 3.0 | 0.0 | 1.0 |
| abrupt | CostAmortized(b=8.0) | 4115.8 | 3.0 | 0.0 | 4.8 |
| abrupt | Immediate | 3524.1 | 3.0 | 0.0 | 1.0 |
| abrupt | Oracle | 3373.2 | 3.0 | 0.0 | 0.0 |
| abrupt | Sustained(k=3,d=0.2) | 3793.6 | 3.0 | 0.0 | 3.0 |
| abrupt | WFA (WFIT core) | 3587.2 | 3.0 | 0.0 | 1.0 |
| gradual | APSC | 4038.5 | 3.0 | 0.0 | 3.4 |
| gradual | APSC-v2 (k0=3) | 4024.7 | 3.0 | 0.0 | 3.9 |
| gradual | CostAmortized(b=1.0) | 4061.7 | 3.0 | 0.0 | 3.8 |
| gradual | CostAmortized(b=8.0) | 4707.3 | 3.0 | 0.0 | 9.5 |
| gradual | Immediate | 3903.5 | 3.8 | 0.3 | 1.6 |
| gradual | Oracle | 3875.7 | 3.0 | 0.0 | 0.0 |
| gradual | Sustained(k=3,d=0.2) | 4225.8 | 3.0 | 0.0 | 6.0 |
| gradual | WFA (WFIT core) | 4092.1 | 3.0 | 0.0 | 4.5 |
| noisy | APSC | 5816.2 | 5.8 | 1.2 |  |
| noisy | APSC-v2 (k0=3) | 5470.4 | 3.8 | 0.7 |  |
| noisy | CostAmortized(b=1.0) | 6869.2 | 31.4 | 7.7 |  |
| noisy | CostAmortized(b=8.0) | 5054.5 | 1.0 | 0.0 |  |
| noisy | Immediate | 6941.6 | 31.4 | 7.7 |  |
| noisy | Oracle | 5096.5 | 1.0 | 0.0 |  |
| noisy | Sustained(k=3,d=0.2) | 5180.4 | 1.0 | 0.0 |  |
| noisy | WFA (WFIT core) | 6696.2 | 27.8 | 6.9 |  |
| noisy_drift | APSC | 6063.5 | 6.6 | 1.1 | 4.9 |
| noisy_drift | APSC-v2 (k0=3) | 5649.7 | 4.6 | 0.6 | 4.9 |
| noisy_drift | CostAmortized(b=1.0) | 6625.1 | 32.0 | 7.5 | 1.1 |
| noisy_drift | CostAmortized(b=8.0) | 5701.6 | 3.0 | 0.0 | 10.1 |
| noisy_drift | Immediate | 6680.2 | 32.0 | 7.5 | 1.1 |
| noisy_drift | Oracle | 4918.4 | 3.0 | 0.0 | 0.0 |
| noisy_drift | Sustained(k=3,d=0.2) | 5539.8 | 3.0 | 0.0 | 7.7 |
| noisy_drift | WFA (WFIT core) | 6675.3 | 27.6 | 6.4 | 1.4 |
| noisy_drift_L1 | APSC | 5187.8 | 3.0 | 0.0 | 2.0 |
| noisy_drift_L1 | APSC-v2 (k0=3) | 5129.0 | 3.0 | 0.0 | 2.0 |
| noisy_drift_L1 | CostAmortized(b=1.0) | 7971.8 | 41.2 | 9.8 | 1.0 |
| noisy_drift_L1 | CostAmortized(b=8.0) | 5560.3 | 3.0 | 0.0 | 8.2 |
| noisy_drift_L1 | Immediate | 7962.4 | 41.2 | 9.8 | 1.0 |
| noisy_drift_L1 | Oracle | 4882.9 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L1 | Sustained(k=3,d=0.2) | 5621.3 | 2.8 | 0.0 | 8.8 |
| noisy_drift_L1 | WFA (WFIT core) | 7534.0 | 32.6 | 8.2 | 1.3 |
| noisy_drift_L2 | APSC | 5965.3 | 8.6 | 1.6 | 2.1 |
| noisy_drift_L2 | APSC-v2 (k0=3) | 5404.8 | 5.6 | 0.8 | 2.1 |
| noisy_drift_L2 | CostAmortized(b=1.0) | 5577.3 | 22.0 | 5.3 | 0.9 |
| noisy_drift_L2 | CostAmortized(b=8.0) | 5687.4 | 3.0 | 0.0 | 5.9 |
| noisy_drift_L2 | Immediate | 5638.1 | 22.0 | 5.3 | 0.9 |
| noisy_drift_L2 | Oracle | 5050.8 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L2 | Sustained(k=3,d=0.2) | 5338.3 | 3.0 | 0.0 | 3.4 |
| noisy_drift_L2 | WFA (WFIT core) | 6258.9 | 21.4 | 5.1 | 1.0 |
| noisy_drift_L3 | APSC | 5390.9 | 16.4 | 3.9 | 1.4 |
| noisy_drift_L3 | APSC-v2 (k0=3) | 5711.4 | 16.0 | 3.8 | 1.7 |
| noisy_drift_L3 | CostAmortized(b=1.0) | 4912.2 | 16.4 | 3.9 | 1.4 |
| noisy_drift_L3 | CostAmortized(b=8.0) | 5779.8 | 4.2 | 0.4 | 6.0 |
| noisy_drift_L3 | Immediate | 5071.1 | 16.4 | 3.9 | 1.4 |
| noisy_drift_L3 | Oracle | 5128.6 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L3 | Sustained(k=3,d=0.2) | 6861.6 | 12.8 | 3.1 | 3.4 |
| noisy_drift_L3 | WFA (WFIT core) | 5053.9 | 16.0 | 3.9 | 1.4 |
| noisy_drift_L5 | APSC | 4923.6 | 9.6 | 2.1 | 2.3 |
| noisy_drift_L5 | APSC-v2 (k0=3) | 5280.6 | 8.8 | 1.9 | 3.7 |
| noisy_drift_L5 | CostAmortized(b=1.0) | 4367.8 | 10.0 | 2.2 | 1.6 |
| noisy_drift_L5 | CostAmortized(b=8.0) | 6092.7 | 6.8 | 1.6 | 10.0 |
| noisy_drift_L5 | Immediate | 4320.6 | 10.0 | 2.2 | 1.6 |
| noisy_drift_L5 | Oracle | 5258.8 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L5 | Sustained(k=3,d=0.2) | 5484.4 | 8.4 | 1.9 | 4.1 |
| noisy_drift_L5 | WFA (WFIT core) | 4495.8 | 9.4 | 2.1 | 1.7 |
| stable | APSC | 3548.7 | 1.0 | 0.0 |  |
| stable | APSC-v2 (k0=3) | 3572.6 | 1.0 | 0.0 |  |
| stable | CostAmortized(b=1.0) | 3565.2 | 1.0 | 0.0 |  |
| stable | CostAmortized(b=8.0) | 3536.3 | 1.0 | 0.0 |  |
| stable | Immediate | 3483.7 | 1.0 | 0.0 |  |
| stable | Oracle | 3623.4 | 1.0 | 0.0 |  |
| stable | Sustained(k=3,d=0.2) | 3535.3 | 1.0 | 0.0 |  |
| stable | WFA (WFIT core) | 3551.6 | 1.0 | 0.0 |  |

## pg: runs summary

| workload | method | cumulative_ms | churn | spurious_creates | adaptation_delay_windows |
| --- | --- | --- | --- | --- | --- |
| abrupt | APSC | 5207.6 | 3.0 | 0.0 | 2.0 |
| abrupt | APSC-v2 (k0=3) | 5354.9 | 3.0 | 0.0 | 3.0 |
| abrupt | CostAmortized(b=1.0) | 4972.3 | 3.0 | 0.0 | 1.0 |
| abrupt | CostAmortized(b=8.0) | 5466.4 | 3.0 | 0.0 | 3.3 |
| abrupt | Immediate | 4956.2 | 3.0 | 0.0 | 1.0 |
| abrupt | Oracle | 4703.0 | 3.0 | 0.0 | 0.0 |
| abrupt | Sustained(k=3,d=0.2) | 5481.2 | 3.0 | 0.0 | 3.0 |
| abrupt | WFA (WFIT core) | 4895.9 | 3.0 | 0.0 | 1.0 |
| gradual | APSC | 5548.0 | 3.0 | 0.0 | 3.4 |
| gradual | APSC-v2 (k0=3) | 5549.3 | 3.0 | 0.0 | 3.9 |
| gradual | CostAmortized(b=1.0) | 5725.2 | 3.0 | 0.0 | 2.5 |
| gradual | CostAmortized(b=8.0) | 6142.1 | 3.0 | 0.0 | 7.4 |
| gradual | Immediate | 5645.9 | 5.0 | 0.5 | 1.1 |
| gradual | Oracle | 5597.6 | 3.0 | 0.0 | 0.0 |
| gradual | Sustained(k=3,d=0.2) | 6144.6 | 3.0 | 0.0 | 6.4 |
| gradual | WFA (WFIT core) | 5936.3 | 3.0 | 0.0 | 4.1 |
| noisy | APSC | 7620.8 | 5.0 | 1.0 |  |
| noisy | APSC-v2 (k0=3) | 7463.4 | 3.8 | 0.7 |  |
| noisy | CostAmortized(b=1.0) | 9065.9 | 32.8 | 8.1 |  |
| noisy | CostAmortized(b=8.0) | 6901.0 | 1.4 | 0.2 |  |
| noisy | Immediate | 8912.8 | 32.8 | 8.1 |  |
| noisy | Oracle | 6884.7 | 1.0 | 0.0 |  |
| noisy | Sustained(k=3,d=0.2) | 6795.5 | 1.0 | 0.0 |  |
| noisy | WFA (WFIT core) | 8890.4 | 29.4 | 7.3 |  |
| noisy_drift | APSC | 7807.0 | 6.6 | 1.3 | 3.0 |
| noisy_drift | APSC-v2 (k0=3) | 7711.8 | 5.8 | 1.1 | 3.0 |
| noisy_drift | CostAmortized(b=1.0) | 8643.2 | 30.6 | 7.4 | 1.0 |
| noisy_drift | CostAmortized(b=8.0) | 7242.6 | 3.6 | 0.2 | 3.8 |
| noisy_drift | Immediate | 8480.6 | 30.6 | 7.4 | 1.0 |
| noisy_drift | Oracle | 6679.4 | 3.0 | 0.0 | 0.0 |
| noisy_drift | Sustained(k=3,d=0.2) | 7128.5 | 3.0 | 0.0 | 3.8 |
| noisy_drift | WFA (WFIT core) | 8704.5 | 28.2 | 6.9 | 1.2 |
| noisy_drift_L1 | APSC | 7362.8 | 3.0 | 0.0 | 3.9 |
| noisy_drift_L1 | APSC-v2 (k0=3) | 7182.3 | 3.0 | 0.0 | 3.9 |
| noisy_drift_L1 | CostAmortized(b=1.0) | 10608.7 | 45.8 | 11.1 | 1.1 |
| noisy_drift_L1 | CostAmortized(b=8.0) | 7270.9 | 3.0 | 0.0 | 6.1 |
| noisy_drift_L1 | Immediate | 10490.5 | 45.8 | 11.1 | 1.1 |
| noisy_drift_L1 | Oracle | 7016.0 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L1 | Sustained(k=3,d=0.2) | 7797.8 | 2.8 | 0.0 | 8.7 |
| noisy_drift_L1 | WFA (WFIT core) | 10632.0 | 43.6 | 10.6 | 1.3 |
| noisy_drift_L2 | APSC | 8447.1 | 7.8 | 1.5 | 5.4 |
| noisy_drift_L2 | APSC-v2 (k0=3) | 7730.7 | 4.0 | 0.3 | 6.5 |
| noisy_drift_L2 | CostAmortized(b=1.0) | 7974.5 | 25.0 | 5.8 | 1.0 |
| noisy_drift_L2 | CostAmortized(b=8.0) | 7981.5 | 4.4 | 0.4 | 5.7 |
| noisy_drift_L2 | Immediate | 7937.3 | 25.0 | 5.8 | 1.0 |
| noisy_drift_L2 | Oracle | 6886.8 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L2 | Sustained(k=3,d=0.2) | 7862.8 | 3.0 | 0.0 | 6.5 |
| noisy_drift_L2 | WFA (WFIT core) | 8081.5 | 25.0 | 5.8 | 1.0 |
| noisy_drift_L3 | APSC | 7174.4 | 15.2 | 3.4 | 3.4 |
| noisy_drift_L3 | APSC-v2 (k0=3) | 7458.8 | 15.2 | 3.4 | 3.4 |
| noisy_drift_L3 | CostAmortized(b=1.0) | 6817.9 | 17.2 | 3.9 | 2.3 |
| noisy_drift_L3 | CostAmortized(b=8.0) | 8614.2 | 9.2 | 2.1 | 5.2 |
| noisy_drift_L3 | Immediate | 6694.1 | 17.2 | 3.9 | 2.3 |
| noisy_drift_L3 | Oracle | 7094.7 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L3 | Sustained(k=3,d=0.2) | 9051.4 | 12.4 | 3.1 | 4.1 |
| noisy_drift_L3 | WFA (WFIT core) | 7040.0 | 17.0 | 3.9 | 2.5 |
| noisy_drift_L5 | APSC | 5744.5 | 7.8 | 1.5 | 3.8 |
| noisy_drift_L5 | APSC-v2 (k0=3) | 5957.9 | 7.8 | 1.5 | 4.1 |
| noisy_drift_L5 | CostAmortized(b=1.0) | 5501.0 | 8.2 | 1.6 | 2.8 |
| noisy_drift_L5 | CostAmortized(b=8.0) | 6971.3 | 7.0 | 1.4 | 5.2 |
| noisy_drift_L5 | Immediate | 5451.5 | 8.2 | 1.6 | 2.8 |
| noisy_drift_L5 | Oracle | 6200.1 | 3.0 | 0.0 | 0.0 |
| noisy_drift_L5 | Sustained(k=3,d=0.2) | 6713.8 | 7.2 | 1.4 | 5.1 |
| noisy_drift_L5 | WFA (WFIT core) | 5656.3 | 8.2 | 1.6 | 3.0 |
| stable | APSC | 4719.5 | 1.0 | 0.0 |  |
| stable | APSC-v2 (k0=3) | 4745.5 | 1.0 | 0.0 |  |
| stable | CostAmortized(b=1.0) | 4971.5 | 1.0 | 0.0 |  |
| stable | CostAmortized(b=8.0) | 4737.8 | 1.0 | 0.0 |  |
| stable | Immediate | 4661.1 | 1.0 | 0.0 |  |
| stable | Oracle | 4833.1 | 1.0 | 0.0 |  |
| stable | Sustained(k=3,d=0.2) | 4765.9 | 1.0 | 0.0 |  |
| stable | WFA (WFIT core) | 4822.8 | 1.0 | 0.0 |  |

## APSC phase: measured cost (s), % above best, churn, delay

| workload | method | cost_s | pct_above_oracle | pct_above_best | churn | spurious | delay | delay_min | delay_max | runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abrupt | APSC | 3.4 | 9.0 | 1.4 | 3.0 | 0.0 | 2.0 | 2.0 | 2.0 | 10 |
| abrupt | APSC: no cost model | 3.4 | 11.0 | 3.3 | 3.0 | 0.0 | 2.0 | 2.0 | 2.0 | 10 |
| abrupt | CostAmortized(b=1.0) | 3.3 | 8.1 | 0.6 | 3.0 | 0.0 | 1.0 | 1.0 | 1.0 | 10 |
| abrupt | CostAmortized(b=8.0) | 3.8 | 23.9 | 15.2 | 3.0 | 0.0 | 4.4 | 4.0 | 5.0 | 10 |
| abrupt | Immediate | 3.3 | 7.5 | 0.0 | 3.0 | 0.0 | 1.0 | 1.0 | 1.0 | 10 |
| abrupt | Oracle | 3.1 | 0.0 | -7.0 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| abrupt | Sustained(k=3,d=0.2) | 3.6 | 15.8 | 7.8 | 3.0 | 0.0 | 3.0 | 3.0 | 3.0 | 10 |
| gradual | APSC | 3.9 | 2.4 | 3.4 | 3.0 | 0.0 | 2.7 | 1.0 | 4.0 | 10 |
| gradual | APSC: no cost model | 3.7 | -1.0 | 0.0 | 3.0 | 0.0 | 2.7 | 1.0 | 4.0 | 10 |
| gradual | CostAmortized(b=1.0) | 3.8 | 1.3 | 2.3 | 3.0 | 0.0 | 3.6 | 1.0 | 6.0 | 10 |
| gradual | CostAmortized(b=8.0) | 4.3 | 12.5 | 13.6 | 3.0 | 0.0 | 9.0 | 7.0 | 11.0 | 10 |
| gradual | Immediate | 3.8 | 0.0 | 1.0 | 4.2 | 0.4 | 1.5 | 0.0 | 3.0 | 10 |
| gradual | Oracle | 3.8 | -0.0 | 1.0 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| gradual | Sustained(k=3,d=0.2) | 4.0 | 6.0 | 7.0 | 3.0 | 0.0 | 5.7 | 2.0 | 8.0 | 10 |
| noisy | APSC | 5.5 | 10.4 | 11.4 | 5.6 | 1.2 |  |  |  | 10 |
| noisy | APSC: no cost model | 5.4 | 8.2 | 9.2 | 5.0 | 1.0 |  |  |  | 10 |
| noisy | CostAmortized(b=1.0) | 6.3 | 26.2 | 27.3 | 29.2 | 7.2 |  |  |  | 10 |
| noisy | CostAmortized(b=8.0) | 5.0 | -0.1 | 0.8 | 1.0 | 0.0 |  |  |  | 10 |
| noisy | Immediate | 6.1 | 23.7 | 24.8 | 29.2 | 7.2 |  |  |  | 10 |
| noisy | Oracle | 5.0 | -0.0 | 0.9 | 1.0 | 0.0 |  |  |  | 10 |
| noisy | Sustained(k=3,d=0.2) | 4.9 | -0.8 | 0.0 | 1.0 | 0.0 |  |  |  | 10 |
| noisy_drift | APSC | 5.4 | 16.7 | 5.8 | 5.8 | 1.0 | 4.5 | 0.0 | 10.0 | 10 |
| noisy_drift | APSC: no cost model | 5.4 | 17.8 | 6.8 | 5.8 | 1.0 | 4.5 | 0.0 | 10.0 | 10 |
| noisy_drift | CostAmortized(b=1.0) | 6.6 | 44.6 | 31.0 | 33.2 | 7.9 | 1.4 | 0.0 | 3.0 | 10 |
| noisy_drift | CostAmortized(b=8.0) | 5.2 | 13.1 | 2.5 | 3.0 | 0.0 | 7.2 | 4.0 | 13.0 | 10 |
| noisy_drift | Immediate | 6.4 | 39.0 | 25.9 | 33.2 | 7.9 | 1.4 | 0.0 | 3.0 | 10 |
| noisy_drift | Oracle | 4.6 | -0.0 | -9.4 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| noisy_drift | Sustained(k=3,d=0.2) | 5.1 | 10.4 | 0.0 | 3.0 | 0.0 | 5.6 | 2.0 | 10.0 | 10 |
| noisy_drift_L1 | APSC | 5.2 | 8.4 | 1.3 | 3.0 | 0.0 | 4.2 | 1.0 | 9.0 | 10 |
| noisy_drift_L1 | APSC: no cost model | 5.1 | 7.1 | 0.0 | 3.0 | 0.0 | 4.2 | 1.0 | 9.0 | 10 |
| noisy_drift_L1 | CostAmortized(b=1.0) | 7.6 | 59.1 | 48.5 | 45.0 | 11.1 | 1.2 | 0.0 | 2.0 | 10 |
| noisy_drift_L1 | CostAmortized(b=8.0) | 5.3 | 11.5 | 4.1 | 3.0 | 0.0 | 8.3 | 4.0 | 13.0 | 10 |
| noisy_drift_L1 | Immediate | 7.6 | 60.1 | 49.5 | 45.0 | 11.1 | 1.2 | 0.0 | 2.0 | 10 |
| noisy_drift_L1 | Oracle | 4.8 | -0.0 | -6.6 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| noisy_drift_L1 | Sustained(k=3,d=0.2) | 5.5 | 16.4 | 8.7 | 3.0 | 0.0 | 7.8 | 2.0 | 16.0 | 10 |
| noisy_drift_L2 | APSC | 5.7 | 23.9 | 13.1 | 9.4 | 1.7 | 3.9 | 1.0 | 10.0 | 10 |
| noisy_drift_L2 | APSC: no cost model | 5.5 | 19.9 | 9.4 | 7.0 | 1.0 | 4.7 | 2.0 | 10.0 | 10 |
| noisy_drift_L2 | CostAmortized(b=1.0) | 5.4 | 16.9 | 6.6 | 22.8 | 5.0 | 0.9 | 0.0 | 1.0 | 10 |
| noisy_drift_L2 | CostAmortized(b=8.0) | 5.3 | 15.7 | 5.6 | 3.0 | 0.0 | 7.8 | 4.0 | 15.0 | 10 |
| noisy_drift_L2 | Immediate | 5.3 | 16.1 | 6.0 | 22.8 | 5.0 | 0.9 | 0.0 | 1.0 | 10 |
| noisy_drift_L2 | Oracle | 4.6 | 0.0 | -8.7 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| noisy_drift_L2 | Sustained(k=3,d=0.2) | 5.0 | 9.6 | 0.0 | 3.0 | 0.0 | 4.7 | 2.0 | 10.0 | 10 |
| noisy_drift_L3 | APSC | 4.7 | 4.6 | 4.4 | 13.2 | 3.0 | 1.8 | 0.0 | 6.0 | 10 |
| noisy_drift_L3 | APSC: no cost model | 5.3 | 18.3 | 18.1 | 6.6 | 1.2 | 6.5 | 0.0 | 14.0 | 10 |
| noisy_drift_L3 | CostAmortized(b=1.0) | 4.5 | 1.9 | 1.7 | 13.8 | 3.1 | 1.3 | 1.0 | 4.0 | 10 |
| noisy_drift_L3 | CostAmortized(b=8.0) | 5.2 | 16.3 | 16.1 | 4.4 | 0.5 | 7.5 | 3.0 | 13.0 | 10 |
| noisy_drift_L3 | Immediate | 4.5 | 0.2 | 0.0 | 13.8 | 3.1 | 1.3 | 1.0 | 4.0 | 10 |
| noisy_drift_L3 | Oracle | 4.5 | 0.0 | -0.2 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| noisy_drift_L3 | Sustained(k=3,d=0.2) | 5.7 | 28.4 | 28.2 | 10.8 | 2.7 | 3.5 | 0.0 | 10.0 | 10 |
| noisy_drift_L4 | APSC | 4.4 | -7.2 | 3.6 | 11.2 | 2.5 | 2.2 | 0.0 | 7.0 | 10 |
| noisy_drift_L4 | APSC: no cost model | 5.1 | 7.7 | 20.2 | 6.0 | 1.1 | 4.7 | 0.0 | 14.0 | 10 |
| noisy_drift_L4 | CostAmortized(b=1.0) | 4.3 | -10.4 | 0.0 | 12.0 | 2.7 | 1.5 | 0.0 | 5.0 | 10 |
| noisy_drift_L4 | CostAmortized(b=8.0) | 5.8 | 22.3 | 36.5 | 8.2 | 1.7 | 6.0 | 1.0 | 13.0 | 10 |
| noisy_drift_L4 | Immediate | 4.3 | -9.2 | 1.3 | 12.0 | 2.7 | 1.5 | 0.0 | 5.0 | 10 |
| noisy_drift_L4 | Oracle | 4.8 | 0.0 | 11.6 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| noisy_drift_L4 | Sustained(k=3,d=0.2) | 5.5 | 16.3 | 29.8 | 10.2 | 2.3 | 4.2 | 0.0 | 12.0 | 10 |
| noisy_drift_L5 | APSC | 4.0 | -5.6 | 6.8 | 8.0 | 1.8 | 0.9 | 0.0 | 2.0 | 10 |
| noisy_drift_L5 | APSC: no cost model | 4.8 | 12.7 | 27.5 | 6.2 | 1.3 | 3.8 | 0.0 | 16.0 | 10 |
| noisy_drift_L5 | CostAmortized(b=1.0) | 3.8 | -11.5 | 0.1 | 8.0 | 1.8 | 0.6 | 0.0 | 1.0 | 10 |
| noisy_drift_L5 | CostAmortized(b=8.0) | 5.3 | 25.5 | 42.0 | 6.4 | 1.2 | 3.9 | 0.0 | 14.0 | 10 |
| noisy_drift_L5 | Immediate | 3.8 | -11.6 | 0.0 | 8.0 | 1.8 | 0.6 | 0.0 | 1.0 | 10 |
| noisy_drift_L5 | Oracle | 4.3 | -0.0 | 13.1 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| noisy_drift_L5 | Sustained(k=3,d=0.2) | 4.8 | 12.8 | 27.5 | 7.6 | 1.6 | 1.9 | 0.0 | 3.0 | 10 |
| noisy_drift_chained | APSC | 5.7 | 12.4 | 3.5 | 6.8 | 1.9 | 2.3 | 0.0 | 10.0 | 10 |
| noisy_drift_chained | APSC: no cost model | 5.6 | 10.8 | 2.0 | 6.0 | 1.5 | 2.6 | 0.0 | 13.0 | 10 |
| noisy_drift_chained | CostAmortized(b=1.0) | 6.5 | 28.2 | 18.0 | 34.0 | 9.3 | 1.2 | 0.0 | 3.0 | 10 |
| noisy_drift_chained | CostAmortized(b=8.0) | 5.5 | 8.6 | 0.0 | 3.4 | 0.2 | 7.8 | 2.0 | 19.0 | 10 |
| noisy_drift_chained | Immediate | 6.5 | 28.3 | 18.1 | 34.0 | 9.3 | 1.2 | 0.0 | 3.0 | 10 |
| noisy_drift_chained | Oracle | 5.1 | -0.0 | -7.9 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| noisy_drift_chained | Sustained(k=3,d=0.2) | 5.6 | 10.5 | 1.7 | 4.4 | 0.6 | 3.7 | 0.0 | 11.0 | 10 |
| stable | APSC | 3.5 | 3.3 | 5.4 | 1.0 | 0.0 |  |  |  | 10 |
| stable | APSC: no cost model | 3.4 | 0.1 | 2.2 | 1.0 | 0.0 |  |  |  | 10 |
| stable | CostAmortized(b=1.0) | 3.4 | 2.2 | 4.3 | 1.0 | 0.0 |  |  |  | 10 |
| stable | CostAmortized(b=8.0) | 3.3 | -1.7 | 0.3 | 1.0 | 0.0 |  |  |  | 10 |
| stable | Immediate | 3.3 | -2.0 | 0.0 | 1.0 | 0.0 |  |  |  | 10 |
| stable | Oracle | 3.4 | 0.0 | 2.1 | 1.0 | 0.0 |  |  |  | 10 |
| stable | Sustained(k=3,d=0.2) | 3.4 | -0.3 | 1.8 | 1.0 | 0.0 |  |  |  | 10 |

## APSC phase: paired differences (APSC minus reference, % of reference)

| workload | reference | mean_pct_diff | ci_lo | ci_hi | wins | wilcoxon_p | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| stable | Immediate | 5.491 | 1.559 | 10.288 | 3 | 0.064 | 0.322 |
| abrupt | Immediate | 1.770 | -2.278 | 5.567 | 3 | 0.375 | 0.750 |
| gradual | Immediate | 2.432 | -1.531 | 7.004 | 4 | 0.557 | 0.750 |
| noisy | Immediate | -9.971 | -15.024 | -3.461 | 9 | 0.020 | 0.137 |
| noisy_drift | Immediate | -15.299 | -22.056 | -9.033 | 10 | 0.002 | 0.021 |
| noisy_drift_chained | Immediate | -11.654 | -18.030 | -5.359 | 9 | 0.010 | 0.088 |
| noisy_drift_L1 | Immediate | -31.652 | -35.359 | -27.786 | 10 | 0.002 | 0.021 |
| noisy_drift_L2 | Immediate | 7.189 | 1.762 | 12.521 | 2 | 0.064 | 0.322 |
| noisy_drift_L3 | Immediate | 4.186 | 1.182 | 7.171 | 3 | 0.049 | 0.293 |
| noisy_drift_L4 | Immediate | 2.188 | 0.207 | 4.263 | 2 | 0.084 | 0.322 |
| noisy_drift_L5 | Immediate | 6.737 | 2.497 | 11.664 | 1 | 0.014 | 0.109 |
| stable | Sustained(k=3,d=0.2) | 3.585 | 0.682 | 6.344 | 3 | 0.064 | 0.258 |
| abrupt | Sustained(k=3,d=0.2) | -5.891 | -8.420 | -3.369 | 9 | 0.006 | 0.035 |
| gradual | Sustained(k=3,d=0.2) | -3.491 | -6.652 | 0.725 | 9 | 0.084 | 0.258 |
| noisy | Sustained(k=3,d=0.2) | 12.165 | 6.330 | 18.843 | 1 | 0.004 | 0.027 |
| noisy_drift | Sustained(k=3,d=0.2) | 5.616 | 0.769 | 9.990 | 3 | 0.064 | 0.258 |
| noisy_drift_chained | Sustained(k=3,d=0.2) | 2.639 | -3.761 | 8.939 | 4 | 0.695 | 0.695 |
| noisy_drift_L1 | Sustained(k=3,d=0.2) | -6.309 | -10.183 | -1.916 | 8 | 0.020 | 0.098 |
| noisy_drift_L2 | Sustained(k=3,d=0.2) | 13.255 | 8.591 | 19.391 | 0 | 0.002 | 0.021 |
| noisy_drift_L3 | Sustained(k=3,d=0.2) | -18.002 | -21.049 | -14.826 | 10 | 0.002 | 0.021 |
| noisy_drift_L4 | Sustained(k=3,d=0.2) | -18.567 | -24.732 | -12.081 | 10 | 0.002 | 0.021 |
| noisy_drift_L5 | Sustained(k=3,d=0.2) | -16.027 | -19.684 | -12.198 | 10 | 0.002 | 0.021 |
| stable | CostAmortized(b=1.0) | 1.014 | -1.681 | 4.277 | 5 | 1.000 | 1.000 |
| abrupt | CostAmortized(b=1.0) | 0.906 | -2.729 | 4.178 | 4 | 0.625 | 1.000 |
| gradual | CostAmortized(b=1.0) | 1.097 | -3.503 | 6.390 | 6 | 0.922 | 1.000 |
| noisy | CostAmortized(b=1.0) | -11.516 | -16.363 | -6.360 | 9 | 0.006 | 0.047 |
| noisy_drift | CostAmortized(b=1.0) | -18.828 | -24.687 | -13.333 | 10 | 0.002 | 0.021 |
| noisy_drift_chained | CostAmortized(b=1.0) | -11.785 | -17.253 | -6.527 | 9 | 0.004 | 0.035 |
| noisy_drift_L1 | CostAmortized(b=1.0) | -31.449 | -34.078 | -28.557 | 10 | 0.002 | 0.021 |
| noisy_drift_L2 | CostAmortized(b=1.0) | 6.379 | 1.583 | 11.605 | 2 | 0.084 | 0.420 |
| noisy_drift_L3 | CostAmortized(b=1.0) | 2.440 | -0.465 | 5.474 | 3 | 0.275 | 1.000 |
| noisy_drift_L4 | CostAmortized(b=1.0) | 3.624 | 1.109 | 6.273 | 1 | 0.020 | 0.137 |
| noisy_drift_L5 | CostAmortized(b=1.0) | 6.806 | 2.102 | 11.349 | 2 | 0.037 | 0.223 |
| stable | CostAmortized(b=8.0) | 5.585 | -0.571 | 11.051 | 2 | 0.193 | 0.641 |
| abrupt | CostAmortized(b=8.0) | -12.023 | -14.417 | -9.453 | 10 | 0.002 | 0.021 |
| gradual | CostAmortized(b=8.0) | -8.957 | -12.798 | -3.919 | 9 | 0.020 | 0.098 |
| noisy | CostAmortized(b=8.0) | 10.785 | 8.894 | 12.832 | 0 | 0.002 | 0.021 |
| noisy_drift | CostAmortized(b=8.0) | 3.468 | -2.955 | 9.301 | 4 | 0.432 | 0.641 |
| noisy_drift_chained | CostAmortized(b=8.0) | 4.165 | -1.782 | 10.184 | 4 | 0.232 | 0.641 |
| noisy_drift_L1 | CostAmortized(b=8.0) | -2.488 | -6.072 | 1.078 | 7 | 0.160 | 0.641 |
| noisy_drift_L2 | CostAmortized(b=8.0) | 7.202 | 2.823 | 12.916 | 1 | 0.006 | 0.041 |
| noisy_drift_L3 | CostAmortized(b=8.0) | -9.804 | -14.177 | -5.308 | 8 | 0.010 | 0.059 |
| noisy_drift_L4 | CostAmortized(b=8.0) | -22.770 | -29.219 | -16.620 | 10 | 0.002 | 0.021 |
| noisy_drift_L5 | CostAmortized(b=8.0) | -23.893 | -29.612 | -17.934 | 10 | 0.002 | 0.021 |
| stable | APSC: no cost model | 3.512 | -1.619 | 8.044 | 3 | 0.232 | 1.000 |
| abrupt | APSC: no cost model | -1.603 | -5.421 | 2.569 | 6 | 0.322 | 1.000 |
| gradual | APSC: no cost model | 3.452 | -0.847 | 8.036 | 2 | 0.131 | 0.916 |
| noisy | APSC: no cost model | 2.286 | -1.084 | 6.685 | 4 | 0.492 | 1.000 |
| noisy_drift | APSC: no cost model | -0.965 | -4.603 | 2.488 | 6 | 0.625 | 1.000 |
| noisy_drift_chained | APSC: no cost model | 1.576 | -1.699 | 5.099 | 4 | 0.375 | 1.000 |
| noisy_drift_L1 | APSC: no cost model | 1.376 | -2.134 | 4.864 | 3 | 0.625 | 1.000 |
| noisy_drift_L2 | APSC: no cost model | 3.229 | 0.189 | 6.927 | 2 | 0.084 | 0.672 |
| noisy_drift_L3 | APSC: no cost model | -10.835 | -15.497 | -5.380 | 8 | 0.010 | 0.098 |
| noisy_drift_L4 | APSC: no cost model | -13.084 | -18.214 | -7.904 | 9 | 0.004 | 0.043 |
| noisy_drift_L5 | APSC: no cost model | -13.911 | -23.427 | -4.748 | 8 | 0.027 | 0.246 |

## APSC phase: calibrated replay cost above the Regime Oracle (%)

| workload | APSC | APSC: no cost model | CostAmortized(b=1.0) | CostAmortized(b=8.0) | Immediate | Sustained(k=3,d=0.2) |
| --- | --- | --- | --- | --- | --- | --- |
| abrupt | 8.9 | 8.9 | 4.4 | 20.1 | 4.4 | 13.5 |
| gradual | 1.4 | 1.4 | 2.4 | 17.3 | 1.5 | 7.0 |
| noisy | 13.5 | 12.4 | 29.1 | 0.0 | 29.1 | 0.0 |
| noisy_drift | 17.3 | 17.3 | 40.4 | 12.0 | 40.4 | 9.9 |
| noisy_drift_L1 | 6.0 | 6.0 | 61.1 | 12.3 | 61.1 | 12.8 |
| noisy_drift_L2 | 24.0 | 20.9 | 15.7 | 12.9 | 15.7 | 8.8 |
| noisy_drift_L3 | 4.6 | 19.5 | 0.2 | 17.4 | 0.2 | 31.2 |
| noisy_drift_L4 | -5.6 | 10.9 | -9.7 | 23.1 | -9.7 | 16.7 |
| noisy_drift_L5 | -5.2 | 12.4 | -11.9 | 21.4 | -11.9 | 11.4 |
| noisy_drift_chained | 14.3 | 13.5 | 30.4 | 11.5 | 30.4 | 10.3 |
| stable | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
