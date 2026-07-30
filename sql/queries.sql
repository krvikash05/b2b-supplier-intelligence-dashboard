-- View all suppliers
SELECT * FROM suppliers;

-- Average cost
SELECT AVG(UnitCost) AS AverageCost
FROM suppliers;

-- Average quality
SELECT AVG(QualityScore) AS AverageQuality
FROM suppliers;

-- Average lead time
SELECT AVG(LeadTime) AS AverageLeadTime
FROM suppliers;

-- Top 5 highest quality suppliers
SELECT SupplierName,
       QualityScore
FROM suppliers
ORDER BY QualityScore DESC
LIMIT 5;

-- Lowest cost suppliers
SELECT SupplierName,
       UnitCost
FROM suppliers
ORDER BY UnitCost ASC;