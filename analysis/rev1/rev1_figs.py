# -*- coding: utf-8 -*-
"""Figures 1–3 of the revised manuscript (greyscale-safe, vector PDF with embedded TrueType fonts).
Reads rev1_tables.json and the model functions of lcc.py. Output: rev1/figs/Figure_{1,2,3}.{pdf,png}.
Run after rev1_tables.py:  python3 -B rev1/rev1_figs.py
"""
import importlib.util, json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lcc", os.path.join(HERE, "..", "lcc.py"))
lcc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lcc)
OUT = os.path.join(HERE, "figs"); os.makedirs(OUT, exist_ok=True)
R = json.load(open(os.path.join(HERE, "rev1_tables.json"), encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "axes.unicode_minus": False,
                     "hatch.linewidth": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42})
M = 1 / 100.0
names = list(lcc.TYPES)
short = {"아이오닉 EV (28 kWh)": "Ioniq Electric 28", "코나 EV (64 kWh)": "Kona Electric 64", "니로 EV (64 kWh)": "Niro EV 64"}
hn, hu = R["conv"]["h_new"], R["conv"]["h_used"]
def check(fig, name):
    """Stops if a legend or an annotation covers a bar or a line."""
    fig.canvas.draw(); r = fig.canvas.get_renderer(); bad = []
    for ax in fig.axes:
        boxes = [("legend", ax.get_legend().get_window_extent(r))] if ax.get_legend() else []
        boxes += [("text:" + t.get_text()[:25], t.get_window_extent(r)) for t in ax.texts]
        for lab, bb in boxes:
            for pt in ax.patches:
                pb = pt.get_window_extent(r)
                if pb.width > 0 and pb.height > 0 and bb.overlaps(pb): bad.append((lab, "bar"))
            for ln in ax.lines:
                xy = ln.get_xydata()
                if len(xy) < 3 and ln.get_linestyle() in (":", "--") and len(xy) == 2 and xy[0][1] == xy[1][1] and ln.get_marker() in (None, "None", ""):
                    continue                       # horizontal reference lines are exempt
                if len(xy) == 0: continue
                d = ax.transData.transform(xy)
                if len(d) > 2:                     # curves are interpolated densely
                    import numpy as _np
                    tt = _np.linspace(0, 1, 400); idx = _np.linspace(0, 1, len(d))
                    d = _np.c_[_np.interp(tt, idx, d[:, 0]), _np.interp(tt, idx, d[:, 1])]
                if any(bb.contains(px, py) for px, py in d): bad.append((lab, "line/marker " + str(ln.get_label())[:25]))
    print(name, "overlaps:", sorted(set(bad)) if bad else "none")
def save(fig, name):
    check(fig, name)
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, name + ".png"), dpi=200, bbox_inches="tight"); plt.close(fig)

