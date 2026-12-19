
import sqlite3
import pandas as pd
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "stocksense.db"


def connect():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with closing(connect()) as conn, conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS products (
                product_id TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                current_stock INTEGER NOT NULL
                    CHECK(current_stock >= 0),
                lead_time_days INTEGER NOT NULL
                    CHECK(lead_time_days > 0),
                unit_cost REAL NOT NULL
                    CHECK(unit_cost >= 0),
                expiry_date TEXT
            );

            CREATE TABLE IF NOT EXISTS sales (
                date TEXT NOT NULL,
                product_id TEXT NOT NULL,
                units_sold INTEGER NOT NULL
                    CHECK(units_sold >= 0),
                promotion INTEGER NOT NULL
                    CHECK(promotion IN (0, 1)),
                holiday INTEGER NOT NULL
                    CHECK(holiday IN (0, 1)),
                PRIMARY KEY (date, product_id),
                FOREIGN KEY (product_id)
                    REFERENCES products(product_id)
            );

            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id TEXT NOT NULL,
                movement_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                previous_stock INTEGER NOT NULL,
                new_stock INTEGER NOT NULL,
                note TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id)
                    REFERENCES products(product_id)
            );
        """)


def import_dataset(products_df, sales_df):
    init_db()

    products = [
        "product_id", "product_name", "category",
        "current_stock", "lead_time_days",
        "unit_cost", "expiry_date"
    ]

    sales = [
        "date", "product_id", "units_sold",
        "promotion", "holiday"
    ]

    p = products_df[products].copy()
    s = sales_df[sales].copy()

    p["expiry_date"] = p["expiry_date"].fillna("")

    if p.empty or s.empty:
        raise ValueError("Datasets cannot be empty.")

    if p["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs.")

    if not set(s["product_id"]).issubset(set(p["product_id"])):
        raise ValueError("Unknown product IDs in sales data.")

    with closing(connect()) as conn, conn:

        conn.execute("DELETE FROM stock_movements")
        conn.execute("DELETE FROM sales")
        conn.execute("DELETE FROM products")

        conn.executemany("""
            INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?)
        """, p.itertuples(index=False, name=None))

        conn.executemany("""
            INSERT INTO sales VALUES (?, ?, ?, ?, ?)
        """, s.itertuples(index=False, name=None))


def get_products():
    with closing(connect()) as conn:
        return pd.read_sql_query(
            "SELECT * FROM products ORDER BY product_id",
            conn
        )


def get_sales():
    with closing(connect()) as conn:
        return pd.read_sql_query(
            "SELECT * FROM sales ORDER BY date",
            conn
        )


def get_movements():
    with closing(connect()) as conn:
        return pd.read_sql_query(
            "SELECT * FROM stock_movements ORDER BY id DESC",
            conn
        )


def record_movement(
    product_id,
    movement_type,
    quantity,
    note=""
):

    if int(quantity) != quantity or quantity < 0:
        raise ValueError("Enter a valid whole-number quantity.")

    quantity = int(quantity)

    if movement_type not in ["IN", "OUT", "ADJUST"]:
        raise ValueError("Invalid movement type.")

    if movement_type != "ADJUST" and quantity == 0:
        raise ValueError("Quantity must be greater than zero.")

    with closing(connect()) as conn, conn:

        conn.execute("BEGIN IMMEDIATE")

        product = conn.execute("""
            SELECT current_stock
            FROM products
            WHERE product_id = ?
        """, (product_id,)).fetchone()

        if product is None:
            raise ValueError("Product not found.")

        previous_stock = product[0]

        if movement_type == "IN":
            new_stock = previous_stock + quantity

        elif movement_type == "OUT":
            new_stock = previous_stock - quantity

        else:
            new_stock = quantity

        if new_stock < 0:
            raise ValueError("Insufficient stock available.")

        conn.execute("""
            UPDATE products
            SET current_stock = ?
            WHERE product_id = ?
        """, (new_stock, product_id))

        conn.execute("""
            INSERT INTO stock_movements
            (
                product_id, movement_type, quantity,
                previous_stock, new_stock, note
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            product_id, movement_type, quantity,
            previous_stock, new_stock, note
        ))

        return new_stock


if __name__ == "__main__":
    init_db()
    print("StockSense database initialized successfully!")
    print("Products, sales and stock movements tables created.")
