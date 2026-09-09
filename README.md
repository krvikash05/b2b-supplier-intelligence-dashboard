# 📦 B2B Supplier Intelligence & Procurement Optimization System

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57.svg)](https://www.sqlite.org/)
[![Scikit-Learn](https://img.shields.io/badge/Machine%20Learning-Scikit--Learn-F7931E.svg)](https://scikit-learn.org/)
[![SciPy](https://img.shields.io/badge/Optimization-SciPy%20LP-8CAAE6.svg)](https://scipy.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![Power BI](https://img.shields.io/badge/BI-Power%20BI-F2C811.svg)](https://powerbi.microsoft.com/)

An end-to-end B2B procurement decision-support platform engineered to evaluate vendor performance, segment supplier risk profiles with machine learning, and optimize purchase order allocations using constrained linear programming.

---

## 🎯 Executive Overview

Modern supply chain and procurement organizations face multi-dimensional tradeoffs between **unit cost**, **quality conformance**, **on-time delivery reliability**, and **vendor concentration risk**. 

This system bridges that gap by combining:
1. **Relational Procurement Data Modeling & SQL KPI Analytics** (OTIF %, Defect PPM, Spend Concentration HHI, Pareto 80/20).
2. **Multi-Criteria Decision Analysis (MCDA)** for dynamic vendor evaluation based on procurement priorities.
3. **Machine Learning (Scikit-Learn K-Means & PCA)** for automated vendor risk tiering and outlier detection.
4. **Constrained Mathematical Optimization (`scipy.optimize.linprog`)** to minimize total procurement spend while strictly satisfying demand, supplier capacity, quality thresholds, and concentration limits.
5. **Interactive Executive Streamlit Dashboard** for simulation, sensitivity analysis, and ERP-ready plan export.
6. **Power BI Star Schema Analytics & DAX Library** for executive KPI monitoring.

---

## 🏗️ Architecture & Data Flow

```
[Raw Procurement Data]
      │
      ├──> data/suppliers.csv (20 Vendor Dimensions)
      └──> data/purchase_orders.csv (30 Transactional Records)
                │
                ▼
      [ETL Pipeline: src/load_data.py]
                │
                ▼
      [SQLite Relational Database: database/procurement.db]
                │
         ┌──────┴────────────────────────────────┐
         ▼                                       ▼
 [SQL Analytics: sql/queries.sql]      [Python Analytics & Modeling]
  • On-Time In-Full (OTIF %)            • Multi-Criteria Scoring (src/supplier_scoring.py)
  • Defect PPM Analysis                 • K-Means ML Clustering (src/supplier_ml.py)
  • Spend Pareto (80/20 Rule)           • LP Constrained Optimization (src/allocation.py)
  • Herfindahl Index (HHI)              • Star Schema Export (src/export_powerbi.py)
                                                 │
                                 ┌───────────────┴───────────────┐
                                 ▼                               ▼
                 [Streamlit Decision Support UI]       [Power BI BI Model]
                 • Interactive Weight Tuning           • dim_suppliers
                 • Radar Multi-Vendor Comparison       • fact_purchase_orders
                 • LP vs. Greedy Savings Delta         • DAX Measure Library
                 • 1-Click CSV Order Export
```

---

## 📐 Mathematical Formulation (Constrained Optimization)

Given a required procurement demand $D$ and a set of qualified suppliers $i \in \{1, \dots, N\}$:

$$\min_{x} \quad Z = \sum_{i=1}^{N} c_i \cdot x_i \quad \text{(Minimize Total Procurement Cost)}$$

**Subject to:**
1. **Demand Satisfaction**:
   $$\sum_{i=1}^{N} x_i = D$$
2. **Supplier Capacity Constraints**:
   $$0 \le x_i \le C_i \quad \forall i$$
3. **Minimum Weighted Average Quality**:
   $$\frac{\sum_{i=1}^{N} q_i \cdot x_i}{D} \ge Q_{\min} \iff -\sum_{i=1}^{N} q_i \cdot x_i \le -Q_{\min} \cdot D$$
4. **Supply Chain Concentration Risk Cap**:
   $$x_i \le \alpha \cdot D \quad \forall i \quad (\text{e.g., } \alpha = 40\% \text{ to avoid single-supplier dependency})$$

### 💡 Result Benchmark (1,500 Units Sourced)
- **Greedy Heuristic Spend**: ₹56,150.00
- **Constrained LP Optimal Spend**: ₹42,900.00
- **Direct Procurement Savings**: **₹13,250.00 (23.6% cost reduction)** while strictly maintaining $\ge 92.0$ average quality and diversified allocation.

---

## 🤖 Machine Learning Supplier Segmentation (Scikit-Learn)

Suppliers are clustered across 5 dimensions: `[UnitCost, QualityScore, DeliveryReliability, LeadTime, DefectRate]`.
- Preprocessing: `StandardScaler`
- Algorithm: `KMeans(n_clusters=4, random_state=42)`
- Latent Space: 2D `PCA` projection for visualization

| Operational Tier | Profile Description | Key Metrics |
| :--- | :--- | :--- |
| **Tier 1: Strategic Partners** | Mission-critical components | Quality >96%, Delivery >98%, Defects <1% |
| **Tier 2: Cost-Efficient Volume** | High-volume standardized parts | Quality ~93.6%, Low Cost (₹41), Delivery >96% |
| **Tier 3: Conditional / Development**| Secondary/backup vendors | Quality ~90.2%, Defect ~2.3%, requires monitoring |
| **Tier 4: High Risk / Watchlist** | Critical audit needed | Quality <89%, Defect >3.0%, Delivery ~90% |

---

## 🚀 Quickstart & Setup

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/krvikash05/b2b-supplier-intelligence-dashboard.git
cd b2b-supplier-intelligence-dashboard
pip install -r requirements.txt
```

### 2. Ingest Data & Initialize SQLite
```bash
python3 src/load_data.py
python3 src/test_database.py
```

### 3. Run Algorithms & BI Export
```bash
python3 src/supplier_scoring.py
python3 src/supplier_ml.py
python3 src/allocation.py
python3 src/export_powerbi.py
```

### 4. Launch Interactive Streamlit Platform
```bash
streamlit run streamlit_app/app.py
```

---

## 📊 Power BI Dashboard Blueprint

See [dashboard/POWERBI_GUIDE.md](dashboard/POWERBI_GUIDE.md) for the complete DAX formula library, Star Schema relationship model, and visual canvas layouts.

---

## 👤 Author
**Vikash Kumar** — [GitHub Profile](https://github.com/krvikash05)