# ---- Figure 1: cost of each option / used-vehicle value
fig, ax = plt.subplots(figsize=(7.0, 4.2)); x = np.arange(len(names)); w = 0.19
def ratio(t, key): return R["models"][t][key] / R["models"][t]["P_car"]
ax.bar(x - 1.5 * w, [ratio(t, "NEW") for t in names], w, color="black", label="New pack")
ax.bar(x - 0.5 * w, [ratio(t, "REMAN") for t in names], w, color="white", edgecolor="black", hatch="////", label="Remanufactured pack at the cost-floor price")
lo = np.array([R["models"][t]["repair"]["lcc"][0] / R["models"][t]["P_car"] for t in names]); hi = np.array([R["models"][t]["repair"]["lcc"][1] / R["models"][t]["P_car"] for t in names])
ax.bar(x + 0.5 * w, (lo + hi) / 2, w, color="0.75", edgecolor="black", yerr=[(hi - lo) / 2, (hi - lo) / 2], capsize=3, error_kw=dict(lw=0.9), label="Module repair with one new module (range of module prices)")
ax.bar(x + 1.5 * w, [ratio(t, "SCRAP") for t in names], w, color="0.40", edgecolor="black", label="Scrap and buy the same model used")
ax.axhline(1.0, color="black", lw=0.9, ls="--"); ax.text(len(names) - 0.52, 1.03, "total-loss line (100%)", ha="right", va="bottom", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels([short[t] for t in names]); ax.set_ylabel("Net present cost / used-vehicle value")
ax.set_ylim(0, 2.6); ax.legend(loc="upper right", frameon=False); ax.spines[["top", "right"]].set_visible(False)
save(fig, "Figure_1")

# ---- Figure 2: admissible total fee against pack price (share of new-pack price)
fig, ax = plt.subplots(figsize=(7.0, 4.2)); styles = [("-", "o"), ("--", "s"), ("-.", "^")]
for (ls, mk), t in zip(styles, names):
    P_new = lcc.TYPES[t]["P_new"]; Pf = R["models"][t]["P_floor"]
    xs = np.linspace(0.02, 0.62, 31)
    ys = [lcc.fee_cap(t, P_reman=s * P_new, P_rep=Pf, h_new=hn, h_used=hu) * M for s in xs]
    ax.plot(xs * 100, ys, color="black", ls=ls, lw=1.2, label=short[t])
    ax.plot([Pf / P_new * 100], [R["models"][t]["fee_cap"]["dh0"] * M], marker=mk, ms=7, mfc="white", mec="black", ls="none")
for f in (0.046, 0.26, 1.0, 4.0): ax.axhline(f, color="0.45", lw=0.7, ls=":")
for f, lab in ((0.26, "2 periodic or 2 post-repair inspections (0.046, 0.26)"), (1.0, "2 automated evaluations (1)"), (4.0, "2 present-cost evaluations (4)")):
    ax.text(1.0, f + 0.12, lab, ha="left", va="bottom", fontsize=7.5, color="0.25")
ax.plot([], [], marker="o", ms=7, mfc="white", mec="black", ls="none", label="Cost-floor price of each model (open marker)")
ax.set_xlabel("Remanufactured-pack price (% of the new-pack price)"); ax.set_ylabel("Admissible total fee (KRW million)")
ax.set_xlim(0, 62); ax.set_ylim(0, 16.5); ax.legend(loc="upper right", frameon=False); ax.spines[["top", "right"]].set_visible(False)
save(fig, "Figure_2")

# ---- Figure 3: break-even used-vehicle value against pack price (KRW million)
fig, ax = plt.subplots(figsize=(7.0, 4.2)); a, b = R["be_line"]["intercept"] * M, R["be_line"]["slope"]
xs = np.linspace(0, 17, 50)
ax.plot(xs, a + b * xs, color="black", lw=1.3, label="Break-even value, fees KRW 0.26 million (Equation 9)")
ax.plot(xs, a + b * xs + (4.0 - 0.26) * b, color="black", lw=1.1, ls="--", label="Break-even value, fees KRW 4 million")
for (ls, mk), t in zip(styles, names):
    Pf = R["models"][t]["P_floor"] * M; vals = sorted(v * M for v in lcc.ENCAR[t].values())
    ax.plot([Pf] * len(vals), vals, marker=mk, ms=6.5, mfc="white" if mk != "s" else "0.6", mec="black", ls="none", label=f"{short[t]}: listing values by model year")
    ax.plot([Pf, R["models"][t]["caps"]["26.0"] * M], [lcc.TYPES[t]["P_car"] * M] * 2, color="0.5", lw=0.8, ls=":")
ax.set_xlabel("Remanufactured-pack price (KRW million)"); ax.set_ylabel("Used-vehicle value (KRW million)")
ax.set_xlim(0, 17); ax.set_ylim(0, 24); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=7.5); ax.spines[["top", "right"]].set_visible(False)
save(fig, "Figure_3")
print(sorted(os.listdir(OUT)))
