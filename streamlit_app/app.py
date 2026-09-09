import os
import sys
import sqlite3
import pandas as pd
import numpy as np
import streamlit as st

# Add src to sys.path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from supplier_scoring import score_suppliers
from supplier_ml import segment_suppliers
from allocation import allocate_orders_greedy, allocate_orders_lp
from styles import load_css
from charts import (
    supplier_score_chart,
    cost_quality_chart,
    cluster_scatter_chart,
    radar_comparison_chart,
    allocation_comparison_chart
)

st.set_page_config(
    page_title="B2B Supplier Intelligence & Procurement Optimization",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_css()

# -------------------------------------------------
# Header
# -------------------------------------------------
st.markdown(
    """
    # 📦 B2B Supplier Intelligence & Procurement Optimization Platform
    **End-to-End Decision-Support System | Multi-Criteria Scoring | Constrained Optimization | Machine Learning**
    """
)
st.caption("Developed with Python, SQL, Scikit-Learn, SciPy Optimization, Pandas, Plotly & Streamlit")
st.divider()

# -------------------------------------------------
# Database Load & Master KPIs
# -------------------------------------------------
@st.cache_data
def get_procurement_data():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "database", "procurement.db")
    conn = sqlite3.connect(db_path)
    suppliers = pd.read_sql("SELECT * FROM suppliers", conn)
    pos = pd.read_sql("SELECT * FROM purchase_orders", conn)
    conn.close()
    return suppliers, pos

suppliers_df, pos_df = get_procurement_data()

# Master KPI Row
otif_rate = 100.0 * (pos_df["OnTimeDeliveryStatus"] == "On-Time").sum() / len(pos_df)
fulfillment_rate = 100.0 * pos_df["QuantityReceived"].sum() / pos_df["QuantityOrdered"].sum()
total_spend = pos_df["TotalSpend"].sum()
avg_unit_cost = suppliers_df["UnitCost"].mean()

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("🏭 Total Active Suppliers", len(suppliers_df))
m2.metric("💰 Total Procurement Spend", f"₹{total_spend:,.0f}")
m3.metric("🚚 On-Time Delivery (OTIF)", f"{otif_rate:.1f}%")
m4.metric("📦 Fulfillment Rate", f"{fulfillment_rate:.1f}%")
m5.metric("💲 Avg Unit Cost", f"₹{avg_unit_cost:.2f}")

st.divider()

# -------------------------------------------------
# Sidebar: Sourcing Parameters & Constraints
# -------------------------------------------------
st.sidebar.title("📋 Sourcing Parameters")

required_demand = st.sidebar.number_input(
    "Demand Quantity (Units)",
    min_value=100,
    max_value=10000,
    value=1500,
    step=100,
    help="Total volume required across qualified suppliers."
)

category_filter = st.sidebar.multiselect(
    "Filter Categories",
    options=suppliers_df["Category"].unique().tolist(),
    default=suppliers_df["Category"].unique().tolist()
)

st.sidebar.divider()
st.sidebar.subheader("⚖️ Priority Weighting")

w_cost = st.sidebar.slider("Cost Competitiveness", 0, 100, 35)
w_qual = st.sidebar.slider("Quality Standard", 0, 100, 30)
w_del = st.sidebar.slider("Delivery Reliability", 0, 100, 20)
w_lead = st.sidebar.slider("Lead Time Speed", 0, 100, 10)
w_def = st.sidebar.slider("Low Defect Tolerance", 0, 100, 5)

st.sidebar.divider()
st.sidebar.subheader("🛡️ Risk & Optimization Bounds")

min_quality_constraint = st.sidebar.slider(
    "Minimum Avg Quality Required",
    80.0, 98.0, 92.0, 0.5,
    help="LP solver constraint: weighted average quality must meet or exceed this."
)

max_vendor_share = st.sidebar.slider(
    "Max Single-Vendor Allocation Cap (%)",
    20, 80, 40, 5,
    help="Risk concentration constraint: limits dependency on any single supplier."
) / 100.0

# -------------------------------------------------
# Calculate Scores & ML Clusters
# -------------------------------------------------
filtered_suppliers = suppliers_df[suppliers_df["Category"].isin(category_filter)].copy()
if filtered_suppliers.empty:
    st.error("No suppliers match the selected category filters.")
    st.stop()

scored_df = score_suppliers(w_cost, w_qual, w_del, w_lead, w_def)
scored_df = scored_df[scored_df["Category"].isin(category_filter)].copy()

ml_df = segment_suppliers()
merged_df = scored_df.merge(
    ml_df[["SupplierID", "SupplierTier", "RiskCategory", "PCA_1", "PCA_2"]],
    on="SupplierID",
    how="left"
)

# -------------------------------------------------
# Main Dashboard Tabs
# -------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏆 Supplier Ranking",
    "⚙️ Constrained Order Allocation",
    "🤖 ML Risk Segmentation",
    "📈 Advanced SQL Analytics",
    "📥 Export Procurement Plan"
])

