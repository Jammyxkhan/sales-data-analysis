"""Generate a realistic synthetic sales dataset (seeded, reproducible).

The data is synthetic demo data created for this portfolio project -- it does
not come from any real company. Running this script writes
data/sales.csv with one row per order.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_ORDERS = 5000

CATEGORIES = {
    # category: (typical unit price in INR, popularity weight)
    "Electronics": (18000, 0.22),
    "Clothing": (1800, 0.28),
    "Home & Kitchen": (3200, 0.20),
    "Books": (650, 0.12),
    "Sports": (2400, 0.18),
}
REGIONS = {"North": 0.30, "South": 0.27, "West": 0.20, "East": 0.13, "Central": 0.10}
CHANNELS = {"Online": 0.68, "Retail": 0.32}


def generate(n_orders: int = N_ORDERS, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    categories = list(CATEGORIES)
    category = rng.choice(categories, size=n_orders, p=[CATEGORIES[c][1] for c in categories])
    base_price = np.array([CATEGORIES[c][0] for c in category], dtype=float)
    unit_price = np.round(base_price * rng.lognormal(mean=0.0, sigma=0.35, size=n_orders), 2)
    quantity = rng.choice([1, 2, 3, 4], size=n_orders, p=[0.62, 0.24, 0.09, 0.05])
    discount_pct = rng.choice([0, 5, 10, 15, 20], size=n_orders, p=[0.45, 0.25, 0.18, 0.08, 0.04])

    # Orders spread across 2025, with a festive-season lift in Oct-Nov.
    month_weights = np.array([0.07, 0.06, 0.08, 0.07, 0.07, 0.06, 0.07, 0.08, 0.09, 0.13, 0.12, 0.10])
    month_weights = month_weights / month_weights.sum()
    months = rng.choice(np.arange(1, 13), size=n_orders, p=month_weights)
    days = rng.integers(1, 29, size=n_orders)
    order_date = pd.to_datetime({"year": 2025, "month": months, "day": days})

    revenue = np.round(unit_price * quantity * (1 - discount_pct / 100), 2)

    df = pd.DataFrame(
        {
            "order_id": [f"ORD-{i:05d}" for i in range(1, n_orders + 1)],
            "order_date": order_date.dt.strftime("%Y-%m-%d"),
            "category": category,
            "region": rng.choice(list(REGIONS), size=n_orders, p=list(REGIONS.values())),
            "channel": rng.choice(list(CHANNELS), size=n_orders, p=list(CHANNELS.values())),
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "revenue": revenue,
        }
    )
    return df.sort_values("order_date").reset_index(drop=True)


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    data = generate()
    data.to_csv("data/sales.csv", index=False)
    print(f"Wrote data/sales.csv with {len(data)} synthetic orders")
    print(data.head())
