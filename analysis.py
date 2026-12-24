"""Exploratory analysis of the synthetic sales dataset.

Steps:
  1. Load data/sales.csv (run generate_data.py first).
  2. Clean/check the data and compute headline KPIs with pandas.
  3. Load the data into SQLite and run the SQL queries in queries.sql.
  4. Save charts (PNG + SVG) to charts/ and insights to insights.json.

All figures describe the synthetic demo dataset, not a real business.
"""

import json
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA_PATH = Path("data/sales.csv")
CHARTS_DIR = Path("charts")


def save_chart(fig, name: str) -> None:
    CHARTS_DIR.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / f"{name}.png", dpi=150)
    fig.savefig(CHARTS_DIR / f"{name}.svg")
    plt.close(fig)
    print(f"Saved charts/{name}.png and charts/{name}.svg")


def main() -> None:
    df = pd.read_csv(DATA_PATH, parse_dates=["order_date"])
    print(f"Rows: {len(df)} | Columns: {list(df.columns)}")
    print(f"Missing values: {int(df.isna().sum().sum())} | Duplicate order_ids: {int(df['order_id'].duplicated().sum())}")

    total_revenue = float(df["revenue"].sum())
    total_orders = int(len(df))
    avg_order_value = float(df["revenue"].mean())

    by_category = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    by_channel = df.groupby("channel")["revenue"].sum().sort_values(ascending=False)
    monthly = df.set_index("order_date").resample("ME")["revenue"].sum()
    monthly.index = monthly.index.strftime("%Y-%m")
    discount_impact = df.groupby("discount_pct").agg(orders=("order_id", "count"), revenue=("revenue", "sum"))

    print(f"\nTotal revenue: INR {total_revenue:,.2f}")
    print(f"Total orders: {total_orders}")
    print(f"Average order value: INR {avg_order_value:,.2f}")
    print("\nRevenue by category:\n", by_category.round(2))
    print("\nRevenue by region:\n", by_region.round(2))
    print("\nRevenue by channel:\n", by_channel.round(2))
    print("\nMonthly revenue:\n", monthly.round(2))
    print("\nDiscount impact:\n", discount_impact.round(2))

    # --- SQL analysis on SQLite ---
    conn = sqlite3.connect(":memory:")
    df.assign(order_date=df["order_date"].dt.strftime("%Y-%m-%d")).to_sql("sales", conn, index=False)
    queries = Path("queries.sql").read_text(encoding="utf-8")
    print("\n--- SQL query results (queries.sql) ---")
    for statement in [q.strip() for q in queries.split(";") if q.strip() and "SELECT" in q.upper()]:
        result = pd.read_sql_query(statement, conn)
        print("\n", result.to_string(index=False))
    conn.close()

    # --- Charts ---
    fig, ax = plt.subplots(figsize=(9, 4.5))
    monthly.plot(ax=ax, marker="o")
    ax.set_title("Monthly Revenue (Synthetic Sales Data, 2025)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (INR)")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.3)
    save_chart(fig, "monthly_revenue")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    by_category.plot(kind="bar", ax=ax)
    ax.set_title("Revenue by Category (Synthetic Sales Data)")
    ax.set_xlabel("Category")
    ax.set_ylabel("Revenue (INR)")
    ax.tick_params(axis="x", rotation=20)
    save_chart(fig, "revenue_by_category")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    by_region.plot(kind="bar", ax=ax, color="teal")
    ax.set_title("Revenue by Region (Synthetic Sales Data)")
    ax.set_xlabel("Region")
    ax.set_ylabel("Revenue (INR)")
    ax.tick_params(axis="x", rotation=0)
    save_chart(fig, "revenue_by_region")

    insights = {
        "dataset": "synthetic (generate_data.py, seed=42)",
        "total_orders": total_orders,
        "total_revenue_inr": round(total_revenue, 2),
        "average_order_value_inr": round(avg_order_value, 2),
        "revenue_by_category_inr": {k: round(float(v), 2) for k, v in by_category.items()},
        "revenue_by_region_inr": {k: round(float(v), 2) for k, v in by_region.items()},
        "revenue_by_channel_inr": {k: round(float(v), 2) for k, v in by_channel.items()},
        "monthly_revenue_inr": {k: round(float(v), 2) for k, v in monthly.items()},
        "top_category": str(by_category.index[0]),
        "top_region": str(by_region.index[0]),
        "best_month": str(monthly.idxmax()),
        "online_share_pct": round(float(by_channel.get("Online", 0) / total_revenue * 100), 1),
    }
    Path("insights.json").write_text(json.dumps(insights, indent=2) + "\n", encoding="utf-8")
    print("\nSaved insights.json")


if __name__ == "__main__":
    main()
