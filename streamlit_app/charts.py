import plotly.express as px
import plotly.graph_objects as go


# =====================================================
# Supplier Score Bar Chart
# =====================================================

def supplier_score_chart(df):

    fig = px.bar(
        df.sort_values("SupplierScore"),
        x="SupplierScore",
        y="SupplierName",
        orientation="h",
        text="SupplierScore",
        title="Supplier Score Ranking"
    )

    fig.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside"
    )

    fig.update_layout(
        height=450,
        xaxis_title="Supplier Score",
        yaxis_title="Supplier",
        showlegend=False
    )

    return fig


# =====================================================
# Procurement Allocation Pie Chart
# =====================================================

def allocation_chart(allocation_df):

    fig = px.pie(
        allocation_df,
        names="Supplier",
        values="Allocated Quantity",
        title="Procurement Allocation"
    )

    fig.update_traces(
        textinfo="percent+label"
    )

    return fig


# =====================================================
# Cost vs Quality Scatter
# =====================================================

def cost_quality_chart(df):

    fig = px.scatter(

        df,

        x="UnitCost",

        y="QualityScore",

        color="SupplierScore",

        size="Capacity",

        hover_name="SupplierName",

        title="Cost vs Quality",

        size_max=30

    )

    fig.update_layout(

        height=500,

        xaxis_title="Unit Cost (₹)",

        yaxis_title="Quality Score"

    )

    return fig


# =====================================================
# Delivery vs Lead Time
# =====================================================

def delivery_chart(df):

    fig = px.scatter(

        df,

        x="LeadTime",

        y="DeliveryReliability",

        color="SupplierScore",

        size="Capacity",

        hover_name="SupplierName",

        title="Delivery Reliability vs Lead Time",

        size_max=30

    )

    fig.update_layout(

        height=500,

        xaxis_title="Lead Time (Days)",

        yaxis_title="Delivery Reliability (%)"

    )

    return fig


# =====================================================
# Supplier Capacity Chart
# =====================================================

def capacity_chart(df):

    fig = px.bar(

        df.sort_values("Capacity"),

        x="Capacity",

        y="SupplierName",

        orientation="h",

        title="Supplier Capacity"

    )

    fig.update_layout(

        height=450,

        xaxis_title="Capacity",

        yaxis_title="Supplier"

    )

    return fig