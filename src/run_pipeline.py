"""Generate synthetic data, load SQLite, run SQL analysis, and chart results."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_data import generate_transactions

ROOT = Path(__file__).resolve().parents[1]

QUERIES = {
    "headline_totals": """
        SELECT COUNT(*) AS transactions, ROUND(SUM(sales), 2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit,
               ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct,
               ROUND(AVG(sales), 2) AS average_order_value
        FROM fact_sales
    """,
    "sales_by_category": """
        SELECT category, COUNT(*) AS transactions,
               ROUND(SUM(sales), 2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit,
               ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct
        FROM fact_sales GROUP BY category ORDER BY total_sales DESC
    """,
    "sales_by_region": """
        SELECT region, COUNT(*) AS transactions,
               ROUND(SUM(sales), 2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit
        FROM fact_sales GROUP BY region ORDER BY total_sales DESC
    """,
    "monthly_trend": """
        SELECT substr(order_date, 1, 7) AS order_month, COUNT(*) AS transactions,
               ROUND(SUM(sales), 2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit
        FROM fact_sales GROUP BY order_month ORDER BY order_month
    """,
    "top_products_by_profit": """
        SELECT product_name, category, SUM(quantity) AS units_sold,
               ROUND(SUM(sales), 2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit
        FROM fact_sales GROUP BY product_name, category
        ORDER BY total_profit DESC LIMIT 10
    """,
    "discount_impact": """
        SELECT discount, COUNT(*) AS transactions,
               ROUND(SUM(sales), 2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit,
               ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct
        FROM fact_sales GROUP BY discount ORDER BY discount
    """,
}


def build_database(frame: pd.DataFrame, db_path: Path) -> sqlite3.Connection:
    if db_path.exists():
        db_path.unlink()
    connection = sqlite3.connect(db_path)
    schema = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    connection.executescript(schema)
    frame.to_sql("fact_sales", connection, if_exists="append", index=False)
    connection.commit()
    return connection


def main() -> None:
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "outputs").mkdir(exist_ok=True)
    frame = generate_transactions(n_records=9900, seed=42)
    frame.to_csv(ROOT / "data" / "superstore_transactions.csv", index=False)

    connection = build_database(frame, ROOT / "data" / "superstore.db")
    results = {}
    for name, query in QUERIES.items():
        result = pd.read_sql_query(query, connection)
        results[name] = result.to_dict(orient="records")
        result.to_csv(ROOT / "outputs" / f"{name}.csv", index=False)
    connection.close()

    monthly = pd.DataFrame(results["monthly_trend"])
    monthly["order_month"] = pd.to_datetime(monthly["order_month"])
    by_category = pd.DataFrame(results["sales_by_category"])

    figure, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    axes[0].plot(monthly["order_month"], monthly["total_sales"], marker="o", linewidth=2)
    axes[0].set_title("Monthly sales (synthetic data)")
    axes[0].set_ylabel("Sales ($)")
    axes[0].tick_params(axis="x", rotation=35)
    axes[0].grid(alpha=0.3)
    axes[1].bar(by_category["category"], by_category["total_profit"], color="#4C78A8")
    axes[1].set_title("Total profit by category (synthetic data)")
    axes[1].set_ylabel("Profit ($)")
    axes[1].grid(axis="y", alpha=0.3)
    figure.tight_layout()
    figure.savefig(ROOT / "outputs" / "sales_dashboard_charts.png", dpi=160)
    figure.savefig(ROOT / "outputs" / "sales_dashboard_charts.svg")
    plt.close(figure)

    summary = {
        "data_note": "Fully synthetic transactions generated in December 2026. No real superstore data.",
        "transactions": int(len(frame)),
        "date_range": [str(frame["order_date"].min()), str(frame["order_date"].max())],
        "headline_totals": results["headline_totals"][0],
        "sales_by_category": results["sales_by_category"],
        "sales_by_region": results["sales_by_region"],
        "top_product_by_profit": results["top_products_by_profit"][0],
        "power_bi_note": "No .pbix file is included. See docs/dax_measures.md to recreate the dashboard.",
    }
    with open(ROOT / "outputs" / "summary.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
