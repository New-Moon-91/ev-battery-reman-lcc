# -*- coding: utf-8 -*-
"""
Life-cycle cost of the options open to the owner of an out-of-warranty electric vehicle whose traction battery has failed:
a new pack (NEW), a remanufactured pack (REMAN), and scrapping the vehicle to buy a used one of the same model (SCRAP),
together with the remanufacturing headroom H and its limits (Equations 1-9 of the manuscript).
Module repair (Equation 10) and sale of the failed vehicle (Equation 11) are computed in rev1/rev1_tables.py and rev1/rev1_recall.py.

This file only defines the parameters of Table 1 and the model functions; the scripts in rev1/ produce every table and figure.
Amounts are in units of KRW 10,000.
"""
import math

# ----------------------------------------------------------------------------
# 1. Parameters common to the three models (Table 1(b) of the manuscript)
# ----------------------------------------------------------------------------
COMMON = dict(
    L_v=15.0,        # passenger-car scrappage age (years)
    r=0.03,          # discount rate
    delta=0.023,     # SOH fade, percentage points a year (Geotab, 2026)
    s_eol=0.70,      # end-of-life threshold
    eta_s=2.600,     # SOH elasticity of the auction price (estimate 2.62 in regress.py -> out/regression.json, used as 2.6)
    eta_li_used=0.198,    # lithium-price elasticity of the auction price (reuse channel)
    eta_li_rec=0.450,     # lithium-price elasticity of the recycling value (recycling channel)
    sig_used=0.527,  # residual standard deviation, reuse channel (log-normal draws in the Monte Carlo analysis)
    sig_rec=0.558,   # residual standard deviation, recycling channel
    Li_ref=10.4,     # lithium carbonate price of the 2025 base, USD per kg (mean over the awards of 2025; KOMIS)
    k_floor=25.0 * 1383.3 * (321.943 / 236.736) / 1e4,
                     # processing-cost floor per kWh: USD 25 per kWh at 2014 prices (Neubauer et al., 2015),
                     # US CPI 321.943 / 236.736, KRW 1,383.3 per USD (18 September 2026)
    labour_h=4.0, wage=11.0,   # removal and installation: 4 hours at KRW 110,000 an hour
    transport=30.0,  # transport of the remanufactured pack
    f_pe=13.0,       # performance-evaluation fee
    f_si=13.0,       # pre-distribution safety-inspection fee
    P_reman=None,    # remanufactured-pack price bought today (None -> the auction price, the benchmark of Equation 6)
    theta=0.07,      # acquisition-tax rate of a used passenger car
    c_tr=10.0,       # transfer registration
    V_body=100.0,    # scrap payment for the battery-less body
    h_new=0.0015,    # annual failure probability of a new pack: cumulative 0.3% at a mean age of 2 years, -ln(1-S)/t (Recurrent, 2025)
    h_used=0.003,    # end-of-life, remanufactured, and replacement-vehicle packs: cumulative 2% at 6 years
    dh=0.0,          # additional failure probability of a remanufactured pack
    s_car=None,      # SOH of the pack in the replacement vehicle (None -> that of the remanufactured pack, s0; "typical" -> 1 - delta * age)
    P_rep=None,      # pack price of a future replacement (None -> the model's cost-floor price at the base auction price)
    F_rep=26.0,      # fees of a future replacement
    surrender=True,  # rho = 0: the vehicle was registered before 2021, so its battery is surrendered when the vehicle is deregistered
                     # (no proceeds from the pack at scrappage, today or at the end of the horizon); False for vehicles registered from 2021
)

# Model-specific parameters (Table 1(a)): capacity kWh, new-pack price, 2025 median auction price and its SOH,
# recycling value, used-vehicle value and age of the base model year, and the range of module prices.
TYPES = {
    "아이오닉 EV (28 kWh)": dict(kappa=28, P_new=2798.0, P_used=60.0, s0=0.85, V_S=52.0,
                              P_car=1150.0, age=9, model_year=2017, P_mod=(174, 314)),
    "코나 EV (64 kWh)":    dict(kappa=64, P_new=3114.0, P_used=290.0, s0=0.93, V_S=51.0,
                              P_car=1590.0, age=8, model_year=2018, P_mod=(407, 647)),
    "니로 EV (64 kWh)":    dict(kappa=64, P_new=2914.0, P_used=278.0, s0=0.88, V_S=51.0,
                              P_car=1700.0, age=8, model_year=2018, P_mod=(407, 464)),
}
SHORT = {"아이오닉 EV (28 kWh)": "아이오닉 28", "코나 EV (64 kWh)": "코나 64", "니로 EV (64 kWh)": "니로 64"}   # keys of the JSON outputs
# Encar listing medians by model year (18 September 2026), used in Figure 3
ENCAR = {"아이오닉 EV (28 kWh)": {2016: 1100, 2017: 1150, 2018: 1310, 2019: 1225},
         "코나 EV (64 kWh)": {2018: 1590, 2019: 1750, 2020: 1900, 2021: 2250},
         "니로 EV (64 kWh)": {2018: 1700, 2019: 1525, 2020: 1670, 2021: 2090}}


def floor_price(tname, P_used=None):
    """Cost-floor price of a remanufactured pack, P_used + k * kWh (Section 3)."""
    d = TYPES[tname]
    return (d["P_used"] if P_used is None else P_used) + COMMON["k_floor"] * d["kappa"]