# -------------------------------------------------
# TAB 1: SUPPLIER RANKING & RADAR BENCHMARK
# -------------------------------------------------
with tab1:
    st.subheader("Multi-Criteria Supplier Evaluation Scorecard")
    st.markdown("Suppliers ranked using dynamic multi-criteria decision weights. Adjust weights in the sidebar to re-calculate ranks in real time.")
    
    col_t1_left, col_t1_right = st.columns([3, 2])
    with col_t1_left:
        st.plotly_chart(supplier_score_chart(merged_df), use_container_width=True)
    with col_t1_right:
        st.plotly_chart(radar_comparison_chart(merged_df, top_n=4), use_container_width=True)

    # Top recommended supplier callout
    top_vendor = merged_df.iloc[0]
    st.info(
        f"**#1 Ranked Supplier:** **{top_vendor['SupplierName']}** ({top_vendor['Category']}) | "
        f"Composite Score: **{top_vendor['SupplierScore']:.3f}** | "
        f"Unit Cost: **₹{top_vendor['UnitCost']}** | "
        f"Quality: **{top_vendor['QualityScore']}** | "
        f"Lead Time: **{top_vendor['LeadTime']} days** | "
        f"Classification: **{top_vendor['SupplierTier']}**"
    )

    # Styled Table
    display_cols = [
        "Rank", "SupplierName", "Category", "SupplierScore", "SupplierTier", 
        "UnitCost", "QualityScore", "DeliveryReliability", "LeadTime", "DefectRate", "Capacity"
    ]
    renamed_cols = {
        "SupplierName": "Supplier", "SupplierScore": "Score", "SupplierTier": "Tier",
        "UnitCost": "Cost (₹)", "QualityScore": "Quality", "DeliveryReliability": "Delivery (%)",
        "LeadTime": "Lead Time (d)", "DefectRate": "Defect (%)"
    }
    table_df = merged_df[display_cols].rename(columns=renamed_cols).copy()
    table_df["Score"] = table_df["Score"].round(3)
    
    st.dataframe(table_df, use_container_width=True, hide_index=True)

# -------------------------------------------------
# TAB 2: CONSTRAINED LP OPTIMIZATION VS GREEDY
# -------------------------------------------------
with tab2:
    st.subheader("Order Allocation: Constrained Linear Programming vs. Greedy Heuristic")
    st.markdown(
        """
        Compare the standard sequential **Greedy Heuristic** against the **SciPy Linear Programming Solver**.
        The LP solver minimizes total spend subject to exact demand, vendor capacity, minimum weighted quality, and risk concentration caps.
        """
    )
    
    # Compute allocations
    greedy_plan = allocate_orders_greedy(merged_df, required_demand)
    lp_plan = allocate_orders_lp(
        merged_df, 
        required_demand, 
        min_avg_quality=min_quality_constraint,
        max_single_supplier_share=max_vendor_share
    )

    g_cost = greedy_plan["TotalCost"].sum() if not greedy_plan.empty else 0
    lp_cost = lp_plan["TotalCost"].sum() if not lp_plan.empty else 0
    cost_delta = g_cost - lp_cost
    pct_savings = (cost_delta / g_cost * 100) if g_cost > 0 else 0

    g_qual = (greedy_plan["AllocatedQuantity"] * greedy_plan["QualityScore"]).sum() / greedy_plan["AllocatedQuantity"].sum() if not greedy_plan.empty else 0
    lp_qual = (lp_plan["AllocatedQuantity"] * lp_plan["QualityScore"]).sum() / lp_plan["AllocatedQuantity"].sum() if not lp_plan.empty else 0

    # Summary metric cards
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Greedy Total Spend", f"₹{g_cost:,.0f}", help="Cost using rank-based sequential greedy fill.")
    c2.metric("LP Optimal Total Spend", f"₹{lp_cost:,.0f}", delta=f"-₹{cost_delta:,.0f} ({pct_savings:.1f}%)", delta_color="inverse")
    c3.metric("LP Weighted Quality", f"{lp_qual:.2f}", delta=f"Min Target: {min_quality_constraint:.1f}")
    c4.metric("Suppliers Utilized (LP)", len(lp_plan))

    st.plotly_chart(allocation_comparison_chart(greedy_plan, lp_plan), use_container_width=True)

    col_alloc1, col_alloc2 = st.columns(2)
    with col_alloc1:
        st.markdown("**Greedy Allocation Details**")
        st.dataframe(
            greedy_plan[["SupplierName", "AllocatedQuantity", "UnitCost", "TotalCost", "AllocationSharePct"]].rename(
                columns={"AllocatedQuantity": "Units", "UnitCost": "Unit (₹)", "TotalCost": "Total (₹)", "AllocationSharePct": "Share %"}
            ),
            use_container_width=True, hide_index=True
        )
    with col_alloc2:
        st.markdown("**Optimal LP Allocation Details (Recommended)**")
        st.dataframe(
            lp_plan[["SupplierName", "AllocatedQuantity", "UnitCost", "TotalCost", "AllocationSharePct"]].rename(
                columns={"AllocatedQuantity": "Units", "UnitCost": "Unit (₹)", "TotalCost": "Total (₹)", "AllocationSharePct": "Share %"}
            ),
            use_container_width=True, hide_index=True
        )

