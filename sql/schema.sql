-- Star-schema style model for the December 2026 rebuild.
-- The local rebuild loads one synthetic fact table into SQLite. In Power BI,
-- dim_date, dim_product, and dim_geography would be separate dimension
-- tables related to fact_sales.

CREATE TABLE IF NOT EXISTS fact_sales (
    order_id TEXT PRIMARY KEY,
    order_date TEXT NOT NULL,
    ship_date TEXT,
    ship_mode TEXT,
    segment TEXT,
    region TEXT,
    state TEXT,
    city TEXT,
    category TEXT,
    sub_category TEXT,
    product_name TEXT,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price >= 0),
    discount REAL NOT NULL CHECK (discount >= 0 AND discount < 1),
    sales REAL NOT NULL,
    profit REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_order_date ON fact_sales(order_date);
CREATE INDEX IF NOT EXISTS idx_fact_sales_category ON fact_sales(category);
CREATE INDEX IF NOT EXISTS idx_fact_sales_region ON fact_sales(region);
