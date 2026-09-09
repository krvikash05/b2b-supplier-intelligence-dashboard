-- ====================================================================
-- ADVANCED PROCUREMENT ANALYTICAL QUERIES
-- ====================================================================

-- 1. Supplier Performance Scorecard & Summary
SELECT 
    s.SupplierID,
    s.SupplierName,
    s.Category,
    s.UnitCost,
    s.QualityScore,
    s.DeliveryReliability,
    s.DefectRate,
    s.Capacity,
    COUNT(po.PO_ID) AS TotalOrdersPlaced,
    COALESCE(SUM(po.QuantityReceived), 0) AS TotalUnitsSupplied,
    COALESCE(SUM(po.TotalSpend), 0) AS TotalProcurementSpend
FROM suppliers s
LEFT JOIN purchase_orders po ON s.SupplierID = po.SupplierID
GROUP BY s.SupplierID, s.SupplierName, s.Category, s.UnitCost, s.QualityScore, s.DeliveryReliability, s.DefectRate, s.Capacity
ORDER BY TotalProcurementSpend DESC;


-- 2. On-Time In-Full (OTIF) Delivery Reliability & Fulfillment Rate
SELECT 
    s.SupplierID,
    s.SupplierName,
    COUNT(po.PO_ID) AS TotalOrders,
    ROUND(100.0 * SUM(CASE WHEN po.OnTimeDeliveryStatus = 'On-Time' THEN 1 ELSE 0 END) / COUNT(po.PO_ID), 2) AS ActualOnTimeRatePct,
    ROUND(100.0 * SUM(po.QuantityReceived) / SUM(po.QuantityOrdered), 2) AS FulfillmentRatePct,
    ROUND(100.0 * SUM(po.DefectQuantity) / SUM(po.QuantityReceived), 2) AS ActualDefectRatePct
FROM suppliers s
JOIN purchase_orders po ON s.SupplierID = po.SupplierID
GROUP BY s.SupplierID, s.SupplierName
ORDER BY ActualOnTimeRatePct DESC, FulfillmentRatePct DESC;


-- 3. Spend Concentration & Pareto Analysis (80/20 Rule)
WITH SupplierSpend AS (
    SELECT 
        s.SupplierID,
        s.SupplierName,
        s.Category,
        SUM(po.TotalSpend) AS TotalSpend
    FROM suppliers s
    JOIN purchase_orders po ON s.SupplierID = po.SupplierID
    GROUP BY s.SupplierID, s.SupplierName, s.Category
),
SpendWithRunningTotal AS (
    SELECT 
        SupplierID,
        SupplierName,
        Category,
        TotalSpend,
        SUM(TotalSpend) OVER (ORDER BY TotalSpend DESC) AS RunningSpendTotal,
        SUM(TotalSpend) OVER () AS OverallTotalSpend
    FROM SupplierSpend
)
SELECT 
    SupplierID,
    SupplierName,
    Category,
    TotalSpend,
    ROUND(100.0 * TotalSpend / OverallTotalSpend, 2) AS SpendSharePct,
    ROUND(100.0 * RunningSpendTotal / OverallTotalSpend, 2) AS CumulativeSpendPct,
    CASE 
        WHEN (100.0 * RunningSpendTotal / OverallTotalSpend) <= 80.0 THEN 'Top 80% (Core Spend)'
        ELSE 'Tail Spend (20%)'
    END AS SpendTier
FROM SpendWithRunningTotal
ORDER BY TotalSpend DESC;


-- 4. Herfindahl-Hirschman Index (HHI) for Supplier Concentration Risk
-- (HHI < 1500 = Competitive/Diversified, 1500-2500 = Moderately Concentrated, > 2500 = Highly Concentrated Risk)
WITH SpendShares AS (
    SELECT 
        s.SupplierID,
        100.0 * SUM(po.TotalSpend) / (SELECT SUM(TotalSpend) FROM purchase_orders) AS MarketSharePct
    FROM suppliers s
    JOIN purchase_orders po ON s.SupplierID = po.SupplierID
    GROUP BY s.SupplierID
)
SELECT 
    ROUND(SUM(MarketSharePct * MarketSharePct), 2) AS HHI_Concentration_Score,
    CASE 
        WHEN SUM(MarketSharePct * MarketSharePct) < 1500 THEN 'Low Concentration (Well Diversified Supply Base)'
        WHEN SUM(MarketSharePct * MarketSharePct) BETWEEN 1500 AND 2500 THEN 'Moderate Concentration (Monitor Key Vendors)'
        ELSE 'High Concentration Risk (Vulnerable to Supply Shocks)'
    END AS RiskEvaluation
FROM SpendShares;


-- 5. Defect Parts Per Million (PPM) Analysis
SELECT 
    s.Category,
    s.SupplierName,
    SUM(po.QuantityReceived) AS TotalReceived,
    SUM(po.DefectQuantity) AS TotalDefects,
    ROUND((CAST(SUM(po.DefectQuantity) AS REAL) / SUM(po.QuantityReceived)) * 1000000, 0) AS DefectPPM
FROM suppliers s
JOIN purchase_orders po ON s.SupplierID = po.SupplierID
GROUP BY s.Category, s.SupplierName
ORDER BY DefectPPM ASC;
