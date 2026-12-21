#!/usr/bin/env python3
"""Auction-price regressions for Supplementary Material S1.

Data: KECO end-of-life battery auctions, Jan 2022 – Oct 2025 (data/auction_reuse_0819.csv,
data/auction_recycle_0819.csv). Lithium price: monthly average of lithium carbonate 99.5% min delivered China
(USD/kg) published by KOMIR on KOMIS, matched to the month of the notice (data/lithium_komis_monthly.csv; obtain it
from https://www.komis.or.kr, it is not redistributed). Reuse channel: one pack per award (묶음개수 = 1). Recycling channel:
awards cover 1–N packs (수량); the per-pack price is 낙찰금액/수량.

Specification (OLS, plain numpy):
  reuse:     ln P = a + b_kWh ln kWh + b_SOH ln SOH + b_Li ln Li + e
  recycling: ln P = a + b_kWh ln kWh + b_Li ln Li + e
Outputs out/regression.json (coefficients used by lcc.py) and out/regression.md (table for S1).
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
if not os.path.isfile(os.path.join(DATA, "auction_reuse_0819.csv")):   # the author's working copy keeps the files under another folder name
    DATA = os.path.join(os.path.dirname(HERE), "\ub370\uc774\ud130")
OUT = os.path.join(HERE, "out")

def ols(y, X, names):
    X = np.column_stack([np.ones(len(y))] + X)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b; n, k = X.shape
    s2 = e @ e / (n - k); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    r2 = 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))
    return dict(n=int(n), k=int(k), R2=float(r2), sigma=float(np.sqrt(s2)),
                coef={nm: (float(bi), float(si)) for nm, bi, si in zip(["const"] + names, b, se)})

ru = pd.read_csv(os.path.join(DATA, "auction_reuse_0819.csv"), encoding="utf-8-sig")
rc = pd.read_csv(os.path.join(DATA, "auction_recycle_0819.csv"), encoding="utf-8-sig")
assert (ru["묶음개수"] == 1).all()
LI = pd.read_csv(os.path.join(DATA, "lithium_komis_monthly.csv")).set_index("month")["lithium_carbonate_usd_per_kg"]
li_u = ru["공고시작일시"].str[:7].map(LI).values; li_c = rc["공고시작일시"].str[:7].map(LI).values
assert not (np.isnan(li_u).any() or np.isnan(li_c).any())

reuse = ols(np.log(ru["낙찰금액"].values),
            [np.log(ru["용량"].values), np.log(ru["잔존가치"].values / 100), np.log(li_u)],
            ["ln kWh", "ln SOH", "ln Li"])
recyc = ols(np.log(rc["낙찰금액"].values / rc["수량"].values),
            [np.log(rc["용량"].values), np.log(li_c)], ["ln kWh", "ln Li"])

summary = {
    "reuse": reuse, "recycling": recyc,
    "period": f"{ru['공고시작일시'].min()[:7]} to {max(ru['공고시작일시'].max(), rc['공고시작일시'].max())[:7]}",
    "li_range": [float(min(li_u.min(), li_c.min())), float(max(li_u.max(), li_c.max()))],
    "li_2025": {"mean": float(np.mean(np.r_[li_u[ru["공고시작일시"].str[:4].values == "2025"], li_c[rc["공고시작일시"].str[:4].values == "2025"]])),
                "range": [float(LI[[m for m in sorted(set(ru["공고시작일시"].str[:7]) | set(rc["공고시작일시"].str[:7])) if m.startswith("2025")]].min()), float(LI[[m for m in sorted(set(ru["공고시작일시"].str[:7]) | set(rc["공고시작일시"].str[:7])) if m.startswith("2025")]].max())]},
    "soh_range": [float(ru["잔존가치"].min()), float(ru["잔존가치"].max())],
}
os.makedirs(OUT, exist_ok=True)
json.dump(summary, open(os.path.join(OUT, "regression.json"), "w"), indent=1, ensure_ascii=False)

def row(nm, r):
    if nm in r["coef"]:
        b, s = r["coef"][nm]; return f"{b:.3f} ({s:.3f})"
    return "—"
md = ["| | Reuse channel (ln award price) | Recycling channel (ln award price per pack) |", "|---|---|---|"]
for nm in ["const", "ln kWh", "ln SOH", "ln Li"]:
    md.append(f"| {nm if nm != 'const' else 'Constant'} | {row(nm, reuse)} | {row(nm, recyc)} |")
md += [f"| Observations | {reuse['n']} | {recyc['n']} |", f"| R² | {reuse['R2']:.3f} | {recyc['R2']:.3f} |",
       f"| Residual standard deviation σ | {reuse['sigma']:.3f} | {recyc['sigma']:.3f} |"]
open(os.path.join(OUT, "regression.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md)); print(summary["period"], summary["li_range"], summary["soh_range"])
