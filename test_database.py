import database as db
import pandas as pd
from tempfile import TemporaryDirectory
from pathlib import Path

with TemporaryDirectory() as folder:

    db.DB_PATH = Path(folder) / "test.db"

    products = pd.DataFrame([{
        "product_id": "P001",
        "product_name": "Rice 5kg",
        "category": "Groceries",
        "current_stock": 25,
        "lead_time_days": 3,
        "unit_cost": 250,
        "expiry_date": ""
    }])

    sales = pd.DataFrame([{
        "date": "2026-12-18",
        "product_id": "P001",
        "units_sold": 10,
        "promotion": 0,
        "holiday": 0
    }])

    db.import_dataset(products, sales)

    assert db.record_movement("P001", "IN", 15) == 40

    assert db.record_movement("P001", "OUT", 10) == 30

    assert db.record_movement("P001", "ADJUST", 28) == 28

    try:
        db.record_movement("P001", "OUT", 100)
        raise AssertionError("Invalid transaction accepted")
    except ValueError:
        print("Negative stock prevention passed!")

    print(db.get_products())
    print(db.get_movements())

    print("All database tests passed!")