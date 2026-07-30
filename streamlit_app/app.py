import streamlit as st
import sqlite3
import pandas as pd
import numpy as np

# Plotly (used in Part 2)
import plotly.express as px
import plotly.graph_objects as go

from styles import load_css

st.set_page_config(
    page_title="B2B Supplier Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# load_css()

from charts import (
    supplier_score_chart,
    allocation_chart,
    cost_quality_chart,
    delivery_chart,
    capacity_chart
)

# -------------------------------------------------



st.markdown(
    """
# 📦 B2B Supplier Intelligence Dashboard

### Procurement Analytics | Supplier Evaluation | Decision Support
"""
)
st.caption(
    "Supplier Evaluation • Procurement Optimization • Vendor Analytics"
)

st.divider()



@st.cache_data
def load_data():

    conn = sqlite3.connect("database/procurement.db")

    df = pd.read_sql(
        "SELECT * FROM suppliers",
        conn
    )

    conn.close()

    return df

df = load_data()

full_df = df.copy()



k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "🏭 Total Suppliers",
    len(df)
)

k2.metric(
    "⭐ Avg Quality",
    round(df["QualityScore"].mean(),1)
)

k3.metric(
    "🚚 Avg Delivery",
    f"{df['DeliveryReliability'].mean():.1f}%"
)

k4.metric(
    "💰 Avg Unit Cost",
    f"₹{df['UnitCost'].mean():.0f}"
)

st.divider()




st.sidebar.title("📋 Procurement Requirements")

required_quantity = st.sidebar.number_input(

    "Required Quantity",

    min_value=100,

    value=1000,

    step=100

)

st.sidebar.divider()

min_quality = st.sidebar.slider(

    "Minimum Quality",

    80,

    100,

    90

)

max_lead = st.sidebar.slider(

    "Maximum Lead Time",

    2,

    10,

    5

)

st.sidebar.divider()

st.sidebar.subheader("⚖ Supplier Priorities")




cost_weight = st.sidebar.slider(
    "Cost",
    0,
    100,
    40
)

quality_weight = st.sidebar.slider(
    "Quality",
    0,
    100,
    30
)

delivery_weight = st.sidebar.slider(
    "Delivery",
    0,
    100,
    20
)

lead_weight = st.sidebar.slider(
    "Lead Time",
    0,
    100,
    10
)

total = (
    cost_weight
    + quality_weight
    + delivery_weight
    + lead_weight
)

if total == 0:
    st.sidebar.error("Please assign at least one priority weight.")
    st.stop()

cost_weight /= total
quality_weight /= total
delivery_weight /= total
lead_weight /= total


# ============================================================
# SUPPLIER SCORING
# ============================================================

# Lower cost is better
df["CostScore"] = (
    (full_df["UnitCost"].max() - df["UnitCost"])
    /
    (full_df["UnitCost"].max() - full_df["UnitCost"].min())
)

# Higher quality is better
df["QualityScoreNorm"] = (
    (df["QualityScore"] - full_df["QualityScore"].min())
    /
    (full_df["QualityScore"].max() - full_df["QualityScore"].min())
)

# Higher delivery reliability is better
df["DeliveryScore"] = (
    (df["DeliveryReliability"] - full_df["DeliveryReliability"].min())
    /
    (full_df["DeliveryReliability"].max() - full_df["DeliveryReliability"].min())
)

# Lower lead time is better
df["LeadTimeScore"] = (
    (full_df["LeadTime"].max() - df["LeadTime"])
    /
    (full_df["LeadTime"].max() - full_df["LeadTime"].min())
)

# Final weighted supplier score
df["SupplierScore"] = (

    cost_weight * df["CostScore"]

    + quality_weight * df["QualityScoreNorm"]

    + delivery_weight * df["DeliveryScore"]

    + lead_weight * df["LeadTimeScore"]

)

# ============================================================
# FILTER SUPPLIERS
# ============================================================

filtered_df = df[

    (df["QualityScore"] >= min_quality)

    &

    (df["LeadTime"] <= max_lead)

].copy()

