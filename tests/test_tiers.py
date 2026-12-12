import pandas as pd
import pytest

from tiers.config import PROPOSALS
from tiers.data import generate
from tiers.model import assign_tier, break_even_y, perk_effects, scenario_table, scenario_value, tier_profile


@pytest.fixture(scope="module")
def orders():
    return generate(n_customers=5000)


def test_tier_boundaries():
    t = assign_tier(pd.Series([0, 99.99, 100, 300, 500, 2000]), (100, 300, 500))
    assert t.tolist() == ["Tier 1", "Tier 1", "Tier 2", "Tier 3", "Tier 4", "Tier 4"]


def test_scenario_formula_by_hand():
    p = pd.DataFrame({"boxes": [100], "zero_keep_boxes": [10], "AOV": [50.0], "AOV_zero_keep": [20.0]})
    # 50*100*1.05 - (50-20)*10*0.1 = 5250 - 30
    assert scenario_value(p, x=0.1, y=0.05, perk_tiers=None) == pytest.approx(5220)
    p.index = ["Tier 1"]
    assert scenario_value(p, x=0.1, y=0.05, perk_tiers=("Tier 4",)) == pytest.approx(5000)   # no perks -> base


def test_profile_reconciles_to_orders(orders):
    for th in PROPOSALS.values():
        p = tier_profile(orders, th)
        assert p.boxes.sum() == len(orders)
        assert (p.AOV * p.boxes).sum() == pytest.approx(orders.revenue.sum())


def test_base_scenario_is_zero_and_direction(orders):
    sc = scenario_table(orders)
    assert sc[sc.scenario == "Base (no program)"].revenue_vs_base.abs().max() < 1e-12
    assert (sc[sc.scenario == "Perks, no behaviour change"].margin_vs_base < 0).all()      # perks cost money
    assert (sc[sc.scenario == "More zero-keep only"].margin_vs_base < sc[sc.scenario == "Perks, no behaviour change"].margin_vs_base.values).all()
    assert (sc[sc.scenario == "Uplift only"].revenue_vs_base > 0).all()
    # thresholds change who gets perks, so proposals give different results
    assert sc[sc.scenario == "x < y"].revenue_vs_base.nunique() == len(PROPOSALS)


def test_break_even_uplift_gives_zero_margin_impact(orders):
    p = tier_profile(orders, PROPOSALS["P1"])
    y = break_even_y(p, x=0.1)
    e = perk_effects(p, 0.1, y)
    assert e["net"] == pytest.approx(e["base"])
    assert scenario_value(p, 0.1, y, "AOM") == pytest.approx(e["net"])
