-- SQL analysis queries for the synthetic sales dataset (SQLite).
-- The sales table is created by analysis.py from data/sales.csv.

-- 1. Headline KPIs
SELECT
    COUNT(*) AS total_orders,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(revenue), 2) AS avg_order_value
FROM sales;

-- 2. Revenue and orders by category
SELECT
    category,
    COUNT(*) AS orders,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(AVG(revenue), 2) AS avg_order_value
FROM sales
GROUP BY category
ORDER BY revenue DESC;

-- 3. Revenue by region and channel
SELECT
    region,
    channel,
    COUNT(*) AS orders,
    ROUND(SUM(revenue), 2) AS revenue
FROM sales
GROUP BY region, channel
ORDER BY region, revenue DESC;

-- 4. Monthly revenue trend
SELECT
    STRFTIME('%Y-%m', order_date) AS month,
    COUNT(*) AS orders,
    ROUND(SUM(revenue), 2) AS revenue
FROM sales
GROUP BY month
ORDER BY month;

-- 5. Discount analysis: do bigger discounts mean bigger orders?
SELECT
    discount_pct,
    COUNT(*) AS orders,
    ROUND(AVG(quantity), 2) AS avg_quantity,
    ROUND(AVG(revenue), 2) AS avg_revenue
FROM sales
GROUP BY discount_pct
ORDER BY discount_pct;

-- 6. Top 5 highest-value orders
SELECT order_id, order_date, category, region, quantity, revenue
FROM sales
ORDER BY revenue DESC
LIMIT 5;
