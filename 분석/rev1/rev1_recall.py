# -*- coding: utf-8 -*-
"""The 2021 Kona recall (replacement of the battery system) and the comparison with module repair.
A Kona whose pack was replaced in the recall carries a pack younger than the vehicle (replaced in 2021, about five years old in 2026).
The two rows of panel (b) of Table 2 are pack_age_5 (vehicle scrapped at 15 years) and pack_age_5_Lv18 (kept to 18 years).
Run: python3 -B rev1/rev1_recall.py -> rev1_recall.json (units of KRW 10,000)"""
import importlib.util, json, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lcc", os.path.join(HERE, "..", "lcc.py"))
lcc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lcc)
out = {}
for t, d in lcc.TYPES.items():
    if "코나" not in t: continue
    P = lcc.floor_price(t)
    p = lcc.params(t, P_reman=P, P_rep=P)         # fees, failure probabilities: Table 1 values in lcc.COMMON
    rep = lcc.C_rep(p, base=True)
    reman = lcc.costs(p)["REMAN"]
    sell_diff = p["theta"] * p["P_car"] + p["c_tr"]          # Equation (11) with m = 0
    for age in (8.0, 5.0):
        s_own = 1.0 - p["delta"] * age
        r = [lcc.route(p, m + p["L"], s_own, p["h_used"], rep)[0] for m in d["P_mod"]]
        out[f"pack_age_{age:g}"] = dict(s_own=s_own, T_b=lcc.T_b(p, s_own), T_v=p["T_v"], repair=r, reman=reman,
                                        sell=reman + sell_diff, equal_price=[P + (x - reman) for x in r])
    # headroom when the pack of the replacement vehicle is a recall-replaced pack (Section 4.3)
    for age in (8.0, 5.0):
        H, _ = lcc.headroom(t, P_rep=P, s_car=1.0 - p["delta"] * age)
        out[f"H_scar_age_{age:g}"] = H
    # the vehicle kept three years longer because its pack is younger (scrappage age 18)
    p18 = lcc.params(t, P_reman=P, P_rep=P, L_v=18.0)
    rep18 = lcc.C_rep(p18, base=True); s5 = 1.0 - p18["delta"] * 5.0
    c18 = lcc.costs(p18)
    r18 = [lcc.route(p18, m + p18["L"], s5, p18["h_used"], rep18)[0] for m in d["P_mod"]]
    out["pack_age_5_Lv18"] = dict(s_own=s5, T_b=lcc.T_b(p18, s5), T_v=p18["T_v"], reman=c18["REMAN"], new=c18["NEW"], scrap=c18["SCRAP"], P_car=p18["P_car"],
                                  repair=r18, sell=c18["REMAN"] + sell_diff, equal_price=[P + (x - c18["REMAN"]) for x in r18])
json.dump(out, open(os.path.join(HERE, "rev1_recall.json"), "w"), indent=1)
for k, v in out.items(): print(k, v)
