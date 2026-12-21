# Code and processed results (Revision 1)

Life-cycle cost of a new pack, a remanufactured pack, module repair, sale of the failed vehicle, and scrapping,
for an out-of-warranty electric vehicle whose traction battery has failed. Amounts inside the code are in units of KRW 10,000.

## Contents

| Path | Purpose | Reproduces |
|---|---|---|
| `analysis/lcc.py` | Parameters of Table 1 and the model functions (Equations 1–9); `surrender` is the return obligation of vehicles registered before 2021 (rho = 0 in the manuscript); imported by the scripts in `rev1/` | all tables |
| `analysis/regress.py` → `analysis/out/regression.json`, `regression.md` | Auction-price regressions | Supplementary Table S1 |
| `analysis/rev1/rev1_tables.py` → `rev1_tables.json`, `rev1_tables.md` | Module repair (Equation 10) and sale of the failed vehicle (Equation 11); Tables 2–5, lithium sweep, Monte Carlo | Tables 2–5 (panel (a) of Table 2) |
| `analysis/rev1/rev1_risk.py` → `rev1_risk.json`, `rev1_risk.md` | Warranty fair value, risk premium, downtime | Section 5, Supplementary Table S4b |
| `analysis/rev1/rev1_recall.py` → `rev1_recall.json` | Module repair, sale, and equal-cost pack price for a Kona with a recall-replaced pack, at scrappage ages of 15 and 18 years | Panel (b) of Table 2; Sections 4.1–4.3 |
| `analysis/rev1/rev1_repair_sens.py` → `rev1_repair_sens.json` | Module repair against a remanufactured pack by fade rate and end-of-life threshold | Section 4.1, Supplementary Table S6 |
| `analysis/rev1/rev1_figs.py` | Figures 1–3 | Figures 1–3 |

## Data

The auction records (January 2022 – October 2025) are published by the Korea Environment Corporation at https://www.re.or.kr
and are not redistributed here. `regress.py` reads `data/auction_reuse_0819.csv` and `data/auction_recycle_0819.csv`
(notice date, capacity, SOH, number of packs, award price); its output is in `analysis/out/`.
The lithium price is the monthly average for lithium carbonate 99.5% min, delivered China (USD per kg), published by the
Korea Mine Rehabilitation and Mineral Resources Corporation on KOMIS (https://www.komis.or.kr, mineral prices, minor metals,
lithium, monthly averages for 2022–2025). It is not redistributed here either. Save it as `data/lithium_komis_monthly.csv`
with the columns `month` (YYYY-MM) and `lithium_carbonate_usd_per_kg`. `regress.py` and the Monte Carlo part of
`rev1_tables.py` match it to the month of the notice of each award and therefore need both sources; their outputs are included.
Without the data files `rev1_tables.py` recomputes Tables 2–4 and keeps the stored Monte Carlo results, and the other scripts
run unchanged.
All other inputs are in `lcc.py` with their sources.

## Run

    python3 -B analysis/regress.py
    python3 -B analysis/rev1/rev1_tables.py
    python3 -B analysis/rev1/rev1_risk.py
    python3 -B analysis/rev1/rev1_recall.py
    python3 -B analysis/rev1/rev1_repair_sens.py
    python3 -B analysis/rev1/rev1_figs.py

Python 3.10 or later with numpy, pandas, and matplotlib. The Monte Carlo seed is fixed (20261217).
