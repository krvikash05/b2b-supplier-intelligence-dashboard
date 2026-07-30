import sqlite3
import pandas as pd

# -----------------------------
# Read data from SQLite
# -----------------------------
conn = sqlite3.connect("database/procurement.db")

df = pd.read_sql("SELECT * FROM suppliers", conn)

conn.close()

# -----------------------------
# Normalize the metrics
# -----------------------------

# Lower cost is better
df["CostScore"] = (
    (df["UnitCost"].max() - df["UnitCost"])
    / (df["UnitCost"].max() - df["UnitCost"].min())
)

# Higher quality is better
df["QualityScoreNorm"] = (
    (df["QualityScore"] - df["QualityScore"].min())
    / (df["QualityScore"].max() - df["QualityScore"].min())
)

# Higher delivery reliability is better
df["DeliveryScore"] = (
    (df["DeliveryReliability"] - df["DeliveryReliability"].min())
    / (df["DeliveryReliability"].max() - df["DeliveryReliability"].min())
)

# Lower lead time is better
df["LeadTimeScore"] = (
    (df["LeadTime"].max() - df["LeadTime"])
    / (df["LeadTime"].max() - df["LeadTime"].min())
)

# -----------------------------
# Final Supplier Score
# -----------------------------

df["SupplierScore"] = (
    0.40 * df["CostScore"]
    + 0.30 * df["QualityScoreNorm"]
    + 0.20 * df["DeliveryScore"]
    + 0.10 * df["LeadTimeScore"]
)

# -----------------------------
# Rank Suppliers
# -----------------------------

df = df.sort_values(
    by="SupplierScore",
    ascending=False
)

# -----------------------------
# Show Results
# -----------------------------

print("\n===== Supplier Rankings =====\n")

print(
    df[
        [
            "SupplierName",
            "SupplierScore",
            "UnitCost",
            "QualityScore",
            "DeliveryReliability",
            "LeadTime",
        ]
    ]
)