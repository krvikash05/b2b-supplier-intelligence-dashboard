import os
import sqlite3
import pandas as pd
import numpy as np
from scipy.optimize import linprog

def allocate_orders_greedy(
    df: pd.DataFrame, 
    required_quantity: int
) -> pd.DataFrame:
    """
    Greedy allocation benchmark: sorts by SupplierScore and allocates up to capacity.
    """
    remaining = required_quantity
    allocation = []

    sorted_df = df.sort_values(by="SupplierScore", ascending=False)
    for _, row in sorted_df.iterrows():
        if remaining <= 0:
            break
        allocated = min(row["Capacity"], remaining)
        if allocated > 0:
            allocation.append({
                "SupplierID": row["SupplierID"],
                "SupplierName": row["SupplierName"],
                "Category": row["Category"],
                "AllocatedQuantity": allocated,
                "UnitCost": row["UnitCost"],
                "TotalCost": allocated * row["UnitCost"],
                "QualityScore": row["QualityScore"],
                "Capacity": row["Capacity"],
                "AllocationSharePct": round(100.0 * allocated / required_quantity, 2),
                "Method": "Greedy Heuristic"
            })
            remaining -= allocated

    return pd.DataFrame(allocation)

def allocate_orders_lp(
    df: pd.DataFrame,
    required_quantity: int,
    min_avg_quality: float = 92.0,
    max_single_supplier_share: float = 0.45
) -> pd.DataFrame:
    """
    Mathematical Constrained Optimization using Linear Programming (SciPy linprog):
    Minimize:
        Total Cost = sum(c_i * x_i)
    Subject to:
        1. Exact Demand: sum(x_i) = required_quantity
        2. Capacity Bounds: 0 <= x_i <= Capacity_i
        3. Risk Concentration Limit: x_i <= max_share * required_quantity
        4. Weighted Average Quality: sum(q_i * x_i) >= min_avg_quality * required_quantity
    """
    n = len(df)
    if n == 0:
        return pd.DataFrame()

    costs = df["UnitCost"].values
    capacities = df["Capacity"].values
    qualities = df["QualityScore"].values

    # Objective: Minimize cost vector c^T * x
    c = costs

    # Equality constraint: sum(x_i) = required_quantity
    A_eq = np.ones((1, n))
    b_eq = np.array([required_quantity])

    # Inequality constraints (A_ub * x <= b_ub)
    # Quality constraint: -sum(q_i * x_i) <= -min_avg_quality * required_quantity
    A_ub = [-qualities]
    b_ub = [-min_avg_quality * required_quantity]

    # Variable bounds: 0 <= x_i <= min(Capacity_i, max_single_supplier_share * required_quantity)
    max_allowed_qty = max_single_supplier_share * required_quantity
    bounds = [(0, min(cap, max_allowed_qty)) for cap in capacities]

    # Check feasibility: is total capped capacity >= required_quantity?
    total_effective_capacity = sum(b[1] for b in bounds)
    if total_effective_capacity < required_quantity:
        # Fallback to capacity bounds if concentration cap is too tight
        bounds = [(0, cap) for cap in capacities]

    res = linprog(
        c,
        A_ub=A_ub,
        b_ub=b_ub,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs"
    )

    if not res.success:
        # If strict quality constraint is infeasible, solve without quality constraint
        res = linprog(
            c,
            A_eq=A_eq,
            b_eq=b_eq,
            bounds=bounds,
            method="highs"
        )

    if not res.success:
        # Fallback to greedy if solver cannot find feasible point
        return allocate_orders_greedy(df, required_quantity)

    allocation = []
    for i, qty in enumerate(res.x):
        alloc_qty = int(round(qty))
        if alloc_qty > 0:
            row = df.iloc[i]
            allocation.append({
                "SupplierID": row["SupplierID"],
                "SupplierName": row["SupplierName"],
                "Category": row["Category"],
                "AllocatedQuantity": alloc_qty,
                "UnitCost": row["UnitCost"],
                "TotalCost": alloc_qty * row["UnitCost"],
                "QualityScore": row["QualityScore"],
                "Capacity": row["Capacity"],
                "AllocationSharePct": round(100.0 * alloc_qty / required_quantity, 2),
                "Method": "Constrained LP Optimization"
            })

    res_df = pd.DataFrame(allocation)
    return res_df

if __name__ == "__main__":
    from supplier_scoring import score_suppliers
    
    ranked_suppliers = score_suppliers()
    demand = 1500

    print(f"\n================ ORDER ALLOCATION BENCHMARK (Demand = {demand} units) ================\n")
    
    # 1. Greedy
    greedy_plan = allocate_orders_greedy(ranked_suppliers, demand)
    greedy_cost = greedy_plan["TotalCost"].sum()
    greedy_qty = greedy_plan["AllocatedQuantity"].sum()
    greedy_qual = (greedy_plan["AllocatedQuantity"] * greedy_plan["QualityScore"]).sum() / greedy_qty

    # 2. LP Optimization
    lp_plan = allocate_orders_lp(ranked_suppliers, demand, min_avg_quality=92.0, max_single_supplier_share=0.40)
    lp_cost = lp_plan["TotalCost"].sum()
    lp_qty = lp_plan["AllocatedQuantity"].sum()
    lp_qual = (lp_plan["AllocatedQuantity"] * lp_plan["QualityScore"]).sum() / lp_qty

    print("--- 1. GREEDY HEURISTIC ALLOCATION ---")
    print(greedy_plan[["SupplierName", "AllocatedQuantity", "UnitCost", "TotalCost", "AllocationSharePct"]].to_string(index=False))
    print(f"Total Cost: ₹{greedy_cost:,.2f} | Weighted Quality: {greedy_qual:.2f}\n")

    print("--- 2. CONSTRAINED LP OPTIMAL ALLOCATION ---")
    print(lp_plan[["SupplierName", "AllocatedQuantity", "UnitCost", "TotalCost", "AllocationSharePct"]].to_string(index=False))
    print(f"Total Cost: ₹{lp_cost:,.2f} | Weighted Quality: {lp_qual:.2f}\n")

    cost_diff = greedy_cost - lp_cost
    print(f" Cost Savings via Linear Programming: ₹{cost_diff:,.2f} ({(cost_diff/greedy_cost)*100:.2f}%)")
