USE demandiq;

-- 1. Total sales revenue
SELECT
    ROUND(SUM(sales), 2) AS total_sales
FROM daily_sales;

-- 2. Total sales records
SELECT
    COUNT(*) AS total_records
FROM daily_sales;

-- 3. Average sales per record
SELECT
    ROUND(AVG(sales), 2) AS average_sales
FROM daily_sales;

-- 4. Total stores
SELECT
    COUNT(*) AS total_stores
FROM stores;

-- 5. Total product families
SELECT
    COUNT(*) AS total_product_families
FROM product_families;

-- 6. Sales date range
SELECT
    MIN(sales_date) AS first_sales_date,
    MAX(sales_date) AS last_sales_date
FROM daily_sales;