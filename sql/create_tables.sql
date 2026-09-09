-- ====================================================================
-- B2B PROCUREMENT DATA MODEL
-- ====================================================================

-- 1. Suppliers Master Table
CREATE TABLE IF NOT EXISTS suppliers (
    SupplierID TEXT PRIMARY KEY,
    SupplierName TEXT NOT NULL,
    Category TEXT NOT NULL,
    UnitCost REAL NOT NULL,
    QualityScore REAL NOT NULL,
    DeliveryReliability REAL NOT NULL,
    LeadTime INTEGER NOT NULL,
    Capacity INTEGER NOT NULL,
    DefectRate REAL NOT NULL,
    HistoricalSpend REAL DEFAULT 0,
    ESGScore REAL DEFAULT 75,
    FinancialStabilityScore REAL DEFAULT 80
);

-- 2. Purchase Orders Fact Table
CREATE TABLE IF NOT EXISTS purchase_orders (
    PO_ID TEXT PRIMARY KEY,
    SupplierID TEXT NOT NULL,
    OrderDate DATE NOT NULL,
    DeliveryDate DATE,
    RequestedDeliveryDate DATE NOT NULL,
    QuantityOrdered INTEGER NOT NULL,
    QuantityReceived INTEGER NOT NULL,
    UnitCost REAL NOT NULL,
    TotalSpend REAL NOT NULL,
    DefectQuantity INTEGER DEFAULT 0,
    OnTimeDeliveryStatus TEXT NOT NULL,
    FulfillmentStatus TEXT NOT NULL,
    FOREIGN KEY (SupplierID) REFERENCES suppliers(SupplierID)
);

-- 3. Indexes for analytical queries
CREATE INDEX IF NOT EXISTS idx_po_supplier ON purchase_orders(SupplierID);
CREATE INDEX IF NOT EXISTS idx_po_orderdate ON purchase_orders(OrderDate);
CREATE INDEX IF NOT EXISTS idx_suppliers_category ON suppliers(Category);