# ----------------------------------------------------------------------------
# 2. Model
# ----------------------------------------------------------------------------
def params(tname, **over):
    p = dict(COMMON); p.update(TYPES[tname]); p.update(over)
    p["T_v"] = max(1.0, p["L_v"] - p["age"])   # T_v = L_v - a for a < L_v; the max() only guards sweeps and is inactive in the base case
    p["beta"] = 1.0 / (1.0 + p["r"])
    p["L"] = p["labour_h"] * p["wage"]
    if p["P_reman"] is None:
        p["P_reman"] = p["P_used"]
    if p["P_rep"] is None:
        p["P_rep"] = floor_price(tname)
    if p["s_car"] is None:
        p["s_car"] = p["s0"]
    elif p["s_car"] == "typical":
        p["s_car"] = max(p["s_eol"] + 0.05, 1.0 - p["delta"] * p["age"])
    return p


def pack_value(p, s):
    """Market value of a pack with SOH s (Equation 1): auction price x (s/s0)^eta_s, with the recycling value as floor."""
    return max(p["V_S"], p["P_used"] * (s / p["s0"]) ** p["eta_s"])


def T_b(p, s):
    """Years until a pack with SOH s reaches the end-of-life threshold."""
    return max(0.0, (s - p["s_eol"]) / p["delta"])


def C_rep(p, base=False):
    """Outlay on a replacement with a remanufactured pack, net of the proceeds from the failed pack.
    base=True: a future replacement (P_rep, F_rep), independent of today's decision variables."""
    if base:
        return p["P_rep"] + p["L"] + p["transport"] + p["F_rep"] - p["V_S"]
    return p["P_reman"] + p["L"] + p["transport"] + p["f_pe"] + p["f_si"] - p["V_S"]


def route(p, upfront, s_start, h, rep_cost):
    """Net present cost over the remaining vehicle life T_v of an option that starts with a pack of SOH s_start
    (Equations 2-5: further replacements at the threshold, expected failure cost, and, where the pack is not
    surrendered at deregistration, its residual value at the end)."""
    T_v, beta = p["T_v"], p["beta"]
    cost = upfront
    t, s, n = 0.0, s_start, 0
    while True:
        tb = T_b(p, s)
        if t + tb >= T_v:
            s_end = s - p["delta"] * (T_v - t)
            break
        t += tb; s = p["s0"]; n += 1
        cost += beta ** t * rep_cost
        if n > 6:
            raise RuntimeError("more than six end-of-life replacements")
    for k in range(1, int(math.ceil(T_v)) + 1):
        cost += beta ** k * h * rep_cost
    if not p["surrender"]:
        cost -= beta ** T_v * pack_value(p, s_end)   # residual value only where the pack is not surrendered (rho = 1)
    return cost, n


def costs(p):
    """Net present costs of NEW, REMAN, and SCRAP (Equations 2-4)."""
    rep = C_rep(p, base=True)
    C_new, _ = route(p, p["P_new"] + p["L"] + p["f_pe"] - p["V_S"], 1.0, p["h_new"], rep)
    C_rem, n_rem = route(p, C_rep(p), p["s0"], p["h_used"] + p["dh"], rep)
    C_scr, n_scr = route(p, p["P_car"] * (1 + p["theta"]) + p["c_tr"] - p["V_body"] - (0.0 if p["surrender"] else p["V_S"]),
                         p["s_car"], p["h_used"], rep)
    return dict(NEW=C_new, REMAN=C_rem, SCRAP=C_scr, n_rem=n_rem, n_scr=n_scr)


def headroom(tname, **over):
    """H = C_SCRAP - C_REMAN with the pack bought at the auction price, no fees, and no additional risk (Equation 6)."""
    over = {k: v for k, v in over.items() if k not in ("P_reman", "f_pe", "f_si", "dh")}
    p = params(tname, P_reman=None, f_pe=0.0, f_si=0.0, dh=0.0, **over)
    c = costs(p)
    return c["SCRAP"] - c["REMAN"], c


def _bisect(gap, lo, hi, increasing, it=70):
    """Root of gap(x) = 0; increasing says whether gap rises with x."""
    for _ in range(it):
        mid = (lo + hi) / 2
        g = gap(mid)
        if (g > 0) == increasing: hi = mid
        else: lo = mid
    return (lo + hi) / 2


def fee_cap(tname, P_reman=None, dh=0.0, **over):
    """Fee ceiling F^max: total fee (f_pe = f_si = F/2) at which REMAN costs as much as SCRAP."""
    def gap(F):
        c = costs(params(tname, P_reman=P_reman, dh=dh, f_pe=F / 2, f_si=F / 2, **over)); return c["SCRAP"] - c["REMAN"]
    if gap(0.0) <= 0: return 0.0
    if gap(5000.0) > 0: return float("inf")
    return _bisect(gap, 0.0, 5000.0, increasing=False)


def price_cap(tname, F=26.0, dh=0.0, **over):
    """Price ceiling P^max_reman: pack price at which REMAN costs as much as SCRAP."""
    def gap(P):
        c = costs(params(tname, P_reman=P, dh=dh, f_pe=F / 2, f_si=F / 2, **over)); return c["SCRAP"] - c["REMAN"]
    if gap(0.0) <= 0: return 0.0
    return _bisect(gap, 0.0, 20000.0, increasing=False)


def car_breakeven(tname, P_reman, F=26.0, dh=0.0, **over):
    """Break-even used-vehicle value P*_car (Equation 9): the value of the replacement vehicle at which REMAN costs as much as SCRAP."""
    def gap(Pc):
        c = costs(params(tname, P_reman=P_reman, dh=dh, f_pe=F / 2, f_si=F / 2, P_car=Pc, **over)); return c["SCRAP"] - c["REMAN"]
    if gap(0.0) > 0: return 0.0
    return _bisect(gap, 0.0, 10000.0, increasing=True)
