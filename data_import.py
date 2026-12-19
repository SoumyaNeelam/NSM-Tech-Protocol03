
import pandas as pd
import numpy as np


def validate_data(products, sales):

    products = products.copy()
    sales = sales.copy()

    # Optional information
    if "expiry_date" not in products:
        products["expiry_date"] = ""

    for col in ["promotion", "holiday"]:
        if col not in sales:
            sales[col] = 0

    product_columns = [
        "product_id", "product_name", "category",
        "current_stock", "lead_time_days",
        "unit_cost", "expiry_date"
    ]

    sales_columns = [
        "date", "product_id", "units_sold",
        "promotion", "holiday"
    ]

    for col in product_columns:
        if col not in products:
            raise ValueError(f"Missing product column: {col}")

    for col in sales_columns:
        if col not in sales:
            raise ValueError(f"Missing sales column: {col}")

    products = products[product_columns]
    sales = sales[sales_columns]

    if products.empty or sales.empty:
        raise ValueError("Datasets cannot be empty.")

    for col in ["product_id", "product_name", "category"]:
        products[col] = products[col].fillna("").astype(str).str.strip()

        if (products[col] == "").any():
            raise ValueError(f"Empty values in {col}")

    sales["product_id"] = (
        sales["product_id"].fillna("").astype(str).str.strip()
    )

    if products["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs.")

    def check_number(df, col, integer=True):

        values = pd.to_numeric(df[col], errors="coerce")

        if values.isna().any() or not np.isfinite(values).all():
            raise ValueError(f"Invalid numeric values in {col}")

        if (values < 0).any():
            raise ValueError(f"Negative values in {col}")

        if integer:
            if (values % 1 != 0).any():
                raise ValueError(f"{col} must contain whole numbers")

            df[col] = values.astype(int)
        else:
            df[col] = values.astype(float)

    check_number(products, "current_stock")
    check_number(products, "lead_time_days")
    check_number(products, "unit_cost", integer=False)

    check_number(sales, "units_sold")
    check_number(sales, "promotion")
    check_number(sales, "holiday")

    if not products["lead_time_days"].between(1, 30).all():
        raise ValueError("Lead time must be between 1 and 30 days.")

    for col in ["promotion", "holiday"]:
        if not sales[col].isin([0, 1]).all():
            raise ValueError(f"{col} must contain 0 or 1.")

    dates = pd.to_datetime(
        sales["date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    if dates.isna().any():
        raise ValueError("Sales dates must use YYYY-MM-DD.")

    sales["date"] = dates.dt.strftime("%Y-%m-%d")

    expiry = products["expiry_date"].fillna("").astype(str).str.strip()

    parsed_expiry = pd.to_datetime(
        expiry,
        format="%Y-%m-%d",
        errors="coerce"
    )

    if ((expiry != "") & parsed_expiry.isna()).any():
        raise ValueError("Invalid expiry date.")

    products["expiry_date"] = (
        parsed_expiry.dt.strftime("%Y-%m-%d").fillna("")
    )

    if sales.duplicated(["date", "product_id"]).any():
        raise ValueError("Duplicate product/date sales records.")

    if set(sales["product_id"]) != set(products["product_id"]):
        raise ValueError("Product IDs must match in both datasets.")

    for product_id, group in sales.groupby("product_id"):

        dates = pd.to_datetime(group["date"]).sort_values()

        if len(dates) < 60:
            raise ValueError(
                f"{product_id} requires at least 60 days of sales."
            )

        expected = (dates.iloc[-1] - dates.iloc[0]).days + 1

        if expected != len(dates):
            raise ValueError(
                f"Missing daily sales observations for {product_id}."
            )

    return products, sales


def make_preview_data():

    products = pd.DataFrame([
        ["P001", "Rice 5kg", "Groceries", 25, 3, 250, ""],
        ["P002", "Milk 1L", "Dairy", 10, 2, 55, "2026-12-22"],
        ["P003", "Sugar 1kg", "Groceries", 200, 4, 42, ""]
    ], columns=[
        "product_id", "product_name", "category",
        "current_stock", "lead_time_days",
        "unit_cost", "expiry_date"
    ])

    rng = np.random.default_rng(42)

    dates = pd.date_range(
        end="2026-12-18",
        periods=90
    )

    rows = []

    for product_id, demand in [
        ("P001", 10), ("P002", 15), ("P003", 8)
    ]:

        for date in dates:

            promotion = int(rng.random() < 0.08)
            holiday = int(rng.random() < 0.03)

            expected = (
                demand
                + 3 * int(date.dayofweek >= 5)
                + 4 * promotion
                + 3 * holiday
            )

            rows.append({
                "date": date.strftime("%Y-%m-%d"),
                "product_id": product_id,
                "units_sold": int(rng.poisson(expected)),
                "promotion": promotion,
                "holiday": holiday
            })

    return products, pd.DataFrame(rows)
