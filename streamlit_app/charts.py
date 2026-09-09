import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

def supplier_score_chart(df: pd.DataFrame):
    """Bar chart of top suppliers sorted by composite score."""
    top_df = df.head(10).sort_values(by="SupplierScore", ascending=True)
    fig = px.bar(
        top_df,
        x="SupplierScore",
        y="SupplierName",
        orientation="h",
        color="SupplierScore",
        color_continuous_scale="Blues",
        text=top_df["SupplierScore"].round(3),
        title="Top 10 Suppliers by Multi-Criteria Score",
        labels={"SupplierScore": "Composite Score", "SupplierName": "Supplier"}
    )
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20), height=380)
    fig.update_traces(textposition="outside")
    return fig

def cost_quality_chart(df: pd.DataFrame):
    """Bubble chart plotting Unit Cost vs Quality with bubble size as Capacity."""
    fig = px.scatter(
        df,
        x="UnitCost",
        y="QualityScore",
        size="Capacity",
        color="Category",
        hover_name="SupplierName",
        hover_data=["DeliveryReliability", "LeadTime", "DefectRate"],
        title="Cost vs. Quality Trade-Off (Size = Capacity)",
        labels={"UnitCost": "Unit Cost (₹)", "QualityScore": "Quality Score (0-100)"}
    )
    fig.update_layout(template="plotly_white", height=400, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def cluster_scatter_chart(df: pd.DataFrame):
    """2D PCA Projection of Scikit-learn Supplier Risk Clusters."""
    fig = px.scatter(
        df,
        x="PCA_1",
        y="PCA_2",
        color="SupplierTier",
        symbol="RiskCategory",
        hover_name="SupplierName",
        hover_data=["Category", "QualityScore", "DeliveryReliability", "UnitCost", "DefectRate"],
        title="Scikit-Learn Supplier Segmentation (PCA Latent Space)",
        labels={"PCA_1": "Principal Component 1 (Performance/Quality)", "PCA_2": "Principal Component 2 (Cost/Lead Time)"},
        color_discrete_map={
            "Tier 1: Strategic Partners": "#10B981",
            "Tier 2: Cost-Efficient High Volume": "#3B82F6",
            "Tier 3: Conditional / Development": "#F59E0B",
            "Tier 4: High Risk / Watchlist": "#EF4444"
        }
    )
    fig.update_traces(marker=dict(size=14, line=dict(width=1.5, color="DarkSlateGrey")))
    fig.update_layout(template="plotly_white", height=450, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def radar_comparison_chart(df: pd.DataFrame, top_n: int = 4):
    """Radar/Spider chart comparing the top N suppliers across key dimensions."""
    top_df = df.head(top_n)
    categories = ["Quality", "Delivery", "Cost Efficiency", "Lead Time Speed", "Low Defect"]
    
    fig = go.Figure()
    for _, row in top_df.iterrows():
        # Normalized 0-100 attributes
        c_eff = (df["UnitCost"].max() - row["UnitCost"]) / (df["UnitCost"].max() - df["UnitCost"].min() + 1e-9) * 100
        lt_spd = (df["LeadTime"].max() - row["LeadTime"]) / (df["LeadTime"].max() - df["LeadTime"].min() + 1e-9) * 100
        def_spd = (df["DefectRate"].max() - row["DefectRate"]) / (df["DefectRate"].max() - df["DefectRate"].min() + 1e-9) * 100
        
        values = [row["QualityScore"], row["DeliveryReliability"], c_eff, lt_spd, def_spd]
        values.append(values[0]) # close loop
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories + [categories[0]],
            fill="toself",
            name=row["SupplierName"],
            opacity=0.5
        ))
        
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title=f"Multi-Dimensional Benchmark (Top {top_n} Suppliers)",
        height=400,
        margin=dict(l=40, r=40, t=40, b=40),
        template="plotly_white"
    )
    return fig

def allocation_comparison_chart(greedy_df: pd.DataFrame, lp_df: pd.DataFrame):
    """Side-by-side bar chart comparing Greedy vs LP Constrained Allocation."""
    g_summary = greedy_df[["SupplierName", "AllocatedQuantity", "Method"]].copy()
    lp_summary = lp_df[["SupplierName", "AllocatedQuantity", "Method"]].copy()
    combined = pd.concat([g_summary, lp_summary], ignore_index=True)
    
    fig = px.bar(
        combined,
        x="SupplierName",
        y="AllocatedQuantity",
        color="Method",
        barmode="group",
        title="Order Allocation Comparison: Greedy Heuristic vs. LP Constrained Solver",
        labels={"AllocatedQuantity": "Allocated Units", "SupplierName": "Supplier"},
        color_discrete_map={
            "Greedy Heuristic": "#9CA3AF",
            "Constrained LP Optimization": "#2563EB"
        }
    )
    fig.update_layout(template="plotly_white", height=380, margin=dict(l=20, r=20, t=40, b=20))
    return fig
