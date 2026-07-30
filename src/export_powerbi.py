import sqlite3
import pandas as pd

conn = sqlite3.connect("database/procurement.db")

df = pd.read_sql(
    "SELECT * FROM suppliers",
    conn
)

conn.close()

df.to_csv(
    "dashboard/suppliers_powerbi.csv",
    index=False
)

print("Power BI data exported successfully!")