USE demandiq;

-- 1. Total sales records
SELECT COUNT(*) AS total_sales_records
FROM daily_sales;

-- 2. Check duplicate IDs
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT source_id) AS unique_records
FROM daily_sales;

-- 3. Check sales date range
SELECT
    MIN(sales_date) AS first_sales_date,
    MAX(sales_date) AS last_sales_date
FROM daily_sales;

-- 4. Check total sales
SELECT
    ROUND(SUM(sales), 2) AS total_sales
FROM daily_sales;

-- 5. Check invalid store references
SELECT COUNT(*) AS invalid_store_records
FROM daily_sales ds
LEFT JOIN stores s
    ON ds.store_nbr = s.store_nbr
WHERE s.store_nbr IS NULL;

-- 6. Check invalid product family references
SELECT COUNT(*) AS invalid_family_records
FROM daily_sales ds
LEFT JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id
WHERE pf.product_family_id IS NULL;