# Revised tables (rev1_tables.py; KRW million)

k_floor = 0.0470 million/kWh; h_new = 0.0015, h_used = 0.003

## Table 2

| Model | T_v | NEW | REMAN (cost floor) | REPAIR (one new module) | SELL (maximum bid) | SCRAP | Headroom H |
|---|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 6 | 27.53 (2.39) | 2.00 (0.17) | 3.91–5.31 | 2.91 (0.25) | 10.49 (0.91) | 10.06 |
| Kona Electric 64 | 7 | 29.46 (1.85) | 5.08 (0.32) | 8.07–10.47 | 6.29 (0.40) | 14.28 (0.90) | 12.47 |
| Niro EV 64 | 7 | 27.26 (1.60) | 5.06 (0.30) | 8.07–8.64 | 6.35 (0.37) | 15.56 (0.92) | 13.77 |

REPAIR detail: Ioniq Electric 28 module 1.74–3.14, outlay 2.18–3.58, own SOH 0.79 reaches EoL in 4.0 y, reman SOH lasts 6.5 y, equal-cost reman price 3.83–5.23; reman outlay 2.40; Kona Electric 64 module 4.07–6.47, outlay 4.51–6.91, own SOH 0.82 reaches EoL in 5.0 y, reman SOH lasts 10.0 y, equal-cost reman price 8.90–11.30; reman outlay 6.40; Niro EV 64 module 4.07–4.64, outlay 4.51–5.08, own SOH 0.82 reaches EoL in 5.0 y, reman SOH lasts 7.8 y, equal-cost reman price 8.79–9.36; reman outlay 6.28

## Table 3a: floor, ceiling, window

| Model | P_used | processing floor | cost-floor price | ceiling F=0.046 | F=0.26 | F=1 | F=4 | window (F=0.26) | window (F=4) | max auction price | fee ceiling at floor (dh=0 / 1pt / 5pt) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 0.60 | 1.32 | 1.92 (7%) | 10.62 (38%) | 10.40 (37%) | 9.66 (35%) | 6.66 (24%) | 8.49 | 4.75 | 9.09 | 8.75 / 8.62 / 8.10 |
| Kona Electric 64 | 2.90 | 3.01 | 5.91 (19%) | 15.33 (49%) | 15.11 (49%) | 14.37 (46%) | 11.37 (37%) | 9.20 | 5.46 | 12.10 | 9.46 / 9.06 / 7.47 |
| Niro EV 64 | 2.78 | 3.01 | 5.79 (20%) | 16.50 (57%) | 16.29 (56%) | 15.55 (53%) | 12.55 (43%) | 10.50 | 6.76 | 13.28 | 10.76 / 10.37 / 8.80 |

2023 auction: Kona Electric 64 auction 6.97 → floor price 9.98, window 5.14; Niro EV 64 auction 8.22 → floor price 11.23, window 5.06

## Table 3b: break-even line P* = 1.776 + 0.9346 P_reman

| Model | cost-floor price | P* (F=0.26) | P* (F=4) | P* at ceiling | current value | P*/value |
|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 1.92 | 3.57 | 7.06 | 11.50 | 11.50 | 31% |
| Kona Electric 64 | 5.91 | 7.30 | 10.79 | 15.90 | 15.90 | 46% |
| Niro EV 64 | 5.79 | 7.19 | 10.68 | 17.00 | 17.00 | 42% |

## Table 3c: SELL and body value 8

| Model | REMAN outlay | dealer max bid | owner indifference price | difference | ceiling at body 8 | window at body 8 |
|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 2.40 | 9.10 | 10.01 | 0.91 | 3.40 | 1.49 |
| Kona Electric 64 | 6.40 | 9.50 | 10.71 | 1.21 | 8.11 | 2.20 |
| Niro EV 64 | 6.28 | 10.72 | 12.01 | 1.29 | 9.29 | 3.50 |

## Table 4: sensitivity of H

| Scenario | Ioniq Electric 28 | Kona Electric 64 | Niro EV 64 |
|---|---|---|---|
| base | 10.06 | 12.47 | 13.77 |
| P_used x0.5 | 10.37 | 13.92 | 15.16 |
| x1.3 | 9.88 | 11.60 | 12.94 |
| x3.5 | 8.56 | 5.22 | 6.82 |
| car -15% | 8.22 | 9.92 | 11.04 |
| car +15% | 11.91 | 15.02 | 16.50 |
| body 0.5 | 10.56 | 12.97 | 14.27 |
| body 3 | 8.06 | 10.47 | 11.77 |
| body 8 | 3.06 | 5.47 | 6.77 |
| L,tau -30% | 10.29 | 12.70 | 13.99 |
| +30% | 9.84 | 12.25 | 13.55 |
| s_car typical | 12.19 | 17.35 | 18.54 |
| L_v 12 | 10.06 | 12.47 | 13.77 |
| L_v 18 | 10.06 | 12.47 | 13.77 |
| delta 1.5 | 10.06 | 12.47 | 13.77 |
| delta 3.0 | 10.06 | 12.47 | 13.77 |
| EoL 0.80 | 10.07 | 12.47 | 13.77 |
| r 0 | 10.07 | 12.47 | 13.77 |
| r 7 | 10.06 | 12.47 | 13.77 |

Lithium sweep (USD/kg → H): Ioniq Electric 28 8:10.10, 14:10.03, 25:9.95, 40:9.88, 60:9.82, 80:9.77; Kona Electric 64 8:12.62, 14:12.30, 25:11.92, 40:11.59, 60:11.27, 80:11.03; Niro EV 64 8:13.91, 14:13.60, 25:13.24, 40:12.92, 60:12.62, 80:12.39

Hazard 2% instead of 0.3% (NEW / REMAN / SCRAP): Ioniq Electric 28 27.53 / 2.22 / 10.71; Kona Electric 64 29.46 / 5.76 / 14.96; Niro EV 64 27.26 / 5.73 / 16.23

## Table 5: Monte Carlo (N=10000, lithium resampled from 445 auction-date prices, median 22.9, range 8.8–81.8 USD/kg)

| Model | median H (5–95) | P(H>4) | P(REMAN<SCRAP; floor, F 0.26) | P(floor, F 1) | body 0.5–8: median H | P(floor, F 0.26) |
|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 9.05 (5.96–11.75) | 0.992 | 0.999 | 0.998 | 6.52 | 0.969 |
| Kona Electric 64 | 10.92 (3.89–15.56) | 0.949 | 0.959 | 0.948 | 8.35 | 0.880 |
| Niro EV 64 | 12.10 (3.60–17.76) | 0.944 | 0.955 | 0.944 | 9.49 | 0.902 |
