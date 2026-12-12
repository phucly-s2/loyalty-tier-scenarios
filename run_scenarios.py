"""Usage: python run_scenarios.py   -> output/tier_scenarios.xlsx and a markdown summary."""
from pathlib import Path

import pandas as pd

from tiers.config import PROPOSALS
from tiers.data import generate
from tiers.model import scenario_table, tier_profile, tier_uplift_table

orders = generate()
Path("output").mkdir(exist_ok=True)
sc, up = scenario_table(orders), tier_uplift_table(orders)
with pd.ExcelWriter("output/tier_scenarios.xlsx", engine="xlsxwriter") as xw:
    for prop, th in PROPOSALS.items():
        tier_profile(orders, th).to_excel(xw, sheet_name=f"Profile {prop}")
    sc.to_excel(xw, sheet_name="Scenarios x-y", index=False)
    up.to_excel(xw, sheet_name="Uplift by tier", index=False)
    pivot = sc.pivot(index="scenario", columns="proposal", values="margin_vs_base")
    pivot.to_excel(xw, sheet_name="Margin vs base")

fmt = lambda v: f"{v:+.2%}"
md = ["# Tier scenarios – margin vs base", "", "| Scenario | " + " | ".join(PROPOSALS) + " |", "|---|" + "---|" * len(PROPOSALS)]
for name, row in pivot.reindex(sc.scenario.unique()).iterrows():
    md.append(f"| {name} | " + " | ".join(fmt(v) for v in row) + " |")
Path("output/summary.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
for prop, th in PROPOSALS.items():
    p = tier_profile(orders, th)
    print(f"\n{prop}", p[["customers", "boxes", "pct_zero_keep", "AOV", "AOM"]].round(3).to_string())
