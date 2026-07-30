import sqlite3
import pandas as pd

conn = sqlite3.connect("database/procurement.db")

query = "SELECT * FROM suppliers;"

df = pd.read_sql(query, conn)

print(df)

conn.close()