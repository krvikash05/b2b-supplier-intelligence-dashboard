import os
import sqlite3
import pandas as pd
import numpy as np

def score_suppliers(
    weight_cost: float = 0.35,
    weight_quality: float = 0.30,
    weight_delivery: float = 0.20,
    weight_lead_time: float = 0.10,
    weight_defect: float = 0.05
) -> pd.DataFrame:
    """
    Computes multi-criteria normalized supplier scores using dynamic priority weights.
    All criteria normalized to [0, 1] range:
    - Cost: lower is better
    - Quality: higher is better
    - Delivery Reliability: higher is better
    - Lead Time: lower is better
    - Defect Rate: lower is better
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "database", "procurement.db")
    
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("SELECT * FROM suppliers", conn)
    conn.close()

    # Normalize weights to sum to 1.0
    total_weight = weight_cost + weight_quality + weight_delivery + weight_lead_time + weight_defect
    if total_weight <= 0:
        raise ValueError("At least one weight must be positive.")
    
    w_cost = weight_cost / total_weight
    w_qual = weight_quality / total_weight
    w_del = weight_delivery / total_weight
    w_lead = weight_lead_time / total_weight
    w_def = weight_defect / total_weight

    # 1. Cost Score (Lower is better)
    cost_max, cost_min = df["UnitCost"].max(), df["UnitCost"].min()
    df["Norm_Cost"] = (cost_max - df["UnitCost"]) / (cost_max - cost_min + 1e-9)

    # 2. Quality Score (Higher is better)
    qual_max, qual_min = df["QualityScore"].max(), df["QualityScore"].min()
    df["Norm_Quality"] = (df["QualityScore"] - qual_min) / (qual_max - qual_min + 1e-9)

    # 3. Delivery Score (Higher is better)
    del_max, del_min = df["DeliveryReliability"].max(), df["DeliveryReliability"].min()
    df["Norm_Delivery"] = (df["DeliveryReliability"] - del_min) / (del_max - del_min + 1e-9)

    # 4. Lead Time Score (Lower is better)
    lead_max, lead_min = df["LeadTime"].max(), df["LeadTime"].min()
    df["Norm_LeadTime"] = (lead_max - df["LeadTime"]) / (lead_max - lead_min + 1e-9)

    # 5. Defect Score (Lower is better)
    def_max, def_min = df["DefectRate"].max(), df["DefectRate"].min()
    df["Norm_Defect"] = (def_max - df["DefectRate"]) / (def_max - def_min + 1e-9)

    # Final Composite Supplier Score
    df["SupplierScore"] = (
        w_cost * df["Norm_Cost"]
        + w_qual * df["Norm_Quality"]
        + w_del * df["Norm_Delivery"]
        + w_lead * df["Norm_LeadTime"]
        + w_def * df["Norm_Defect"]
    )

    df["Rank"] = df["SupplierScore"].rank(ascending=False, method="min").astype(int)
    df = df.sort_values(by="Rank")

    return df

if __name__ == "__main__":
    ranked_df = score_suppliers()
    print("\n================ TOP 10 RANKED SUPPLIERS ================\n")
    cols_to_show = [
        "Rank", "SupplierID", "SupplierName", "Category", 
        "SupplierScore", "UnitCost", "QualityScore", "DeliveryReliability", "LeadTime"
    ]
    ranked_df["SupplierScore"] = ranked_df["SupplierScore"].round(4)
    print(ranked_df[cols_to_show].head(10).to_string(index=False))
