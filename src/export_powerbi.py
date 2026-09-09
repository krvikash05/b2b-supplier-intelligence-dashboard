import os
import sqlite3
import pandas as pd
from supplier_ml import segment_suppliers
from supplier_scoring import score_suppliers

def export_powerbi_datasets():
    """
    Exports clean, star-schema datasets and enriched metrics for Power BI ingestion:
    1. dim_suppliers.csv (with ML Clusters and Multi-criteria Scores)
    2. fact_purchase_orders.csv (with delivery flags, lead time, spend metrics)
    3. suppliers_powerbi.csv (flat consolidated table for quick single-table reports)
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dashboard_dir = os.path.join(base_dir, "dashboard")
    os.makedirs(dashboard_dir, exist_ok=True)
    db_path = os.path.join(base_dir, "database", "procurement.db")

    conn = sqlite3.connect(db_path)
    po_df = pd.read_sql("SELECT * FROM purchase_orders", conn)
    conn.close()

    # Get ML-clustered & scored suppliers
    scored_df = score_suppliers()
    ml_df = segment_suppliers()
    
    # Merge ML cluster & tier columns into suppliers dimension
    dim_suppliers = scored_df.merge(
        ml_df[["SupplierID", "ClusterID", "SupplierTier", "RiskCategory", "PCA_1", "PCA_2"]],
        on="SupplierID",
        how="left"
    )

    # 1. Save Dimension Table
    dim_path = os.path.join(dashboard_dir, "dim_suppliers.csv")
    dim_suppliers.to_csv(dim_path, index=False)
    print(f" Saved dimension table: {dim_path} ({len(dim_suppliers)} rows)")

    # 2. Save Fact Table
    fact_path = os.path.join(dashboard_dir, "fact_purchase_orders.csv")
    po_df.to_csv(fact_path, index=False)
    print(f" Saved fact table: {fact_path} ({len(po_df)} rows)")

    # 3. Save Legacy consolidated file for backward compatibility
    legacy_path = os.path.join(dashboard_dir, "suppliers_powerbi.csv")
    dim_suppliers.to_csv(legacy_path, index=False)
    print(f" Saved consolidated table: {legacy_path}")

    print("\n Power BI dataset export complete!")

if __name__ == "__main__":
    export_powerbi_datasets()
