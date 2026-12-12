"""Tier profiles and revenue / margin scenarios.

Scenario formula, per tier:
    value = AOV * N * (1 + y)  -  (AOV - AOV_zero_keep) * N_zero_keep * x
  N            boxes in the year            AOV            average value per box (revenue or margin)
  N_zero_keep  zero-keep boxes              AOV_zero_keep  average value of a zero-keep box
  y            uplift in boxes from perks   x              relative increase in zero-keep boxes
x and y apply to the perk tiers only (config.PERK_TIERS); other tiers stay at base, so the thresholds matter.
On margin, the program also costs c per box shipped to a perk-tier customer:  - c * N * (1 + y).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import PERK_COST_PER_BOX, PERK_TIERS, PROPOSALS, SCENARIOS, TIER_UPLIFT, TIERS, ZERO_KEEP_AFTER_BOX


def assign_tier(annual_revenue: pd.Series, thresholds: tuple) -> pd.Series:
    t1, t2, t3 = thresholds
    return pd.Series(np.select([annual_revenue >= t3, annual_revenue >= t2, annual_revenue >= t1], TIERS[:0:-1], TIERS[0]),
                     index=annual_revenue.index)


def tier_profile(orders: pd.DataFrame, thresholds: tuple, k: int = ZERO_KEEP_AFTER_BOX) -> pd.DataFrame:
    o = orders.assign(zero_keep=(orders.items_kept == 0) & (orders.box_number > k))
    cust = o.groupby("customer_id").agg(revenue=("revenue", "sum"))
    o = o.merge(assign_tier(cust.revenue, thresholds).rename("tier"), left_on="customer_id", right_index=True)
    g = o.groupby("tier")
    zk = o[o.zero_keep].groupby("tier")
    p = pd.DataFrame({
        "customers": g.customer_id.nunique(), "boxes": g.size(), "zero_keep_boxes": zk.size(),
        "AOV": g.revenue.mean(), "AOM": g.margin.mean(), "AOV_zero_keep": zk.revenue.mean(), "AOM_zero_keep": zk.margin.mean(),
    }).reindex(list(TIERS)).fillna(0)
    p["pct_zero_keep"] = p.zero_keep_boxes / p.boxes
    return p


def scenario_value(p: pd.DataFrame, x: float, y: float, metric: str = "AOV", perk_tiers=PERK_TIERS,
                   program: bool = True, perk_cost: float = PERK_COST_PER_BOX) -> float:
    if not program:
        return float((p[metric] * p.boxes).sum())
    on = p.index.isin(perk_tiers) if perk_tiers is not None else np.ones(len(p), bool)
    base = p[metric] * p.boxes * (1 + y * on)
    leak = (p[metric] - p[f"{metric}_zero_keep"]) * p.zero_keep_boxes * x * on
    cost = perk_cost * p.boxes * (1 + y) * on if metric == "AOM" else 0
    return float((base - leak - cost).sum())


def scenario_table(orders: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for prop, th in PROPOSALS.items():
        p = tier_profile(orders, th)
        base_rev, base_mar = scenario_value(p, 0, 0, "AOV", program=False), scenario_value(p, 0, 0, "AOM", program=False)
        for s in SCENARIOS:
            on = s.get("program", True)
            rev, mar = scenario_value(p, s["x"], s["y"], "AOV", program=on), scenario_value(p, s["x"], s["y"], "AOM", program=on)
            rows.append({"proposal": prop, "scenario": s["name"], "x": s["x"], "y": s["y"], "revenue": rev, "margin": mar,
                         "revenue_vs_base": rev / base_rev - 1, "margin_vs_base": mar / base_mar - 1})
    return pd.DataFrame(rows)


def tier_uplift_table(orders: pd.DataFrame, uplift: dict = TIER_UPLIFT) -> pd.DataFrame:
    rows = []
    for prop, th in PROPOSALS.items():
        p = tier_profile(orders, th)
        u = p.index.map(uplift).to_numpy()
        for metric in ("AOV", "AOM"):
            base = float((p[metric] * p.boxes).sum())
            new = float((p[metric] * p.boxes * (1 + u)).sum())
            rows.append({"proposal": prop, "metric": "revenue" if metric == "AOV" else "margin", "base": base, "with_uplift": new, "vs_base": new / base - 1})
    return pd.DataFrame(rows)


def perk_effects(p: pd.DataFrame, x: float, y: float, perk_tiers=PERK_TIERS, perk_cost: float = PERK_COST_PER_BOX) -> dict:
    """Split the margin of a scenario into base, uplift, zero-keep leakage and perk cost (for a waterfall)."""
    on = p.index.isin(perk_tiers)
    base = float((p.AOM * p.boxes).sum())
    uplift = float((p.AOM * p.boxes * y * on).sum())
    leak = float(((p.AOM - p.AOM_zero_keep) * p.zero_keep_boxes * x * on).sum())
    cost = float((perk_cost * p.boxes * (1 + y) * on).sum())
    return {"base": base, "uplift": uplift, "leakage": -leak, "perk_cost": -cost, "net": base + uplift - leak - cost}


def break_even_y(p: pd.DataFrame, x: float, perk_tiers=PERK_TIERS, perk_cost: float = PERK_COST_PER_BOX) -> float:
    """Uplift in boxes the perks must generate so that margin is no worse than without the program."""
    on = p.index.isin(perk_tiers)
    n, aom = (p.boxes * on).sum(), (p.AOM * p.boxes * on).sum()
    leak = ((p.AOM - p.AOM_zero_keep) * p.zero_keep_boxes * x * on).sum()
    # aom*y - c*n*(1+y) - leak = 0
    return float((perk_cost * n + leak) / (aom - perk_cost * n))
