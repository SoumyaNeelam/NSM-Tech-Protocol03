"""Generate reproducible synthetic product and daily retail sales data."""

from pathlib import Path

import numpy as np
import pandas as pd


SEED = 42
END_DATE = pd.Timestamp("2026-12-18")
DAYS = 180

PRODUCTS = [
    ("Rice 5kg", "Groceries", 42, 3.2, 1.0),
    ("Wheat Flour 5kg", "Groceries", 35, 2.7, 0.9),
    ("Cooking Oil 1L", "Groceries", 30, 2.1, 0.8),
    ("Sugar 1kg", "Groceries", 24, 1.8, 1.0),
    ("Milk 1L", "Dairy", 55, 5.5, 1.15),
    ("Curd 500g", "Dairy", 32, 3.4, 1.0),
    ("Butter 100g", "Dairy", 18, 1.3, 0.85),
    ("Biscuits Pack", "Packaged foods", 38, 4.1, 1.0),
    ("Instant Noodles", "Packaged foods", 44, 5.0, 1.1),
    ("Tea 250g", "Packaged foods", 22, 1.6, 1.0),
    ("Laundry Detergent 1kg", "Household products", 16, 0.9, 0.8),
    ("Dish Soap 500ml", "Household products", 20, 1.2, 0.9),
]


def generate_data(output_dir=None):
    """Create products.csv and sales.csv and return their DataFrames.

    All records are synthetic and generated deterministically from ``SEED``.
    ``output_dir`` defaults to the ``data`` directory beside this script.
    """
    rng = np.random.default_rng(SEED)
    output_dir = Path(output_dir) if output_dir else Path(__file__).resolve().parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    dates = pd.date_range(end=END_DATE, periods=DAYS, freq="D")
    product_rows, sales_rows = [], []
    holiday_dates = {pd.Timestamp(d) for d in (
        "2026-07-17", "2026-08-15", "2026-10-20", "2026-11-08", "2026-12-01"
    )}
    for index, (name, category, stock, daily_mean, trend) in enumerate(PRODUCTS, 1):
        product_id = f"P{index:03d}"
        perishable = category == "Dairy"
        expiry = (END_DATE + pd.Timedelta(days=int(rng.integers(15, 100)))).strftime("%Y-%m-%d") if perishable else ""
        unit_cost = round(float(rng.uniform(18, 420)), 2)
        lead_time = int(rng.integers(1, 15))
        product_rows.append({
            "product_id": product_id, "product_name": name, "category": category,
            "current_stock": stock, "lead_time_days": lead_time,
            "unit_cost": unit_cost, "expiry_date": expiry,
        })
        weekday_factor = np.array([0.88, 0.91, 0.97, 1.0, 1.08, 1.24, 1.19])
        for day_index, date in enumerate(dates):
            promotion = int(rng.random() < (0.12 if day_index % 3 else 0.18))
            holiday = int(date in holiday_dates)
            level = daily_mean * (1 + (trend - 1) * day_index / (DAYS - 1))
            expected = level * weekday_factor[date.dayofweek] * (1.45 if promotion else 1) * (1.65 if holiday else 1)
            # Occasional zero-demand days and Poisson variation make the series realistic.
            units = 0 if rng.random() < 0.045 else int(rng.poisson(expected))
            sales_rows.append({"date": date.strftime("%Y-%m-%d"), "product_id": product_id,
                               "units_sold": units, "promotion": promotion, "holiday": holiday})
    products = pd.DataFrame(product_rows, columns=["product_id", "product_name", "category", "current_stock", "lead_time_days", "unit_cost", "expiry_date"])
    sales = pd.DataFrame(sales_rows, columns=["date", "product_id", "units_sold", "promotion", "holiday"])
    products.to_csv(output_dir / "products.csv", index=False)
    sales.to_csv(output_dir / "sales.csv", index=False)
    return products, sales


if __name__ == "__main__":
    products_df, sales_df = generate_data()
    print(f"Generated synthetic data: {len(products_df)} products, {len(sales_df)} daily sales rows.")
