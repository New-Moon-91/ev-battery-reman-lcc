# -*- coding: utf-8 -*-
"""
Magnitudes of risk aversion and of costs outside the model (Section 5, Supplementary Table S4b).
(1) actuarially fair value of a warranty: the fall in the fee ceiling per percentage point of annual failure probability
(2) risk premium under CRRA utility for bearing additional failure risk, beyond the expected loss
(3) substitute vehicle during the repair and dealer charges on a used-vehicle purchase, set against the window
Run: python3 -B rev1/rev1_risk.py -> rev1/rev1_risk.json, rev1/rev1_risk.md (units of KRW 10,000)
"""
import importlib.util, json, math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lcc", os.path.join(HERE, "..", "lcc.py"))
lcc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lcc)
H0 = lcc.COMMON["h_used"]
W_INCOME, W_NET = 7587.0, 49799.0        # Survey of Household Finances and Living Conditions 2026: mean household income (2025), net worth (March 2026)
GAMMAS = (1.0, 3.0, 10.0)                # relative risk aversion: usually 1-3 (Gandelman & Hernández-Murillo, 2015); 10 as an extreme
DH = (0.01, 0.05)
DAYS = (10.7, 23.4)                      # mean EV repair days (Korea Insurance Development Institute, 2023); Tesla Korea battery repairs (2025)
RENT = (7.0, 11.0)                       # daily rental (Financial Supervisory Service, 2022)
DEALER = (30.0, 114.0)                   # dealer charges on a used-vehicle purchase (about 0.3 million on average; 1.14 million in the MOLIT case of August 2026)

def u(w, g): return math.log(w) if g == 1.0 else w ** (1 - g) / (1 - g)
def uinv(v, g): return math.exp(v) if g == 1.0 else ((1 - g) * v) ** (1 / (1 - g))
def rp(p, L, W, g):
    """Annual risk premium beyond the expected loss when a loss L occurs with probability p."""
    ce = uinv(p * u(W - L, g) + (1 - p) * u(W, g), g)
    return (W - p * L) - ce

R = {"inputs": dict(W_income=W_INCOME, W_net=W_NET, gammas=GAMMAS, dh=DH, days=DAYS, rent=RENT, dealer=DEALER), "models": {}}
for t, d in lcc.TYPES.items():
    P = lcc.floor_price(t)
    base = dict(P_reman=P, P_rep=P, h_used=H0)
    p = lcc.params(t, **base); L = lcc.C_rep(p, base=True); T = int(math.ceil(p["T_v"])); beta = p["beta"]
    ann = sum(beta ** k for k in range(1, T + 1))
    f0 = lcc.fee_cap(t, dh=0.0, **base); window = f0 - 26.0
    fair = {str(x): f0 - lcc.fee_cap(t, dh=x, **base) for x in (H0, 0.01, 0.05)}
    prem = {}
    for W, wl in ((W_INCOME, "income"), (W_NET, "networth")):
        for g in GAMMAS:
            for x in DH:
                prem[f"{wl}|g{g:g}|dh{x:g}"] = ann * (rp(H0 + x, L, W, g) - rp(H0, L, W, g))
    R["models"][lcc.SHORT[t]] = dict(window=window, loss=L, T=T, fair=fair, premium=prem,
                                     downtime=[DAYS[0] * RENT[0], DAYS[1] * RENT[1]], dealer=list(DEALER))
json.dump(R, open(os.path.join(HERE, "rev1_risk.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
f = lambda x, d=0: f"{x:,.{d}f}"
L_ = ["# Risk aversion and costs outside the model (output of rev1_risk.py; units of KRW 10,000)", "",
      "## Against the window", "", "| Model | Window | Substitute vehicle during the repair | Dealer charges on a used-vehicle purchase (SCRAP) | Fair value of a warranty (1 point) | Risk premium: γ=3, +1 point, wealth = income | γ=10, +5 points, wealth = income |", "|---|---|---|---|---|---|---|"]
for n, m in R["models"].items():
    L_.append(f"| {n} | {f(m['window'])} | {f(m['downtime'][0])}–{f(m['downtime'][1])} | {f(m['dealer'][0])}–{f(m['dealer'][1])} | {f(m['fair']['0.01'])} | "
              f"{f(m['premium']['income|g3|dh0.01'], 1)} | {f(m['premium']['income|g10|dh0.05'], 1)} |")
L_ += ["", "## Risk premium (present value over the remaining life, beyond the expected loss)", "", "| Model | Wealth | γ | +1 point | +5 points |", "|---|---|---|---|---|"]
for n, m in R["models"].items():
    for wl, lab in (("income", "income 7,587"), ("networth", "net worth 49,799")):
        for g in GAMMAS:
            L_.append(f"| {n} | {lab} | {g:g} | {f(m['premium'][f'{wl}|g{g:g}|dh0.01'], 1)} | {f(m['premium'][f'{wl}|g{g:g}|dh0.05'], 1)} |")
open(os.path.join(HERE, "rev1_risk.md"), "w", encoding="utf-8").write("\n".join(L_) + "\n")
print("\n".join(L_))
