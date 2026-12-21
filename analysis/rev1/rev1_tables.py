# -*- coding: utf-8 -*-
"""
Tables 2-5 and the numbers quoted in the text of the revised manuscript. The model functions are imported from ../lcc.py.
Structure: the cost-floor price is P_used + k * kWh (k = USD 25 per kWh at 2014 prices); a future replacement is priced at the same floor;
failure probabilities are annualised (h_new 0.15%, h_used 0.3%); module repair (REPAIR, Equation 10) and sale of the failed vehicle
(SELL, Equation 11) are computed here; the Monte Carlo analysis moves both prices through a common lithium factor.
Run: python3 -B rev1/rev1_tables.py  -> rev1/rev1_tables.json, rev1/rev1_tables.md
Amounts are in units of KRW 10,000 inside the code and in the JSON; the .md file is in KRW million.
"""
import csv, importlib.util, json, math, os, sys
from decimal import Decimal, ROUND_HALF_EVEN
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lcc", os.path.join(HERE, "..", "lcc.py"))
lcc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lcc)
C, T, S = lcc.COMMON, lcc.TYPES, lcc.SHORT
EN = {"아이오닉 EV (28 kWh)": "Ioniq Electric 28", "코나 EV (64 kWh)": "Kona Electric 64", "니로 EV (64 kWh)": "Niro EV 64"}

K_FLOOR, H_NEW, H_USED = C["k_floor"], C["h_new"], C["h_used"]   # set in lcc.py (Table 1)
H_HIGH = 0.02
FEES = (4.6, 26.0, 100.0, 400.0)
AUC23 = {"코나 EV (64 kWh)": 696.6, "니로 EV (64 kWh)": 821.88}   # medians of the 2023 reuse-channel awards (19 Kona, 8 Niro); the maxima are 1,640.0 and 941.5

def floor(t, P_used=None):
    return lcc.floor_price(t, P_used)

def base(t, **ov):
    P = ov.pop("P_reman", floor(t, ov.get("P_used")))
    d = dict(P_reman=P, P_rep=floor(t), h_new=H_NEW, h_used=H_USED); d.update(ov); return d

