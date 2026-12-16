"""Deterministic synthetic superstore transaction generator.

The original project analyzed a real superstore dataset in Power BI. This
rebuild uses fully synthetic transactions generated below. No real customer,
order, or company data is included.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

CATALOG = {
    "Furniture": [
        ("Office Chair", 180.0, 0.18), ("Desk", 320.0, 0.22),
        ("Bookshelf", 240.0, 0.20), ("Conference Table", 650.0, 0.25),
    ],
    "Office Supplies": [
        ("Paper Pack", 18.0, 0.35), ("Binder", 12.0, 0.32),
        ("Pen Set", 9.0, 0.40), ("Storage Box", 24.0, 0.30),
        ("Label Printer", 95.0, 0.28),
    ],
    "Technology": [
        ("Laptop Stand", 55.0, 0.30), ("Wireless Mouse", 35.0, 0.38),
        ("Monitor", 260.0, 0.24), ("Keyboard", 75.0, 0.33),
        ("Headset", 120.0, 0.29),
    ],
}
REGIONS = {
    "West": [("California", "Los Angeles"), ("Washington", "Seattle"), ("Arizona", "Phoenix")],
    "East": [("New York", "New York City"), ("Pennsylvania", "Philadelphia"), ("Ohio", "Columbus")],
    "Central": [("Illinois", "Chicago"), ("Texas", "Houston"), ("Minnesota", "Minneapolis")],
    "South": [("Florida", "Miami"), ("Georgia", "Atlanta"), ("North Carolina", "Charlotte")],
}
SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]


def generate_transactions(n_records: int = 9900, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    categories = list(CATALOG)
    start = pd.Timestamp("2023-01-01")
    # Seasonal order dates across three years, with a fourth-quarter lift.
    day_offsets = rng.integers(0, 365 * 3, size=n_records)
    order_dates = start + pd.to_timedelta(day_offsets, unit="D")
    rows = []
    for i in range(n_records):
        category = categories[rng.choice(len(categories), p=[0.15, 0.55, 0.30])]
        product, base_price, margin = CATALOG[category][rng.integers(len(CATALOG[category]))]
        region = list(REGIONS)[rng.integers(len(REGIONS))]
        state, city = REGIONS[region][rng.integers(len(REGIONS[region]))]
        order_date = order_dates[i]
        seasonal = 1.25 if order_date.month in (11, 12) else 1.0
        quantity = int(np.clip(rng.poisson(1.9 * seasonal) + 1, 1, 10))
        unit_price = float(base_price * rng.normal(1.0, 0.08))
        discount = float(rng.choice([0.0, 0.05, 0.10, 0.15, 0.20, 0.30],
                                     p=[0.42, 0.18, 0.17, 0.11, 0.08, 0.04]))
        sales = quantity * unit_price * (1 - discount)
        # Heavy discounts can push a line into negative profit, as in retail data.
        profit = sales * (margin - discount * 0.85) + rng.normal(0, sales * 0.015)
        ship_days = int(rng.choice([0, 1, 2, 3, 4, 5], p=[0.08, 0.22, 0.30, 0.22, 0.12, 0.06]))
        rows.append(
            {
                "order_id": f"SYN-{i + 1:06d}",
                "order_date": order_date.date().isoformat(),
                "ship_date": (order_date + pd.Timedelta(days=ship_days)).date().isoformat(),
                "ship_mode": SHIP_MODES[min(ship_days, 3)] if ship_days else "Same Day",
                "segment": SEGMENTS[rng.integers(len(SEGMENTS))],
                "region": region,
                "state": state,
                "city": city,
                "category": category,
                "sub_category": product,
                "product_name": product,
                "quantity": quantity,
                "unit_price": round(unit_price, 2),
                "discount": discount,
                "sales": round(float(sales), 2),
                "profit": round(float(profit), 2),
            }
        )
    return pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=int, default=9900)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="data/superstore_transactions.csv")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame = generate_transactions(args.records, args.seed)
    frame.to_csv(output, index=False)
    print(f"Wrote {len(frame)} synthetic transactions to {output}")


if __name__ == "__main__":
    main()
