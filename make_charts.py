"""Usage: python make_charts.py  -> PNG charts in docs/ (synthetic data)."""
from pathlib import Path

import matplotlib.colors as mcolors
import numpy as np

from tiers.config import PROPOSALS
from tiers.data import generate
from tiers.model import break_even_y, perk_effects, scenario_table, scenario_value, tier_profile
from tiers.viz import AQUA, BLUE, GRAY, RED, SERIES, TEXT, TEXT2, save, setup

orders = generate()
out = Path("docs"); out.mkdir(exist_ok=True)
NOTE = "Synthetic data – thresholds and rates are illustrative placeholders"
sc = scenario_table(orders)
profiles = {k: tier_profile(orders, th) for k, th in PROPOSALS.items()}

# 1. Margin vs base: proposal x scenario
piv = sc.pivot(index="scenario", columns="proposal", values="margin_vs_base").reindex(sc.scenario.unique())
fig, ax = setup((8, 3.8)); ax.grid(False)
lim = np.abs(piv.values).max()
cmap = mcolors.LinearSegmentedColormap.from_list("div", [RED, "#f2f2f2", BLUE])
ax.imshow(piv.values, cmap=cmap, vmin=-lim, vmax=lim, aspect="auto")
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        ax.text(j, i, f"{piv.values[i, j]:+.1%}", ha="center", va="center", fontsize=9, color=TEXT)
ax.set_xticks(range(piv.shape[1]), [f"{c}\nT = {PROPOSALS[c]}" for c in piv.columns], fontsize=8)
ax.set_yticks(range(piv.shape[0]), piv.index)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("Margin vs base by threshold proposal and scenario")
save(fig, out / "scenario_heatmap.png", NOTE)

# 2. Break-even: how much uplift do the perks need to pay for themselves?
X = 0.10
ys = np.linspace(0, 0.12, 61)
fig, ax = setup((8, 4.2))
ends = []
for (k, p), c in zip(profiles.items(), SERIES):
    base = scenario_value(p, 0, 0, "AOM", program=False)
    vals = [scenario_value(p, X, y, "AOM") / base - 1 for y in ys]
    ax.plot(ys, vals, color=c, lw=2)
    be = break_even_y(p, X)
    ax.plot(be, 0, "o", color=c, ms=6)
    ends.append([vals[-1], f"{k}  needs y ≥ {be:.1%}", c])
ends.sort(key=lambda e: -e[0])                     # spread end labels so they don't overlap
for i in range(1, len(ends)):
    ends[i][0] = min(ends[i][0], ends[i - 1][0] - 0.0045)
for yv, lab, c in ends:
    ax.text(ys[-1] + 0.002, yv, lab, color=c, va="center", fontsize=9)
ax.axhline(0, color=GRAY, lw=1)
ax.set_xlim(0, ys[-1])
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}"); ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0%}")
ax.set_xlabel("y = uplift in boxes from perks (perk tiers)"); ax.set_ylabel("Margin vs no program")
ax.set_title(f"Break-even uplift by proposal (zero-keep boxes +{X:.0%})")
fig.subplots_adjust(right=0.75)
save(fig, out / "break_even.png", NOTE)

# 3. Waterfall for one proposal and scenario
K, X, Yw = "P1", 0.10, 0.08
e = perk_effects(profiles[K], X, Yw)
steps = [(f"Uplift\n(y = {Yw:.0%})", e["uplift"], AQUA), (f"Zero-keep\nleakage (x = {X:.0%})", e["leakage"], RED),
         ("Perk cost", e["perk_cost"], RED)]
fig, ax = setup((8, 4))
ax.bar(0, e["base"], color=BLUE, width=0.55); ax.text(0, e["base"], f"${e['base']/1e6:,.2f}M", ha="center", va="bottom", fontsize=9)
run = e["base"]
for i, (lab, v, c) in enumerate(steps, start=1):
    bottom = run if v >= 0 else run + v
    ax.bar(i, abs(v), bottom=bottom, color=c, width=0.55)
    ax.text(i, bottom + abs(v), f"{v/1e3:+,.0f}k", ha="center", va="bottom", fontsize=9, color=TEXT)
    run += v
ax.bar(4, e["net"], color=GRAY, width=0.55)
ax.text(4, e["net"], f"${e['net']/1e6:,.2f}M ({e['net']/e['base']-1:+.1%})", ha="center", va="bottom", fontsize=9, color=TEXT)
ax.set_xticks(range(5), ["Margin\nwithout program"] + [s[0] for s in steps] + ["Margin\nwith program"], fontsize=9)
lo = min(e["base"], e["net"]) * 0.97
ax.set_ylim(lo, (e["base"] + e["uplift"]) * 1.01)
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1e6:,.2f}M")
ax.set_title(f"{K}: what drives the margin impact of the program (axis starts at ${lo/1e6:,.1f}M)")
save(fig, out / "waterfall.png", NOTE)
print("Charts written to docs/")