filtered_df = filtered_df.sort_values(

    by="SupplierScore",

    ascending=False

)

if filtered_df.empty:

    st.error("No suppliers satisfy the selected requirements.")

    st.stop()

    # ============================================================
# PROCUREMENT ALLOCATION
# ============================================================

remaining = required_quantity

allocation = []

for _, row in filtered_df.iterrows():

    if remaining <= 0:
        break

    allocated = min(row["Capacity"], remaining)

    allocation.append({

        "Supplier": row["SupplierName"],

        "Allocated Quantity": allocated,

        "Unit Cost (₹)": row["UnitCost"],

        "Total Cost (₹)": allocated * row["UnitCost"]

    })

    remaining -= allocated

allocation_df = pd.DataFrame(allocation)

allocated_qty = allocation_df["Allocated Quantity"].sum()

total_cost = allocation_df["Total Cost (₹)"].sum()

average_cost = (
    total_cost / allocated_qty
    if allocated_qty > 0
    else 0
)

st.subheader("📊 Procurement Summary")

s1, s2, s3, s4 = st.columns(4)

s1.metric(

    "Required Quantity",

    required_quantity

)

s2.metric(

    "Allocated",

    allocated_qty

)

s3.metric(

    "Suppliers Used",

    len(allocation_df)

)

s4.metric(

    "Average Unit Cost",

    f"₹{average_cost:.2f}"

)

allocation_percent = (allocated_qty / required_quantity) * 100

st.progress(allocation_percent / 100)

st.caption(
    f"Order Fulfilment: **{allocation_percent:.1f}%**"
)

st.divider()

st.subheader("🏆 Supplier Rankings")

display_df = filtered_df[

    [

        "SupplierName",

        "SupplierScore",

        "UnitCost",

        "QualityScore",

        "DeliveryReliability",

        "LeadTime",

        "Capacity"

    ]

].copy()

display_df.columns = [

    "Supplier",

    "Supplier Score",

    "Unit Cost (₹)",

    "Quality",

    "Delivery (%)",

    "Lead Time",

    "Capacity"

]

display_df["Supplier Score"] = display_df["Supplier Score"].round(3)

best_supplier = filtered_df.iloc[0]

st.info(
    f"""
### 🏆 Recommended Supplier

**{best_supplier['SupplierName']}**

Supplier Score: **{best_supplier['SupplierScore']:.2f}**

Unit Cost: **₹{best_supplier['UnitCost']}**

Quality: **{best_supplier['QualityScore']}**

Lead Time: **{best_supplier['LeadTime']} Days**
"""
)


def score_color(value):

    if value >= 0.75:
        return "background-color:#d4edda;color:black"

    elif value >= 0.55:
        return "background-color:#fff3cd;color:black"

    else:
        return "background-color:#f8d7da;color:black"
    
styled = display_df.style.map(

    score_color,

    subset=["Supplier Score"]

)

st.dataframe(

    styled,

    use_container_width=True,

    hide_index=True

)    

st.subheader("📦 Procurement Plan")

st.dataframe(

    allocation_df,

    use_container_width=True,

    hide_index=True

)
if remaining == 0:

    st.success(

        "Procurement demand successfully fulfilled."

    )

else:

    st.warning(

        f"Only {allocated_qty} units could be allocated."

    )

csv = allocation_df.to_csv(index=False).encode("utf-8")

st.download_button(

    label="📥 Download Procurement Plan",

    data=csv,

    file_name="procurement_plan.csv",

    mime="text/csv"

)

st.divider()

st.header("📊 Analytics Dashboard")

col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        supplier_score_chart(filtered_df),
        use_container_width=True
    )

with col2:
    st.plotly_chart(
        allocation_chart(allocation_df),
        use_container_width=True
    )

col3, col4 = st.columns(2)

with col3:
    st.plotly_chart(
        cost_quality_chart(filtered_df),
        use_container_width=True
    )

with col4:
    st.plotly_chart(
        delivery_chart(filtered_df),
        use_container_width=True
    )

st.plotly_chart(
    capacity_chart(filtered_df),
    use_container_width=True
)