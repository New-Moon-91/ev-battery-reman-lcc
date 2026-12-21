# Data

No data file is distributed in this repository. To rerun `analysis/regress.py` and the Monte Carlo part of `analysis/rev1/rev1_tables.py`,
place the following three files in this folder (see `../README.md`).

| File | Content | Source |
|---|---|---|
| `auction_reuse_0819.csv` | Reuse-channel auction awards of end-of-life packs, January 2022 – October 2025 | Korea Environment Corporation, Circular Resources Information Center, https://www.re.or.kr |
| `auction_recycle_0819.csv` | Recycling-channel awards of the same period | as above |
| `lithium_komis_monthly.csv` | Monthly average price of lithium carbonate 99.5% min, delivered China, 2022–2025; columns `month` (YYYY-MM) and `lithium_carbonate_usd_per_kg` | Korea Mine Rehabilitation and Mineral Resources Corporation, KOMIS, https://www.komis.or.kr |

Columns read from the auction files (UTF-8 with BOM): `공고시작일시` (start date of the notice), `용량` (capacity, kWh), `낙찰금액` (award price),
`잔존가치` (SOH in per cent, reuse file), `묶음개수` (packs per award, reuse file), and `수량` (number of packs, recycling file).

The author does not hold the right to redistribute either source. Without these files `rev1_tables.py` recomputes Tables 2–4 and keeps
the stored Monte Carlo results (Table 5); the other scripts in `rev1/` do not need them.
