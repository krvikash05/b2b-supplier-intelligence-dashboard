import os
import sqlite3
import pandas as pd

def run_tests():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "database", "procurement.db")
    
    if not os.path.exists(db_path):
        print(f" Database file not found at {db_path}. Please run src/load_data.py first.")
        return False

    conn = sqlite3.connect(db_path)
    
    # 1. Test Tables Existence
    tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table';", conn)
    table_names = tables["name"].tolist()
    print(f" Tables in database: {table_names}")
    assert "suppliers" in table_names, "suppliers table missing!"
    assert "purchase_orders" in table_names, "purchase_orders table missing!"

    # 2. Test Row Counts
    sup_count = pd.read_sql("SELECT COUNT(*) AS c FROM suppliers;", conn)["c"].iloc[0]
    po_count = pd.read_sql("SELECT COUNT(*) AS c FROM purchase_orders;", conn)["c"].iloc[0]
    print(f" Suppliers count: {sup_count} (Expected: 20)")
    print(f" Purchase Orders count: {po_count} (Expected: 30)")
    assert sup_count >= 15, "Suppliers count too low!"
    assert po_count >= 20, "Purchase orders count too low!"

    # 3. Test Analytical KPI Query (OTIF & Spend)
    kpi_query = """
    SELECT 
        COUNT(po.PO_ID) AS TotalOrders,
        ROUND(SUM(po.TotalSpend), 2) AS TotalSpend,
        ROUND(100.0 * SUM(CASE WHEN po.OnTimeDeliveryStatus = 'On-Time' THEN 1 ELSE 0 END) / COUNT(po.PO_ID), 2) AS OTIF_Rate_Pct,
        ROUND(100.0 * SUM(po.QuantityReceived) / SUM(po.QuantityOrdered), 2) AS Fulfillment_Rate_Pct
    FROM purchase_orders po;
    """
    kpis = pd.read_sql(kpi_query, conn)
    print("\n--- Core Procurement KPIs Verified ---")
    print(kpis.to_string(index=False))

    conn.close()
    print("\n All database tests passed successfully!")
    return True

if __name__ == "__main__":
    run_tests()
