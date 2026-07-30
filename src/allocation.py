import sqlite3
import pandas as pd

# Read supplier data
conn = sqlite3.connect("database/procurement.db")

df = pd.read_sql("SELECT * FROM suppliers", conn)

conn.close()

# ---------- Supplier Scoring ----------

df["CostScore"] = (
    (df["UnitCost"].max() - df["UnitCost"])
    / (df["UnitCost"].max() - df["UnitCost"].min())
)

df["QualityScoreNorm"] = (
    (df["QualityScore"] - df["QualityScore"].min())
    / (df["QualityScore"].max() - df["QualityScore"].min())
)

df["DeliveryScore"] = (
    (df["DeliveryReliability"] - df["DeliveryReliability"].min())
    / (df["DeliveryReliability"].max() - df["DeliveryReliability"].min())
)

df["LeadTimeScore"] = (
    (df["LeadTime"].max() - df["LeadTime"])
    / (df["LeadTime"].max() - df["LeadTime"].min())
)

df["SupplierScore"] = (
    0.40 * df["CostScore"]
    + 0.30 * df["QualityScoreNorm"]
    + 0.20 * df["DeliveryScore"]
    + 0.10 * df["LeadTimeScore"]
)

# Sort suppliers
df = df.sort_values(by="SupplierScore", ascending=False)

# ---------- Order Allocation ----------

required_quantity = 1000

remaining = required_quantity

allocation = []

for _, row in df.iterrows():

    if remaining <= 0:
        break

    allocated = min(row["Capacity"], remaining)

    allocation.append({
        "Supplier": row["SupplierName"],
        "AllocatedQuantity": allocated,
        "UnitCost": row["UnitCost"],
        "TotalCost": allocated * row["UnitCost"]
    })

    remaining -= allocated

allocation_df = pd.DataFrame(allocation)

print("\n===== Order Allocation =====\n")
print(allocation_df)

print("\nTotal Procurement Cost: ₹{:,.0f}".format(allocation_df["TotalCost"].sum()))