R = {"conv": dict(k_floor=K_FLOOR, h_new=H_NEW, h_used=H_USED), "models": {}}
for t, d in T.items():
    P = floor(t); b = base(t); p = lcc.params(t, **b); c = lcc.costs(p)
    H = lcc.headroom(t, P_rep=P, h_new=H_NEW, h_used=H_USED)[0]
    caps = {f: lcc.price_cap(t, F=f, P_rep=P, h_new=H_NEW, h_used=H_USED) for f in FEES}
    fcap0 = lcc.fee_cap(t, dh=0.0, **b); fcap5 = lcc.fee_cap(t, dh=0.05, **b); fcap1 = lcc.fee_cap(t, dh=0.01, **b)
    rep = lcc.C_rep(p, base=True); up = lcc.C_rep(p)
    s_own = max(p["s_eol"] + 0.05, 1.0 - p["delta"] * p["age"])
    rp = [lcc.route(p, m + p["L"], s_own, p["h_used"], rep)[0] for m in d["P_mod"]]
    # remanufactured-pack price at which module repair costs the same
    eq = [P + (x - c["REMAN"]) for x in rp]
    m = dict(kWh=d["kappa"], T_v=p["T_v"], P_car=d["P_car"], P_used=d["P_used"], k=K_FLOOR * d["kappa"], P_floor=P,
             NEW=c["NEW"], REMAN=c["REMAN"], SCRAP=c["SCRAP"], H=H, caps={str(f): v for f, v in caps.items()},
             window={str(f): caps[f] - P for f in FEES}, P_used_max=caps[26.0] - K_FLOOR * d["kappa"],
             fee_cap=dict(dh0=fcap0, dh1=fcap1, dh5=fcap5),
             be={str(f): lcc.car_breakeven(t, P_reman=P, F=f, P_rep=P, h_new=H_NEW, h_used=H_USED) for f in (26.0, 400.0)},
             be_at_cap=lcc.car_breakeven(t, P_reman=caps[26.0], F=26.0, P_rep=P, h_new=H_NEW, h_used=H_USED),
             repair=dict(module=d["P_mod"], upfront=[x + p["L"] for x in d["P_mod"]], lcc=rp, equal_price=eq, s_own=s_own,
                         t_own=lcc.T_b(p, s_own), t_reman=lcc.T_b(p, p["s0"])),
             reman_upfront=up, sell=dict(dealer_bid=d["P_car"] - up, owner_indiff=(1 + p["theta"]) * d["P_car"] + p["c_tr"] - up,
                                         diff=p["theta"] * d["P_car"] + p["c_tr"],
                                         cost=c["REMAN"] + p["theta"] * d["P_car"] + p["c_tr"]),   # SELL at the dealer's maximum bid, m = 0
             body800=dict(cap=lcc.price_cap(t, F=26.0, V_body=800.0, P_rep=P, h_new=H_NEW, h_used=H_USED)),
             cost_new_ratio=c["NEW"] / d["P_car"], reman_ratio=c["REMAN"] / d["P_car"], scrap_ratio=c["SCRAP"] / d["P_car"])
    m["body800"]["window"] = m["body800"]["cap"] - P
    # vehicle registered from 2021 (rho = 1): no return obligation, so the pack is sold at scrappage and its residual value counts
    nr = lcc.costs(lcc.params(t, **base(t, surrender=False)))
    m["no_return"] = dict(NEW=nr["NEW"], REMAN=nr["REMAN"], SCRAP=nr["SCRAP"], H=lcc.headroom(t, P_rep=P, h_new=H_NEW, h_used=H_USED, surrender=False)[0],
                          cap=lcc.price_cap(t, F=26.0, P_rep=P, h_new=H_NEW, h_used=H_USED, surrender=False))
    # SOH elasticity at the lower end of the fixed-effects estimates (Supplementary S1); it enters only the residual value, hence only rho = 1
    e15 = lcc.costs(lcc.params(t, **base(t, eta_s=1.5, surrender=False)))
    m["eta15"] = dict(NEW=e15["NEW"], REMAN=e15["REMAN"], SCRAP=e15["SCRAP"], H=lcc.headroom(t, P_rep=P, h_new=H_NEW, h_used=H_USED, eta_s=1.5, surrender=False)[0],
                      d_REMAN=e15["REMAN"] - nr["REMAN"], d_SCRAP=e15["SCRAP"] - nr["SCRAP"], d_NEW=e15["NEW"] - nr["NEW"])
    m["h_high"] = {k: lcc.costs(lcc.params(t, **base(t, h_used=H_HIGH)))[k] for k in ("NEW", "REMAN", "SCRAP")}
    if t in AUC23:
        a = AUC23[t]; m["auction2023"] = dict(P_used=a, P_floor=a + K_FLOOR * d["kappa"], window=caps[26.0] - a - K_FLOOR * d["kappa"])
    # Table 4: one-way sensitivity of H
    hr = lambda **ov: lcc.headroom(t, P_rep=P, h_new=H_NEW, h_used=H_USED, **ov)[0]
    m["sens"] = dict(pu05=hr(P_used=0.5 * d["P_used"]), pu13=hr(P_used=1.3 * d["P_used"]), pu35=hr(P_used=3.5 * d["P_used"]),
                     car_m=hr(P_car=0.85 * d["P_car"]), car_p=hr(P_car=1.15 * d["P_car"]),
                     body50=hr(V_body=50.0), body300=hr(V_body=300.0), body800=hr(V_body=800.0),
                     lt_m=hr(labour_h=4 * 0.7, transport=30 * 0.7), lt_p=hr(labour_h=4 * 1.3, transport=30 * 1.3),
                     s_typ=hr(s_car="typical"), Lv12=hr(L_v=12.0), Lv18=hr(L_v=18.0), d15=hr(delta=0.015), d30=hr(delta=0.030),
                     eol80=hr(s_eol=0.80), r0=hr(r=0.0), r7=hr(r=0.07))
    m["li"] = {str(li): hr(P_used=d["P_used"] * (li / C["Li_ref"]) ** C["eta_li_used"], V_S=d["V_S"] * (li / C["Li_ref"]) ** C["eta_li_rec"])
               for li in (8, 14, 25, 40, 60, 80)}
    R["models"][t] = m

