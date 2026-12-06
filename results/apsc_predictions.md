# APSC predictions: outcome (held-out seeds 200-209)

- P1 noisy: APSC vs Sustained +12.2% [6.3, 18.8]; vs Immediate -10.0% [-15.0, -3.5]
- P1 noisy_drift: APSC vs Sustained +5.6% [0.8, 10.0]; vs Immediate -15.3% [-22.1, -9.0]
- P1 noisy_drift_L1: APSC vs Sustained -6.3% [-10.2, -1.9]; vs Immediate -31.7% [-35.4, -27.8]
- P1 noisy_drift_L2: APSC vs Sustained +13.3% [8.6, 19.4]; vs Immediate +7.2% [1.8, 12.5]
  P1 holds on 0/4 short-transient workloads.

- P2 noisy_drift_L3: APSC vs Immediate +4.2% [1.2, 7.2]; vs Sustained -18.0% [-21.0, -14.8]
- P2 noisy_drift_L4: APSC vs Immediate +2.2% [0.2, 4.3]; vs Sustained -18.6% [-24.7, -12.1]
- P2 noisy_drift_L5: APSC vs Immediate +6.7% [2.5, 11.7]; vs Sustained -16.0% [-19.7, -12.2]
  P2 holds on 2/3 long-transient workloads.

- P3 worst case over 11 workloads, % above the best non-oracle method:
  - APSC: 13.1%
  - APSC: no cost model: 27.5%
  - Sustained(k=3,d=0.2): 29.8%
  - CostAmortized(b=8.0): 42.0%
  - CostAmortized(b=1.0): 48.5%
  - Immediate: 49.5%
  P3 holds.

- P4 abrupt: delay APSC 2.0, Immediate 1.0, Sustained 3.0; cost APSC 3.37 s, Immediate 3.32 s, Sustained 3.58 s
- P4 gradual: delay APSC 2.7, Immediate 1.5, Sustained 5.7; cost APSC 3.87 s, Immediate 3.78 s, Sustained 4.01 s

- P5 noisy: APSC vs APSC-no-cost +2.3% [-1.1, 6.7]
- P5 noisy_drift: APSC vs APSC-no-cost -1.0% [-4.6, 2.5]
- P5 noisy_drift_L1: APSC vs APSC-no-cost +1.4% [-2.1, 4.9]
- P5 noisy_drift_L2: APSC vs APSC-no-cost +3.2% [0.2, 6.9]
- P5 noisy_drift_L3: APSC vs APSC-no-cost -10.8% [-15.5, -5.4]
- P5 noisy_drift_L4: APSC vs APSC-no-cost -13.1% [-18.2, -7.9]
- P5 noisy_drift_L5: APSC vs APSC-no-cost -13.9% [-23.4, -4.7]