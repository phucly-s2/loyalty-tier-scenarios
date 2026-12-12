# Loyalty tier scenarios

Sizes the revenue and margin impact of a **customer loyalty tier program** for a subscription-box business: customers are tiered on annual spend, top tiers get perks, and the model tests how the result moves under different **threshold proposals** and **behavioural scenarios**.

> All data is **synthetic** (`tiers/data.py`). Thresholds, rates and the resulting figures are **illustrative placeholders**, not any company's actual program. The SQL uses placeholder project/dataset names.

## Question

Where should the tier thresholds be set, and what happens to revenue and margin if perks bring more boxes (good) but also more "zero-keep" boxes, where the customer returns everything (bad)?

## Method

1. **Tiering:** customers ranked on annual net revenue into Tier 1–4 with thresholds T1 < T2 < T3. Four proposals (P0–P3) are compared (`tiers/config.py`).
2. **Tier profile** per proposal: customers, boxes, % zero-keep boxes (after the first K boxes), AOV / AOM overall and for zero-keep boxes.
3. **Scenarios** on the perk tiers:

   `value = AOV · N · (1 + y) − (AOV − AOV_zero_keep) · N_zero_keep · x`

   | Symbol | Meaning |
   |---|---|
   | y | uplift in boxes from perks |
   | x | relative increase in zero-keep boxes |

   The grid covers base, x only, y only, x = y, x > y and x < y. The same formula runs on margin (AOM).
4. **Differentiated uplift:** a separate test gives each tier its own uplift (a, b, c, d).

## Output

`python run_scenarios.py` → `output/tier_scenarios.xlsx` (profile per proposal, scenario grid, uplift by tier, margin vs base pivot) and `output/summary.md`.

The summary shows the trade-off: lower thresholds put more customers in the perk tiers, which magnifies both the upside (y) and the leakage (x).

## Improvements over the original notebooks

- One parameterised model instead of four copied notebooks (one per proposal).
- One formula instead of four if/else branches.
- x and y apply only to the tiers that get perks. In the notebooks they applied to every tier, so all proposals returned the same total.
- Results shown as % vs base, plus checks that the tier profile reconciles to the order data.

## Limitations

The cost of the perks themselves (discounts, free shipping) is not modelled yet. Adding a per-box perk cost to the margin scenario is the natural next step.

## Run

```bash
pip install -r requirements.txt
python run_scenarios.py
pytest -q
```

## Structure

```
tiers/
  config.py   # proposals (T1–T3), K, scenario grid, perk tiers
  data.py     # synthetic box orders
  model.py    # tiering, profile, scenarios
sql/          # tier profile query (placeholders)
tests/
run_scenarios.py
```

## Tech

Python · pandas · NumPy · SQL (BigQuery) · XlsxWriter · pytest · GitHub Actions