# Equation (9): P*_car = (P_reman + L + tau + F + V_body - c_tr - (1 - rho) V_S) / (1 + theta); the intercept differs between models only through V_S
inter0 = (C["labour_h"] * C["wage"] + C["transport"] + 26.0 + C["V_body"] - C["c_tr"]) / (1 + C["theta"])
by_model = {S[t]: inter0 - (T[t]["V_S"] if C["surrender"] else 0.0) / (1 + C["theta"]) for t in T}
inter = by_model[S["코나 EV (64 kWh)"]]          # the 64 kWh models; the Ioniq differs by the KRW 0.01 million difference in V_S
R["be_line"] = dict(intercept=inter, slope=1 / (1 + C["theta"]), intercept_by_model=by_model, intercept_no_return=inter0)

# ---- Monte Carlo analysis (common lithium factor) ------------------------------------------------
def lithium():
    """Lithium carbonate price (USD/kg) of the month of each of the 445 awards, reuse channel first.
    Needs data/lithium_komis_monthly.csv (KOMIS monthly averages) and the two auction files; neither is redistributed."""
    D = os.path.join(HERE, "..", "..", "data")
    if not os.path.isfile(os.path.join(D, "lithium_komis_monthly.csv")):   # the author's working copy keeps the files under another folder name
        D = os.path.join(HERE, "..", "..", "\ub370\uc774\ud130")
    K = {r["month"]: float(r["lithium_carbonate_usd_per_kg"]) for r in csv.DictReader(open(os.path.join(D, "lithium_komis_monthly.csv"), encoding="utf-8"))}
    v = []
    for fn in ("auction_reuse_0819.csv", "auction_recycle_0819.csv"):
        v += [K[r["공고시작일시"][:7]] for r in csv.DictReader(open(os.path.join(D, fn), encoding="utf-8-sig"))]
    return np.array(v)
N = 10000
try:
    LI = lithium()
except FileNotFoundError:
    # without the auction and lithium files (not redistributed) the stored Monte Carlo results are carried over
    LI = None; R["mc"] = json.load(open(os.path.join(HERE, "rev1_tables.json"), encoding="utf-8"))["mc"]
    print("data files not found: Tables 2-4 recomputed, Monte Carlo block (Table 5) kept from the stored rev1_tables.json")
if LI is not None: R["mc"] = {"N": N, "li_n": int(len(LI)), "li_median": float(np.median(LI)), "li_range": [float(LI.min()), float(LI.max())], "models": {}}
rng = np.random.default_rng(20261217)
for t in (T if LI is not None else ()):
    out = {}
    for tag, vb_hi in (("base", 300.0), ("wide", 800.0)):
        Hs = np.empty(N); W26 = np.empty(N); W100 = np.empty(N)
        for i in range(N):
            li = rng.choice(LI); f_u = (li / C["Li_ref"]) ** C["eta_li_used"]; f_r = (li / C["Li_ref"]) ** C["eta_li_rec"]
            s_eol = rng.choice([0.70, 0.75, 0.80], p=[0.5, 0.3, 0.2])
            ov = dict(P_used=T[t]["P_used"] * f_u * math.exp(rng.normal(0, C["sig_used"])),
                      V_S=T[t]["V_S"] * f_r * math.exp(rng.normal(0, C["sig_rec"])),
                      P_car=T[t]["P_car"] * rng.uniform(0.85, 1.15), V_body=rng.uniform(50, vb_hi),
                      delta=rng.triangular(0.015, 0.023, 0.030), s_eol=s_eol, L_v=rng.triangular(12, 15, 18),
                      labour_h=4 * rng.uniform(0.7, 1.3), transport=30 * rng.uniform(0.7, 1.3),
                      s0=max(s_eol + 0.05, min(0.99, T[t]["s0"] + rng.normal(0, 0.03))),
                      s_car=max(s_eol + 0.05, min(0.99, T[t]["s0"] + rng.normal(0, 0.03))),
                      h_new=H_NEW, h_used=H_USED)
            P = ov["P_used"] + K_FLOOR * T[t]["kappa"]; ov["P_rep"] = P
            Hs[i], _ = lcc.headroom(t, **ov)
            c = lcc.costs(lcc.params(t, P_reman=P, f_pe=13.0, f_si=13.0, **ov)); W26[i] = c["SCRAP"] - c["REMAN"]
            c = lcc.costs(lcc.params(t, P_reman=P, f_pe=50.0, f_si=50.0, **ov)); W100[i] = c["SCRAP"] - c["REMAN"]
        out[tag] = dict(H=[float(x) for x in np.percentile(Hs, [5, 50, 95])], pH400=float((Hs > 400).mean()),
                        p26=float((W26 > 0).mean()), p100=float((W100 > 0).mean()), W26=[float(x) for x in np.percentile(W26, [5, 50, 95])])
    R["mc"]["models"][t] = out

