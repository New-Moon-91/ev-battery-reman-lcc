# Revised tables (rev1_tables.py; KRW million)

k_floor = 0.0470 million/kWh; h_new = 0.0015, h_used = 0.003

## Table 2

| Model | T_v | NEW | REMAN (cost floor) | REPAIR (one new module) | SELL (maximum bid) | SCRAP | Headroom H |
|---|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 6 | 28.05 (2.44) | 2.44 (0.21) | 4.35–5.75 | 3.34 (0.29) | 11.44 (1.00) | 10.58 |
| Kona Electric 64 | 7 | 31.26 (1.97) | 6.52 (0.41) | 10.14–12.54 | 7.73 (0.49) | 16.23 (1.02) | 12.98 |
| Niro EV 64 | 7 | 29.26 (1.72) | 6.40 (0.38) | 10.04–10.61 | 7.69 (0.45) | 17.41 (1.02) | 14.28 |

REPAIR detail: Ioniq Electric 28 module 1.74–3.14, outlay 2.18–3.58, own SOH 0.79 reaches EoL in 4.0 y, reman SOH lasts 6.5 y, equal-cost reman price 3.83–5.23; reman outlay 2.40; Kona Electric 64 module 4.07–6.47, outlay 4.51–6.91, own SOH 0.82 reaches EoL in 5.0 y, reman SOH lasts 10.0 y, equal-cost reman price 9.53–11.93; reman outlay 6.40; Niro EV 64 module 4.07–4.64, outlay 4.51–5.08, own SOH 0.82 reaches EoL in 5.0 y, reman SOH lasts 7.8 y, equal-cost reman price 9.43–10.00; reman outlay 6.28

## Table 3a: floor, ceiling, window

| Model | P_used | processing floor | cost-floor price | ceiling F=0.046 | F=0.26 | F=1 | F=4 | window (F=0.26) | window (F=4) | max auction price | fee ceiling at floor (dh=0 / 1pt / 5pt) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 0.60 | 1.32 | 1.92 (7%) | 11.14 (40%) | 10.92 (39%) | 10.18 (36%) | 7.18 (26%) | 9.01 | 5.27 | 9.61 | 9.27 / 9.14 / 8.62 |
| Kona Electric 64 | 2.90 | 3.01 | 5.91 (19%) | 15.84 (51%) | 15.62 (50%) | 14.88 (48%) | 11.88 (38%) | 9.71 | 5.97 | 12.61 | 9.97 / 9.57 / 7.98 |
| Niro EV 64 | 2.78 | 3.01 | 5.79 (20%) | 17.01 (58%) | 16.80 (58%) | 16.06 (55%) | 13.06 (45%) | 11.01 | 7.27 | 13.79 | 11.27 / 10.88 / 9.31 |

2023 auction: Kona Electric 64 auction 6.97 → floor price 9.98, window 5.65; Niro EV 64 auction 8.22 → floor price 11.23, window 5.57

## Table 3b: break-even line P* = 1.299 + 0.9346 P_reman

| Model | cost-floor price | P* (F=0.26) | P* (F=4) | P* at ceiling | current value | P*/value |
|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 1.92 | 3.08 | 6.58 | 11.50 | 11.50 | 27% |
| Kona Electric 64 | 5.91 | 6.82 | 10.32 | 15.90 | 15.90 | 43% |
| Niro EV 64 | 5.79 | 6.71 | 10.21 | 17.00 | 17.00 | 39% |

## Table 3c: SELL and body value 8

| Model | REMAN outlay | dealer max bid | owner indifference price | difference | ceiling at body 8 | window at body 8 |
|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 2.40 | 9.10 | 10.01 | 0.91 | 3.92 | 2.01 |
| Kona Electric 64 | 6.40 | 9.50 | 10.71 | 1.21 | 8.62 | 2.71 |
| Niro EV 64 | 6.28 | 10.72 | 12.01 | 1.29 | 9.80 | 4.01 |

## Table 4: sensitivity of H

| Scenario | Ioniq Electric 28 | Kona Electric 64 | Niro EV 64 |
|---|---|---|---|
| base | 10.58 | 12.98 | 14.28 |
| P_used x0.5 | 10.88 | 14.43 | 15.67 |
| x1.3 | 10.40 | 12.11 | 13.45 |
| x3.5 | 9.08 | 5.73 | 7.33 |
| car -15% | 8.74 | 10.43 | 11.55 |
| car +15% | 12.43 | 15.53 | 17.01 |
| body 0.5 | 11.08 | 13.48 | 14.78 |
| body 3 | 8.58 | 10.98 | 12.28 |
| body 8 | 3.58 | 5.98 | 7.28 |
| L,tau -30% | 10.81 | 13.20 | 14.50 |
| +30% | 10.36 | 12.76 | 14.06 |
| s_car typical | 12.71 | 18.50 | 19.69 |
| L_v 12 | 10.58 | 12.98 | 14.28 |
| L_v 18 | 10.58 | 12.98 | 14.28 |
| delta 1.5 | 10.58 | 12.98 | 14.28 |
| delta 3.0 | 10.58 | 12.98 | 14.28 |
| EoL 0.80 | 10.58 | 12.98 | 14.28 |
| r 0 | 10.58 | 12.98 | 14.28 |
| r 7 | 10.58 | 12.98 | 14.28 |

Lithium sweep (USD/kg → H): Ioniq Electric 28 8:10.56, 14:10.62, 25:10.72, 40:10.83, 60:10.96, 80:11.07; Kona Electric 64 8:13.07, 14:12.88, 25:12.68, 40:12.52, 60:12.39, 80:12.31; Niro EV 64 8:14.36, 14:14.18, 25:14.00, 40:13.86, 60:13.74, 80:13.66

Hazard 2% instead of 0.3% (NEW / REMAN / SCRAP): Ioniq Electric 28 28.05 / 2.66 / 11.66; Kona Electric 64 31.26 / 7.20 / 16.91; Niro EV 64 29.26 / 7.06 / 18.07

## Table 5: Monte Carlo (N=10000, lithium resampled from 445 auction-date prices, median 22.9, range 8.8–81.8 USD/kg)

| Model | median H (5–95) | P(H>4) | P(REMAN<SCRAP; floor, F 0.26) | P(floor, F 1) | body 0.5–8: median H | P(floor, F 0.26) |
|---|---|---|---|---|---|---|
| Ioniq Electric 28 | 10.04 (6.71–12.99) | 0.996 | 1.000 | 0.999 | 7.49 | 0.986 |
| Kona Electric 64 | 11.87 (4.43–17.14) | 0.956 | 0.965 | 0.956 | 9.32 | 0.909 |
| Niro EV 64 | 13.06 (4.18–19.52) | 0.952 | 0.960 | 0.952 | 10.49 | 0.921 |
