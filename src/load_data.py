import sqlite3
import pandas as pd

# Read supplier CSV
df = pd.read_csv("data/suppliers.csv")

# Connect to SQLite database
conn = sqlite3.connect("database/procurement.db")

# Store data in a table named suppliers
df.to_sql("suppliers", conn, if_exists="replace", index=False)

conn.commit()
conn.close()

print("Database created successfully!")
print(df.head())