json.dump(R, open(os.path.join(HERE, "rev1_tables.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- output (KRW million) --------------------------------------------------------
def m2(x):
    """KRW million to two decimals. Numerical noise of the root finding is removed first; exact halves are rounded to the even digit."""
    return f"{Decimal(repr(round(x, 3))).scaleb(-2).quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN):,}"
rt = lambda x: f"{x:.2f}"
L = ["# Revised tables (rev1_tables.py; KRW million)", "",
     f"k_floor = {K_FLOOR / 100:.4f} million/kWh; h_new = {H_NEW}, h_used = {H_USED}", "",
     "## Table 2", "", "| Model | T_v | NEW | REMAN (cost floor) | REPAIR (one new module) | SELL (maximum bid) | SCRAP | Headroom H |", "|---|---|---|---|---|---|---|---|"]
for t, m in R["models"].items():
    L.append(f"| {EN[t]} | {m['T_v']:.0f} | {m2(m['NEW'])} ({rt(m['cost_new_ratio'])}) | {m2(m['REMAN'])} ({rt(m['reman_ratio'])}) | "
             f"{m2(m['repair']['lcc'][0])}–{m2(m['repair']['lcc'][1])} | {m2(m['sell']['cost'])} ({rt(m['sell']['cost'] / m['P_car'])}) | {m2(m['SCRAP'])} ({rt(m['scrap_ratio'])}) | {m2(m['H'])} |")
L += ["", "REPAIR detail: " + "; ".join(f"{EN[t]} module {m2(m['repair']['module'][0])}–{m2(m['repair']['module'][1])}, outlay {m2(m['repair']['upfront'][0])}–{m2(m['repair']['upfront'][1])}, "
      f"own SOH {m['repair']['s_own']:.2f} reaches EoL in {m['repair']['t_own']:.1f} y, reman SOH lasts {m['repair']['t_reman']:.1f} y, equal-cost reman price {m2(m['repair']['equal_price'][0])}–{m2(m['repair']['equal_price'][1])}; reman outlay {m2(m['reman_upfront'])}" for t, m in R["models"].items()),
      "", "## Table 3a: floor, ceiling, window", "",
      "| Model | P_used | processing floor | cost-floor price | ceiling F=0.046 | F=0.26 | F=1 | F=4 | window (F=0.26) | window (F=4) | max auction price | fee ceiling at floor (dh=0 / 1pt / 5pt) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for t, m in R["models"].items():
    P_new = T[t]["P_new"]
    L.append(f"| {EN[t]} | {m2(m['P_used'])} | {m2(m['k'])} | {m2(m['P_floor'])} ({m['P_floor'] / P_new:.0%}) | " + " | ".join(f"{m2(m['caps'][str(f)])} ({m['caps'][str(f)] / P_new:.0%})" for f in FEES)
             + f" | {m2(m['window']['26.0'])} | {m2(m['window']['400.0'])} | {m2(m['P_used_max'])} | {m2(m['fee_cap']['dh0'])} / {m2(m['fee_cap']['dh1'])} / {m2(m['fee_cap']['dh5'])} |")
L += ["", "2023 auction: " + "; ".join(f"{EN[t]} auction {m2(m['auction2023']['P_used'])} → floor price {m2(m['auction2023']['P_floor'])}, window {m2(m['auction2023']['window'])}" for t, m in R["models"].items() if "auction2023" in m),
      "", f"## Table 3b: break-even line P* = {inter / 100:.3f} + {1 / (1 + C['theta']):.4f} P_reman", "",
      "| Model | cost-floor price | P* (F=0.26) | P* (F=4) | P* at ceiling | current value | P*/value |", "|---|---|---|---|---|---|---|"]
for t, m in R["models"].items():
    L.append(f"| {EN[t]} | {m2(m['P_floor'])} | {m2(m['be']['26.0'])} | {m2(m['be']['400.0'])} | {m2(m['be_at_cap'])} | {m2(m['P_car'])} | {m['be']['26.0'] / m['P_car']:.0%} |")
L += ["", "## Table 3c: SELL and body value 8", "", "| Model | REMAN outlay | dealer max bid | owner indifference price | difference | ceiling at body 8 | window at body 8 |", "|---|---|---|---|---|---|---|"]
for t, m in R["models"].items():
    L.append(f"| {EN[t]} | {m2(m['reman_upfront'])} | {m2(m['sell']['dealer_bid'])} | {m2(m['sell']['owner_indiff'])} | {float(m2(m['sell']['owner_indiff'])) - float(m2(m['sell']['dealer_bid'])):.2f} | {m2(m['body800']['cap'])} | {m2(m['body800']['window'])} |")
L += ["", "## Table 4: sensitivity of H", "", "| Scenario | " + " | ".join(EN[t] for t in T) + " |", "|---|---|---|---|"]
rows = [("base", "H"), ("P_used x0.5", "pu05"), ("x1.3", "pu13"), ("x3.5", "pu35"), ("car -15%", "car_m"), ("car +15%", "car_p"), ("body 0.5", "body50"), ("body 3", "body300"), ("body 8", "body800"),
        ("L,tau -30%", "lt_m"), ("+30%", "lt_p"), ("s_car typical", "s_typ"), ("L_v 12", "Lv12"), ("L_v 18", "Lv18"), ("delta 1.5", "d15"), ("delta 3.0", "d30"), ("EoL 0.80", "eol80"), ("r 0", "r0"), ("r 7", "r7")]
for lab, k in rows:
    L.append(f"| {lab} | " + " | ".join(m2(R['models'][t]['H'] if k == 'H' else R['models'][t]['sens'][k]) for t in T) + " |")
L += ["", "Lithium sweep (USD/kg → H): " + "; ".join(f"{EN[t]} " + ", ".join(f"{li}:{m2(v)}" for li, v in R['models'][t]['li'].items()) for t in T),
      "", "Hazard 2% instead of 0.3% (NEW / REMAN / SCRAP): " + "; ".join(f"{EN[t]} {m2(m['h_high']['NEW'])} / {m2(m['h_high']['REMAN'])} / {m2(m['h_high']['SCRAP'])}" for t, m in R["models"].items()),
      "", f"## Table 5: Monte Carlo (N={N}, lithium resampled from {R['mc']['li_n']} auction-date prices, median {R['mc']['li_median']:.1f}, range {R['mc']['li_range'][0]:.1f}–{R['mc']['li_range'][1]:.1f} USD/kg)", "",
      "| Model | median H (5–95) | P(H>4) | P(REMAN<SCRAP; floor, F 0.26) | P(floor, F 1) | body 0.5–8: median H | P(floor, F 0.26) |", "|---|---|---|---|---|---|---|"]
for t, o in R["mc"]["models"].items():
    b, w = o["base"], o["wide"]
    L.append(f"| {EN[t]} | {m2(b['H'][1])} ({m2(b['H'][0])}–{m2(b['H'][2])}) | {b['pH400']:.3f} | {b['p26']:.3f} | {b['p100']:.3f} | {m2(w['H'][1])} | {w['p26']:.3f} |")
open(os.path.join(HERE, "rev1_tables.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
