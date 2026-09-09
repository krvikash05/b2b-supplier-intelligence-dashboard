import os
import sqlite3
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

def segment_suppliers(n_clusters: int = 4, random_state: int = 42) -> pd.DataFrame:
    """
    Applies Scikit-learn StandardScaler and KMeans clustering to segment suppliers
    into operational tiers based on quality, reliability, defects, cost, and lead time.
    Also computes PCA coordinates for 2D cluster visualization.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "database", "procurement.db")
    
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("SELECT * FROM suppliers", conn)
    conn.close()

    feature_cols = ["UnitCost", "QualityScore", "DeliveryReliability", "LeadTime", "DefectRate"]
    X = df[feature_cols].copy()

    # Standardize features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # KMeans Clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    df["ClusterID"] = kmeans.fit_predict(X_scaled)

    # 2D PCA projection for visualization
    pca = PCA(n_components=2, random_state=random_state)
    coords = pca.fit_transform(X_scaled)
    df["PCA_1"] = coords[:, 0]
    df["PCA_2"] = coords[:, 1]
    df["PCA_Variance_Explained"] = round(float(pca.explained_variance_ratio_.sum()) * 100, 1)

    # Intelligent Tier Profiling based on cluster means
    cluster_means = df.groupby("ClusterID")[feature_cols].mean()
    # Rank clusters by a composite quality-reliability vs defect ratio
    composite_health = (
        cluster_means["QualityScore"] * 0.4
        + cluster_means["DeliveryReliability"] * 0.4
        - cluster_means["DefectRate"] * 5.0
        - cluster_means["LeadTime"] * 2.0
    )
    ranked_clusters = composite_health.sort_values(ascending=False).index.tolist()

    tier_labels = {
        ranked_clusters[0]: "Tier 1: Strategic Partners",
        ranked_clusters[1]: "Tier 2: Cost-Efficient High Volume",
        ranked_clusters[2]: "Tier 3: Conditional / Development",
        ranked_clusters[3]: "Tier 4: High Risk / Watchlist"
    }

    df["SupplierTier"] = df["ClusterID"].map(tier_labels)
    df["RiskCategory"] = df["ClusterID"].map({
        ranked_clusters[0]: "Low Risk",
        ranked_clusters[1]: "Moderate Risk",
        ranked_clusters[2]: "Medium Risk",
        ranked_clusters[3]: "High Risk"
    })

    return df

if __name__ == "__main__":
    clustered_df = segment_suppliers()
    print("\n================ SCIKIT-LEARN SUPPLIER SEGMENTATION ================\n")
    print(clustered_df[["SupplierID", "SupplierName", "Category", "SupplierTier", "RiskCategory", "QualityScore", "DeliveryReliability", "DefectRate"]].to_string(index=False))
    
    print("\n--- Cluster Distribution Summary ---")
    summary = clustered_df.groupby("SupplierTier").agg({
        "SupplierID": "count",
        "QualityScore": "mean",
        "DeliveryReliability": "mean",
        "DefectRate": "mean",
        "UnitCost": "mean"
    }).rename(columns={"SupplierID": "SupplierCount"}).round(2)
    print(summary.to_string())
