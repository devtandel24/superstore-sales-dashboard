-- Analysis queries for the synthetic superstore rebuild.
-- Each query is also executed by src/run_pipeline.py against SQLite.

-- 1. Headline totals
SELECT
    COUNT(*) AS transactions,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct,
    ROUND(AVG(sales), 2) AS average_order_value
FROM fact_sales;

-- 2. Sales and profit by category
SELECT category,
       COUNT(*) AS transactions,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct
FROM fact_sales
GROUP BY category
ORDER BY total_sales DESC;

-- 3. Sales and profit by region
SELECT region,
       COUNT(*) AS transactions,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit
FROM fact_sales
GROUP BY region
ORDER BY total_sales DESC;

-- 4. Monthly sales trend
SELECT substr(order_date, 1, 7) AS order_month,
       COUNT(*) AS transactions,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit
FROM fact_sales
GROUP BY order_month
ORDER BY order_month;

-- 5. Top products by profit
SELECT product_name,
       category,
       SUM(quantity) AS units_sold,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit
FROM fact_sales
GROUP BY product_name, category
ORDER BY total_profit DESC
LIMIT 10;

-- 6. Discount impact
SELECT discount,
       COUNT(*) AS transactions,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct
FROM fact_sales
GROUP BY discount
ORDER BY discount;

-- 7. Segment performance
SELECT segment,
       COUNT(*) AS transactions,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(AVG(sales), 2) AS average_order_value,
       ROUND(SUM(profit), 2) AS total_profit
FROM fact_sales
GROUP BY segment
ORDER BY total_sales DESC;
