# Loyalty tier scenarios

Sizes the revenue and margin impact of a **customer loyalty tier program** for a subscription-box business: customers are tiered on annual spend, top tiers get perks, and the model tests how the result moves under different **threshold proposals** and **behavioural scenarios**.

> All data is **synthetic** (`tiers/data.py`). Thresholds, rates and the resulting figures are **illustrative placeholders**, not any company's actual program. The SQL uses placeholder project/dataset names.

## Question

Where should the tier thresholds be set, and what happens to revenue and margin if perks bring more boxes (good) but also more "zero-keep" boxes, where the customer returns everything (bad)?

## Method

1. **Tiering:** customers ranked on annual net revenue into Tier 1–4 with thresholds T1 < T2 < T3. Four proposals (P0–P3) are compared (`tiers/config.py`).
2. **Tier profile** per proposal: customers, boxes, % zero-keep boxes (after the first K boxes), AOV / AOM overall and for zero-keep boxes.
3. **Scenarios** on the perk tiers:

   `value = AOV · N · (1 + y) − (AOV − AOV_zero_keep) · N_zero_keep · x  [− c · N · (1 + y) on margin]`

   | Symbol | Meaning |
   |---|---|
   | y | uplift in boxes from perks |
   | x | relative increase in zero-keep boxes |
   | c | perk cost per box shipped to a perk-tier customer |

   The grid covers no program, perks with no behaviour change, x only, y only, x = y, x > y and x < y. The same formula runs on margin (AOM).
4. **Break-even uplift:** the y each proposal needs before the program pays for itself. This is the success bar for a pilot.
5. **Differentiated uplift:** a separate test gives each tier its own uplift (a, b, c, d).

## Workflow

```mermaid
flowchart LR
    A[(Box orders<br/>one year)] -->|sql/tier_profile.sql| B[Customer annual spend]
    T[Threshold proposals<br/>P0–P3: T1, T2, T3] --> C
    B --> C[Tier assignment<br/>Tier 1–4]
    C --> D[Tier profile<br/>AOV · AOM · % zero-keep]
    S[Scenario grid<br/>x · y · c] --> E
    D --> E[Scenario engine<br/>revenue & margin vs base]
    E --> F[Break-even uplift<br/>per proposal]
    E --> G[Excel + charts]
    F --> H[Pilot design &<br/>guardrails]
```

## Results (synthetic data)

**1. Without behaviour change the program costs margin.** Lower thresholds put more customers in the perk tiers, so the cost is higher. Perks only pay off if they drive enough extra boxes:

![Scenario heatmap](docs/scenario_heatmap.png)

**2. Lower thresholds need a bigger uplift to break even, but win more above it.** P0 needs the most extra boxes to break even and has the highest upside at high uplift. P2/P3 break even sooner and carry less risk:

![Break-even uplift](docs/break_even.png)

**3. What drives the result.** The uplift has to outrun the perk cost. Zero-keep leakage is a smaller second-order effect:

![Waterfall](docs/waterfall.png)

## Next steps

```mermaid
flowchart TD
    A[Pick a lower-risk proposal<br/>e.g. P2: lowest break-even y] --> B[A/B pilot on one cohort<br/>perks vs control, 3 months]
    B --> C{Measured uplift y<br/>≥ break-even?}
    C -->|yes| D{Zero-keep rate<br/>within guardrail x?}
    C -->|no| E[Cut perk cost c<br/>or raise thresholds]
    E --> B
    D -->|yes| F[Roll out; test lower<br/>thresholds for more upside]
    D -->|no| G[Add guardrails: cap perks<br/>after repeated zero-keep boxes]
    G --> B
```

| Decision metric | Where it comes from | Rule |
|---|---|---|
| Uplift in boxes (y) | Pilot vs control | Must exceed the proposal's break-even y |
| Zero-keep increase (x) | Pilot vs control | Monitored monthly; stop-loss if above the scenario assumption |
| Perk cost per box (c) | Finance / ops | Re-run the model whenever c changes |

## Output

`python run_scenarios.py` → `output/tier_scenarios.xlsx` (profile per proposal, scenario grid, uplift by tier, margin vs base pivot) and `output/summary.md`.

Regenerate the charts with `python make_charts.py`.

## Improvements over the original notebooks

- One parameterised model instead of four copied notebooks (one per proposal).
- One formula instead of four if/else branches.
- x and y apply only to the tiers that get perks. In the notebooks they applied to every tier, so all proposals returned the same total.
- The cost of the perks is modelled, and each proposal gets a break-even uplift.
- Results shown as % vs base, plus checks that the tier profile reconciles to the order data.

## Limitations

- y and x are assumptions until a pilot measures them. The model sizes the decision; it doesn't replace the test.
- Perk cost is a flat amount per box. Tier-specific perks would need a cost per tier.
- Customers moving between tiers during the year is not modelled.

## Run

```bash
pip install -r requirements.txt
python run_scenarios.py
pytest -q
```

## Structure

```
tiers/
  config.py   # proposals (T1–T3), K, scenario grid, perk tiers, perk cost c
  data.py     # synthetic box orders
  model.py    # tiering, profile, scenarios
sql/          # tier profile query (placeholders)
tests/
run_scenarios.py
```

## Tech

Python · pandas · NumPy · SQL (BigQuery) · XlsxWriter · Matplotlib · pytest · GitHub Actions