# -------------------------------------------------
# TAB 3: MACHINE LEARNING RISK SEGMENTATION
# -------------------------------------------------
with tab3:
    st.subheader("Machine Learning: Scikit-Learn Supplier Clustering (K-Means & PCA)")
    st.markdown(
        """
        Suppliers are segmented into **4 Strategic Operational Tiers** using **K-Means clustering** 
        on multidimensional performance vectors (Quality, Reliability, Defect Rate, Cost, and Lead Time).
        Dimensionality is projected onto a 2D plane using Principal Component Analysis (PCA).
        """
    )
    
    col_ml_chart, col_ml_summary = st.columns([3, 2])
    with col_ml_chart:
        st.plotly_chart(cluster_scatter_chart(merged_df), use_container_width=True)
    with col_ml_summary:
        st.markdown("### Cluster Archetypes")
        tier_counts = merged_df["SupplierTier"].value_counts()
        for tier_name, count in tier_counts.items():
            st.markdown(f"**{tier_name}**: `{count} Suppliers`")
        
        st.divider()
        st.markdown(
            """
            - **Tier 1 (Strategic)**: Core long-term partnerships with near-zero defect rates.
            - **Tier 2 (Cost-Efficient)**: Volume workhorses offering competitive economies of scale.
            - **Tier 3 (Conditional)**: Secondary vendors requiring active supplier-development programs.
            - **Tier 4 (High Risk)**: Watchlist suppliers showing quality dips or delivery delays.
            """
        )

# -------------------------------------------------
# TAB 4: ADVANCED SQL ANALYTICS
# -------------------------------------------------
with tab4:
    st.subheader("SQL Analytical Queries & Supply Chain Risk Metrics")
    st.markdown("Real-time queries executing directly against SQLite procurement database.")

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "database", "procurement.db")
    conn = sqlite3.connect(db_path)

    # 1. HHI Concentration
    hhi_query = """
    WITH SpendShares AS (
        SELECT s.SupplierID, 100.0 * SUM(po.TotalSpend) / (SELECT SUM(TotalSpend) FROM purchase_orders) AS MarketSharePct
        FROM suppliers s JOIN purchase_orders po ON s.SupplierID = po.SupplierID
        GROUP BY s.SupplierID
    )
    SELECT ROUND(SUM(MarketSharePct * MarketSharePct), 2) AS HHI_Score FROM SpendShares;
    """
    hhi_val = pd.read_sql(hhi_query, conn)["HHI_Score"].iloc[0]

    # 2. Pareto Analysis
    pareto_query = """
    WITH SupplierSpend AS (
        SELECT s.SupplierName, s.Category, SUM(po.TotalSpend) AS TotalSpend
        FROM suppliers s JOIN purchase_orders po ON s.SupplierID = po.SupplierID
        GROUP BY s.SupplierID, s.SupplierName, s.Category
    ),
    SpendRunning AS (
        SELECT SupplierName, Category, TotalSpend,
               SUM(TotalSpend) OVER (ORDER BY TotalSpend DESC) AS RunningSpendTotal,
               SUM(TotalSpend) OVER () AS OverallTotalSpend
        FROM SupplierSpend
    )
    SELECT SupplierName, Category, TotalSpend,
           ROUND(100.0 * TotalSpend / OverallTotalSpend, 2) AS SpendSharePct,
           ROUND(100.0 * RunningSpendTotal / OverallTotalSpend, 2) AS CumulativeSpendPct,
           CASE WHEN (100.0 * RunningSpendTotal / OverallTotalSpend) <= 80.0 THEN 'Core 80%' ELSE 'Tail 20%' END AS SpendCategory
    FROM SpendRunning ORDER BY TotalSpend DESC;
    """
    pareto_df = pd.read_sql(pareto_query, conn)
    conn.close()

    hhi_col1, hhi_col2 = st.columns([1, 2])
    with hhi_col1:
        st.metric("Herfindahl-Hirschman Index (HHI)", f"{hhi_val:.0f}")
        if hhi_val < 1500:
            st.success("✅ Competitive & Diversified Supply Base (Low Concentration Risk)")
        elif hhi_val <= 2500:
            st.warning("⚠️ Moderately Concentrated Supply Base")
        else:
            st.error("🚨 Highly Concentrated Supply Chain (Vulnerable to Shocks)")

    with hhi_col2:
        st.markdown("**Pareto Cumulative Spend Breakdown (80/20 Rule)**")
        st.dataframe(pareto_df.head(8), use_container_width=True, hide_index=True)

# -------------------------------------------------
# TAB 5: EXPORT PROCUREMENT PLAN
# -------------------------------------------------
with tab5:
    st.subheader("Procurement Allocation Plan & ERP Export")
    st.markdown("Download the optimized purchase allocation plan for procurement execution or ERP loading.")

    st.dataframe(lp_plan, use_container_width=True, hide_index=True)

    csv_data = lp_plan.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Optimal Purchase Plan (CSV)",
        data=csv_data,
        file_name="optimal_procurement_plan.csv",
        mime="text/csv",
        use_container_width=True
    )
