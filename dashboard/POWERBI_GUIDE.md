# Power BI Procurement Dashboard Implementation Guide

This guide documents the data model, relationships, DAX measure formulas, and visual specifications for the **Power BI Supplier Performance & Spend Dashboard**.

---

## 1. Data Model (Star Schema)

The dashboard uses a clean **Star Schema** with 1 fact table and 1 dimension table:

```
+------------------------------------+             +------------------------------------+
|          dim_suppliers             |             |        fact_purchase_orders        |
+------------------------------------+             +------------------------------------+
| SupplierID (PK)                    | <--- 1:N -- | PO_ID (PK)                         |
| SupplierName                       |             | SupplierID (FK)                    |
| Category                           |             | OrderDate                          |
| UnitCost                           |             | DeliveryDate                       |
| QualityScore                       |             | RequestedDeliveryDate              |
| DeliveryReliability                |             | QuantityOrdered                    |
| LeadTime                           |             | QuantityReceived                   |
| Capacity                           |             | UnitCost                           |
| DefectRate                         |             | TotalSpend                         |
| SupplierScore                      |             | DefectQuantity                     |
| SupplierTier (ML Cluster)          |             | OnTimeDeliveryStatus               |
| RiskCategory                       |             | FulfillmentStatus                  |
+------------------------------------+             +------------------------------------+
```

### Relationship:
- `dim_suppliers[SupplierID]` (1) to `fact_purchase_orders[SupplierID]` (Many)
- Cardinality: **One-to-Many**
- Cross-filter direction: **Single**

---

## 2. DAX Formula Library

Create these DAX measures inside a dedicated `_Measures` table in Power BI:

### **KPI 1: Total Procurement Spend**
```dax
Total Spend = SUM(fact_purchase_orders[TotalSpend])
```

### **KPI 2: Total Units Received**
```dax
Total Units Received = SUM(fact_purchase_orders[QuantityReceived])
```

### **KPI 3: On-Time Delivery Rate (OTIF %)**
```dax
OTIF Rate % = 
DIVIDE(
    CALCULATE(COUNTROWS(fact_purchase_orders), fact_purchase_orders[OnTimeDeliveryStatus] = "On-Time"),
    COUNTROWS(fact_purchase_orders),
    0
) * 100
```

### **KPI 4: Order Fulfillment Rate %**
```dax
Fulfillment Rate % = 
DIVIDE(
    SUM(fact_purchase_orders[QuantityReceived]),
    SUM(fact_purchase_orders[QuantityOrdered]),
    0
) * 100
```

### **KPI 5: Defect Rate %**
```dax
Actual Defect Rate % = 
DIVIDE(
    SUM(fact_purchase_orders[DefectQuantity]),
    SUM(fact_purchase_orders[QuantityReceived]),
    0
) * 100
```

### **KPI 6: Defect Parts Per Million (PPM)**
```dax
Defect PPM = 
DIVIDE(
    SUM(fact_purchase_orders[DefectQuantity]),
    SUM(fact_purchase_orders[QuantityReceived]),
    0
) * 1000000
```

### **KPI 7: Supplier Spend Concentration % (Market Share)**
```dax
Spend Concentration % = 
DIVIDE(
    [Total Spend],
    CALCULATE([Total Spend], ALL(dim_suppliers)),
    0
) * 100
```

### **KPI 8: Cumulative Spend (Pareto 80/20)**
```dax
Cumulative Spend % = 
VAR CurrentSpend = [Total Spend]
VAR CumulativeSpend = 
    CALCULATE(
        [Total Spend],
        FILTER(
            ALL(dim_suppliers),
            [Total Spend] >= CurrentSpend
        )
    )
RETURN
DIVIDE(CumulativeSpend, CALCULATE([Total Spend], ALL(dim_suppliers)), 0) * 100
```

---

## 3. Recommended Dashboard Page Layout

### **Page 1: Executive Sourcing Overview**
- **Top Row (KPI Cards)**: Total Spend (`₹726K`), Active Suppliers (`20`), OTIF Rate (`76.7%`), Fulfillment Rate (`99.1%`), Average Defect Rate (`1.6%`).
- **Visual 1 (Donut Chart)**: Spend by Category (`Category`, `[Total Spend]`).
- **Visual 2 (Bar Chart)**: Top 10 Suppliers by Spend (`SupplierName`, `[Total Spend]`).
- **Visual 3 (Scatter Plot)**: Quality vs. Cost Matrix (`UnitCost` on X, `QualityScore` on Y, colored by `SupplierTier`).

### **Page 2: Vendor Risk & Machine Learning Segmentation**
- **Slicers**: `SupplierTier` (Strategic Partners, Cost-Efficient, Conditional, High Risk), `Category`.
- **Visual 1 (Clustered Column Chart)**: On-Time Delivery % by Supplier.
- **Visual 2 (Matrix Table)**: Scorecard showing `SupplierName`, `SupplierTier`, `RiskCategory`, `QualityScore`, `OTIF Rate %`, `Defect PPM`, `Total Spend`.
- **Visual 3 (Pareto Chart)**: Cumulative Spend % line over Total Spend bars to highlight the 80/20 core suppliers.
