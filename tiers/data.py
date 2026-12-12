"""Synthetic box-level orders for one year of a subscription-box business. No real data."""
from __future__ import annotations

import numpy as np
import pandas as pd


def generate(n_customers: int = 40_000, year: int = 2025, seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    engagement = rng.gamma(1.2, 1.0, n_customers)                      # latent engagement drives frequency and keep rate
    n_boxes = np.clip(rng.poisson(1 + 2.5 * engagement), 1, 12)
    tenure_start = rng.integers(1, 15, n_customers)                    # box number of the customer's first box this year
    cust = np.repeat(np.arange(n_customers), n_boxes)
    box_seq = np.concatenate([np.arange(k) for k in n_boxes])
    box_number = np.repeat(tenure_start, n_boxes) + box_seq
    keep_p = np.clip(0.18 + 0.1 * np.repeat(engagement, n_boxes), 0.05, 0.8)
    items = rng.choice([5, 6, 7], len(cust))
    kept = rng.binomial(items, keep_p)
    price = rng.uniform(32, 48, len(cust))
    fee = 15.0
    revenue = np.where(kept > 0, kept * price, fee)                    # styling fee kept when nothing is bought
    margin = np.where(kept > 0, kept * price * 0.62 - 9.0, fee - 12.0)  # shipping & handling cost on every box
    return pd.DataFrame({"customer_id": cust + 1, "order_month": pd.to_datetime({"year": year, "month": rng.integers(1, 13, len(cust)), "day": 1}),
                         "box_number": box_number, "items_sent": items, "items_kept": kept,
                         "revenue": revenue.round(2), "margin": margin.round(2)})
