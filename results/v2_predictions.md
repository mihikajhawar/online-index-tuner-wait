# Upgrade phase: outcome of the predictions in v2_preregistration.md

## Q1 (SQLite): APSC-v2 within 5% of Sustained on short transients; cheaper than APSC on noisy and L2
- noisy: v2 vs Sustained +6.0% [-0.0, 13.5], 4/10; v2 vs APSC -5.7% [-10.6, -0.1], 8/10
- noisy_drift: v2 vs Sustained +2.1% [-1.1, 5.0], 3/10; v2 vs APSC -6.5% [-10.0, -2.7], 8/10
- noisy_drift_L1: v2 vs Sustained -8.2% [-12.5, -3.9], 8/10; v2 vs APSC -0.9% [-4.1, 2.4], 6/10
- noisy_drift_L2: v2 vs Sustained +1.3% [-2.7, 5.9], 4/10; v2 vs APSC -9.1% [-14.2, -4.0], 8/10
  within 5% of Sustained on 2/4; cheaper than APSC on noisy and L2: [np.True_, np.True_]

## Q2 (SQLite): price of caution
- abrupt: delay v2 3.0, APSC 2.0, Sustained 3.0; v2 vs APSC +1.4% [-0.6, 3.2], 3/10
- gradual: delay v2 3.9, APSC 3.4, Sustained 6.0; v2 vs APSC -0.3% [-3.1, 2.7], 7/10
- noisy_drift_L3: delay v2 1.7, APSC 1.4, Sustained 3.4; v2 vs APSC +6.0% [3.3, 9.1], 0/10

## Q3/Q5 worst case above the cheapest method, SQLite
- APSC: 15.1%
- APSC-v2 (k0=3): 22.2%
- Sustained(k=3,d=0.2): 39.7%
- CostAmortized(b=8.0): 41.0%
- WFA (WFIT core): 46.9%
- Immediate: 55.2%
- CostAmortized(b=1.0): 55.4%

## Q3/Q5 worst case above the cheapest method, PostgreSQL
- APSC-v2 (k0=3): 11.4%
- APSC: 12.1%
- CostAmortized(b=8.0): 28.7%
- Sustained(k=3,d=0.2): 35.2%
- Immediate: 46.1%
- CostAmortized(b=1.0): 47.7%
- WFA (WFIT core): 48.0%

## Q4: WFA churn relative to Immediate, and WFA vs Sustained
- SQLite noisy: churn WFA 27.8 vs Immediate 31.4; WFA vs Sustained +29.4% [25.5, 33.6], 0/10
- SQLite noisy_drift: churn WFA 27.6 vs Immediate 32.0; WFA vs Sustained +20.6% [15.1, 25.7], 0/10
- PostgreSQL noisy: churn WFA 29.4 vs Immediate 32.8; WFA vs Sustained +30.9% [27.8, 34.3], 0/10
- PostgreSQL noisy_drift: churn WFA 28.2 vs Immediate 30.6; WFA vs Sustained +21.9% [14.9, 29.0], 0/10

## Q5 (PostgreSQL): Sustained vs Immediate
- noisy: -23.7% [-26.2, -21.6], 10/10
- noisy_drift: -15.4% [-18.8, -12.1], 10/10
- noisy_drift_L1: -25.7% [-28.7, -22.8], 10/10
- noisy_drift_L3: +35.4% [27.9, 42.5], 0/10
- noisy_drift_L5: +23.3% [17.0, 28.7], 0/10
- abrupt: +10.7% [7.6, 14.2], 0/10