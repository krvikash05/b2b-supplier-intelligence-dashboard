import os
import sqlite3
import pandas as pd

def initialize_database():
    """Builds relational database schema and loads suppliers and PO transactions."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_dir = os.path.join(base_dir, "database")
    os.makedirs(db_dir, exist_ok=True)
    
    db_path = os.path.join(db_dir, "procurement.db")
    schema_path = os.path.join(base_dir, "sql", "create_tables.sql")
    suppliers_csv = os.path.join(base_dir, "data", "suppliers.csv")
    po_csv = os.path.join(base_dir, "data", "purchase_orders.csv")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Execute DDL schema
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    cursor.executescript(schema_sql)

    # Load suppliers master
    suppliers_df = pd.read_csv(suppliers_csv)
    suppliers_df.to_sql("suppliers", conn, if_exists="replace", index=False)
    print(f" Loaded {len(suppliers_df)} records into 'suppliers' table.")

    # Load purchase orders fact table
    if os.path.exists(po_csv):
        po_df = pd.read_csv(po_csv)
        po_df.to_sql("purchase_orders", conn, if_exists="replace", index=False)
        print(f" Loaded {len(po_df)} records into 'purchase_orders' table.")

    conn.commit()
    conn.close()
    print(f" Database successfully initialized at: {db_path}")

if __name__ == "__main__":
    initialize_database()
