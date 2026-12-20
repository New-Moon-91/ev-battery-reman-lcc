# -*- coding: utf-8 -*-
"""Module repair against a remanufactured pack: sensitivity of the ranking to the fade rate and the end-of-life threshold
(Supplementary Table S6). Run: python3 -B rev1/rev1_repair_sens.py -> rev1_repair_sens.json (unit: KRW 10,000)"""
import importlib.util, json, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lcc", os.path.join(HERE, "..", "lcc.py"))
lcc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lcc)
out = {}
for t, d in lcc.TYPES.items():
    mod = d["P_mod"]; P = lcc.floor_price(t)
    for tag, ov in (("base", {}), ("delta1.5", dict(delta=0.015)), ("delta2.0", dict(delta=0.020)), ("delta3.0", dict(delta=0.030)), ("eol0.65", dict(s_eol=0.65)), ("eol0.75", dict(s_eol=0.75)), ("eol0.80", dict(s_eol=0.80))):
        p = lcc.params(t, P_reman=P, P_rep=P, **ov)
        rep = lcc.C_rep(p, base=True); reman = lcc.costs(p)["REMAN"]
        s_own = max(p["s_eol"] + 0.05, 1.0 - p["delta"] * p["age"])
        r = [lcc.route(p, m + p["L"], s_own, p["h_used"], rep)[0] for m in mod]
        out[f"{lcc.SHORT[t]}|{tag}"] = dict(repair=r, reman=reman, s_own=s_own, T_own=lcc.T_b(p, s_own), T_v=p["T_v"], T_reman=lcc.T_b(p, p["s0"]))
json.dump(out, open(os.path.join(HERE, "rev1_repair_sens.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(f"{k:22s} REPAIR {v['repair'][0]/100:5.2f}–{v['repair'][1]/100:5.2f}  REMAN {v['reman']/100:5.2f}  own pack {v['s_own']:.2f}, lasts {v['T_own']:.1f} y of {v['T_v']:.0f}; reman lasts {v['T_reman']:.1f}")
