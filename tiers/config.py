"""Tier proposals and scenario grid. All values are ILLUSTRATIVE PLACEHOLDERS, not any company's actual thresholds."""
from __future__ import annotations

TIERS = ("Tier 1", "Tier 2", "Tier 3", "Tier 4")

# Annual net revenue thresholds (T1, T2, T3): Tier 1 < T1 <= Tier 2 < T2 <= Tier 3 < T3 <= Tier 4
PROPOSALS = {
    "P0": (90, 280, 480),
    "P1": (140, 450, 900),
    "P2": (180, 550, 950),
    "P3": (230, 620, 1100),
}

# A box counts as "zero-keep" when the customer returns every item, after her first K boxes
ZERO_KEEP_AFTER_BOX = 2   # K

# Tiers that receive the perks (and so the x / y effects). Lower tiers stay at base.
PERK_TIERS = ("Tier 3", "Tier 4")

# Scenario grid: y = uplift in boxes / revenue from tier perks, x = relative increase in zero-keep boxes
# Cost of the perks per box shipped to a perk-tier customer (free shipping, gifts...), hits margin only
PERK_COST_PER_BOX = 2.5   # c

SCENARIOS = [
    {"name": "Base (no program)", "x": 0.00, "y": 0.00, "program": False},
    {"name": "Perks, no behaviour change", "x": 0.00, "y": 0.00},
    {"name": "More zero-keep only", "x": 0.05, "y": 0.00},
    {"name": "Uplift only", "x": 0.00, "y": 0.05},
    {"name": "x = y", "x": 0.05, "y": 0.05},
    {"name": "x > y", "x": 0.10, "y": 0.05},
    {"name": "x < y", "x": 0.05, "y": 0.10},
]

# Differentiated uplift by tier (a, b, c, d)
TIER_UPLIFT = {"Tier 1": 0.02, "Tier 2": 0.03, "Tier 3": 0.025, "Tier 4": 0.01}
