USE demandiq;

SELECT
    pf.family_name,
    ROUND(SUM(ds.sales), 2) AS total_revenue,
    ROUND(AVG(ds.sales), 2) AS average_sales,
    COUNT(*) AS sales_records,
    COUNT(DISTINCT ds.sales_date) AS active_days
FROM daily_sales ds
JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id
GROUP BY
    pf.product_family_id,
    pf.family_name
ORDER BY total_revenue DESC;


USE demandiq;

SELECT
    pf.family_name,
    COUNT(*) AS total_sales_records,
    ROUND(SUM(ds.sales), 2) AS total_revenue
FROM daily_sales ds
JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id
GROUP BY
    pf.family_name
ORDER BY total_sales_records DESC
LIMIT 10;


USE demandiq;

SELECT
    pf.family_name,

    ROUND(SUM(ds.sales), 2) AS total_revenue,

    ROUND(AVG(ds.sales), 2) AS average_sales,

    COUNT(*) AS total_records,

    SUM(CASE
        WHEN ds.sales > 0 THEN 1
        ELSE 0
    END) AS active_sales_records,

    COUNT(DISTINCT CASE
        WHEN ds.sales > 0 THEN ds.sales_date
    END) AS active_days

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY pf.family_name

ORDER BY total_revenue DESC;


USE demandiq;

SELECT
    pf.family_name,

    COUNT(*) AS total_records,

    SUM(CASE
        WHEN ds.sales > 0 THEN 1
        ELSE 0
    END) AS active_records,

    ROUND(
        SUM(CASE
            WHEN ds.sales > 0 THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS demand_percentage

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY pf.family_name

ORDER BY demand_percentage DESC;


USE demandiq;

SELECT
    pf.family_name,
    YEAR(ds.sales_date) AS sales_year,
    MONTH(ds.sales_date) AS sales_month,
    MONTHNAME(ds.sales_date) AS month_name,

    ROUND(SUM(ds.sales), 2) AS monthly_revenue,

    ROUND(AVG(ds.sales), 2) AS average_sales,

    SUM(CASE
        WHEN ds.sales > 0 THEN 1
        ELSE 0
    END) AS active_records

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

WHERE pf.family_name IN (
    'GROCERY I',
    'BEVERAGES',
    'PRODUCE',
    'CLEANING',
    'DAIRY'
)

GROUP BY
    pf.family_name,
    YEAR(ds.sales_date),
    MONTH(ds.sales_date),
    MONTHNAME(ds.sales_date)

ORDER BY
    monthly_revenue desc
limit 15;


USE demandiq;

SELECT
    pf.family_name,
    MONTHNAME(ds.sales_date) AS month_name,
    ROUND(SUM(ds.sales), 2) AS total_revenue,
    ROUND(AVG(ds.sales), 2) AS average_sales,
    COUNT(*) AS sales_records

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.family_name,
    MONTH(ds.sales_date),
    MONTHNAME(ds.sales_date)

ORDER BY
    pf.family_name,
    MONTH(ds.sales_date);
    
    
USE demandiq;

SELECT
    pf.family_name,
    MONTHNAME(ds.sales_date) AS month_name,
    ROUND(SUM(ds.sales), 2) AS total_sales,
    ROUND(AVG(ds.sales), 2) AS average_sales

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.family_name,
    MONTH(ds.sales_date),
    MONTHNAME(ds.sales_date)

ORDER BY
    total_sales DESC

LIMIT 10;


USE demandiq;

SELECT
    MONTH(ds.sales_date) AS month_number,
    MONTHNAME(ds.sales_date) AS month_name,

    ROUND(SUM(ds.sales), 2) AS total_sales,

    ROUND(
        SUM(ds.sales) /
        COUNT(DISTINCT ds.sales_date), 2
    ) AS average_daily_sales,

    COUNT(DISTINCT ds.sales_date) AS active_days

FROM daily_sales ds

GROUP BY
    MONTH(ds.sales_date),
    MONTHNAME(ds.sales_date)

ORDER BY
    total_sales DESC;
    
    
USE demandiq;

SELECT
    pf.family_name,

    ROUND(SUM(ds.sales), 2) AS total_sales,

    ROUND(AVG(ds.sales), 2) AS average_sales,

    CASE
        WHEN SUM(ds.sales) >= 10000000
            THEN 'HIGH DEMAND'

        WHEN SUM(ds.sales) >= 5000000
            THEN 'MEDIUM DEMAND'

        ELSE 'LOW DEMAND'
    END AS demand_category

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.family_name

ORDER BY
    total_sales DESC;
    
    
USE demandiq;

SELECT
    pf.family_name,

    ROUND(SUM(ds.sales), 2) AS total_sales,

    ROUND(AVG(ds.sales), 2) AS average_sales,

    COUNT(*) AS sales_records

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.family_name

ORDER BY
    total_sales ASC

LIMIT 10;



USE demandiq;

SELECT
    pf.family_name,

    ROUND(SUM(ds.sales), 2) AS total_sales,

    ROUND(
        SUM(ds.sales) * 100.0 /
        (SELECT SUM(sales) FROM daily_sales),
        2
    ) AS demand_percentage

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.family_name

ORDER BY
    demand_percentage DESC;
    
    
USE demandiq;

SELECT
    pf.family_name,

    YEAR(ds.sales_date) AS sales_year,

    MONTH(ds.sales_date) AS sales_month,

    MONTHNAME(ds.sales_date) AS month_name,

    ROUND(SUM(ds.sales), 2) AS monthly_sales,

    ROUND(AVG(ds.sales), 2) AS average_sales,

    COUNT(
        CASE WHEN ds.sales > 0 THEN 1 END
    ) AS active_records

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.family_name,
    YEAR(ds.sales_date),
    MONTH(ds.sales_date),
    MONTHNAME(ds.sales_date)

ORDER BY
    pf.family_name,
    sales_year,
    sales_month;
    
    
USE demandiq;

SELECT
    pf.family_name,

    MONTH(ds.sales_date) AS month_number,

    MONTHNAME(ds.sales_date) AS month_name,

    ROUND(SUM(ds.sales), 2) AS total_sales,

    ROUND(AVG(ds.sales), 2) AS average_sales,

    COUNT(
        CASE WHEN ds.sales > 0 THEN 1 END
    ) AS active_records

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.family_name,
    MONTH(ds.sales_date),
    MONTHNAME(ds.sales_date)

ORDER BY
    pf.family_name,
    total_sales DESC;
    
    
USE demandiq;

WITH monthly_demand AS (
    SELECT
        pf.family_name,
        MONTH(ds.sales_date) AS month_number,
        MONTHNAME(ds.sales_date) AS month_name,
        SUM(ds.sales) AS total_sales

    FROM daily_sales ds

    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id

    GROUP BY
        pf.family_name,
        MONTH(ds.sales_date),
        MONTHNAME(ds.sales_date)
),

ranked_months AS (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY family_name
            ORDER BY total_sales DESC
        ) AS sales_rank

    FROM monthly_demand
)

SELECT
    family_name,
    month_name,
    ROUND(total_sales, 2) AS total_sales

FROM ranked_months

WHERE sales_rank = 1

ORDER BY total_sales DESC;


USE demandiq;

WITH yearly_sales AS (
    SELECT
        pf.family_name,
        YEAR(ds.sales_date) AS sales_year,
        SUM(ds.sales) AS total_sales

    FROM daily_sales ds

    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id

    GROUP BY
        pf.family_name,
        YEAR(ds.sales_date)
),

growth_analysis AS (
    SELECT
        family_name,
        sales_year,
        total_sales,

        LAG(total_sales) OVER (
            PARTITION BY family_name
            ORDER BY sales_year
        ) AS previous_year_sales

    FROM yearly_sales
)

SELECT
    family_name,
    sales_year,
    ROUND(total_sales, 2) AS total_sales,
    ROUND(previous_year_sales, 2) AS previous_year_sales,

    ROUND(
        ((total_sales - previous_year_sales)
        / NULLIF(previous_year_sales, 0)) * 100,
        2
    ) AS growth_percentage

FROM growth_analysis

ORDER BY family_name, sales_year;


USE demandiq;

SELECT
    pf.family_name,
    ROUND(AVG(ds.sales), 2) AS average_daily_sales,

    CASE
        WHEN AVG(ds.sales) >= 1000 THEN 'HIGH DEMAND'
        WHEN AVG(ds.sales) >= 300 THEN 'MEDIUM DEMAND'
        ELSE 'LOW DEMAND'
    END AS demand_category

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.product_family_id,
    pf.family_name

ORDER BY average_daily_sales DESC;


USE demandiq;

WITH yearly_sales AS (
    SELECT
        pf.family_name,
        YEAR(ds.sales_date) AS sales_year,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY
        pf.family_name,
        YEAR(ds.sales_date)
),

growth_analysis AS (
    SELECT
        family_name,
        sales_year,
        total_sales,

        LAG(total_sales) OVER (
            PARTITION BY family_name
            ORDER BY sales_year
        ) AS previous_year_sales

    FROM yearly_sales
)

SELECT
    family_name,
    sales_year,
    ROUND(total_sales, 2) AS total_sales,

    ROUND(previous_year_sales, 2) AS previous_year_sales,

    ROUND(total_sales - previous_year_sales, 2)
        AS sales_increase,

    ROUND(
        (total_sales - previous_year_sales)
        / NULLIF(previous_year_sales, 0) * 100,
        2
    ) AS growth_percentage

FROM growth_analysis
WHERE previous_year_sales IS NOT NULL
ORDER BY growth_percentage DESC;


USE demandiq;

SELECT
    pf.family_name,

    COUNT(DISTINCT YEAR(ds.sales_date))
        AS active_years,

    ROUND(SUM(ds.sales), 2)
        AS total_revenue,

    ROUND(AVG(ds.sales), 2)
        AS average_daily_sales,

    ROUND(STDDEV(ds.sales), 2)
        AS sales_volatility

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.product_family_id,
    pf.family_name

ORDER BY sales_volatility ASC;


USE demandiq;

SELECT
    pf.family_name,

    ROUND(AVG(ds.sales), 2)
        AS average_daily_sales,

    ROUND(STDDEV(ds.sales), 2)
        AS sales_volatility,

    CASE
        WHEN STDDEV(ds.sales) < 1
            THEN 'HIGHLY STABLE'

        WHEN STDDEV(ds.sales) < 5
            THEN 'MODERATELY STABLE'

        ELSE 'HIGHLY VARIABLE'
    END AS demand_stability

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.product_family_id,
    pf.family_name

ORDER BY sales_volatility ASC;


USE demandiq;

SELECT
    pf.family_name,
    ROUND(SUM(ds.sales), 2) AS total_sales,
    ROUND(AVG(ds.sales), 2) AS average_daily_sales,

    RANK() OVER (
        ORDER BY SUM(ds.sales) DESC
    ) AS demand_rank

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.product_family_id,
    pf.family_name

ORDER BY demand_rank;


USE demandiq;

SELECT
    pf.family_name,
    ROUND(SUM(ds.sales), 2) AS total_sales

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.product_family_id,
    pf.family_name

ORDER BY total_sales DESC

LIMIT 3;


USE demandiq;

SELECT
    pf.family_name,

    ROUND(SUM(ds.sales), 2) AS total_sales,

    ROUND(
        SUM(ds.sales) * 100 /
        (SELECT SUM(sales) FROM daily_sales),
        2
    ) AS revenue_percentage

FROM daily_sales ds

JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id

GROUP BY
    pf.product_family_id,
    pf.family_name

ORDER BY revenue_percentage DESC;


USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY
        pf.product_family_id,
        pf.family_name
)

SELECT
    family_name,
    ROUND(total_sales, 2) AS total_sales,

    ROUND(
        total_sales * 100 /
        SUM(total_sales) OVER (),
        2
    ) AS revenue_percentage,

    ROUND(
        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER (),
        2
    ) AS cumulative_percentage

FROM family_revenue
ORDER BY total_sales DESC;


USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY
        pf.product_family_id,
        pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,

        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER () AS cumulative_percentage

    FROM family_revenue
)

SELECT
    family_name,
    ROUND(total_sales, 2) AS total_sales,
    ROUND(cumulative_percentage, 2) AS cumulative_percentage,

    CASE
        WHEN cumulative_percentage <= 80 THEN 'A'
        WHEN cumulative_percentage <= 95 THEN 'B'
        ELSE 'C'
    END AS abc_category

FROM ranked_families
ORDER BY total_sales DESC;


USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY
        pf.product_family_id,
        pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,

        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER () AS cumulative_percentage

    FROM family_revenue
),

abc_analysis AS (
    SELECT
        family_name,
        CASE
            WHEN cumulative_percentage <= 80 THEN 'A'
            WHEN cumulative_percentage <= 95 THEN 'B'
            ELSE 'C'
        END AS abc_category
    FROM ranked_families
)

SELECT
    abc_category,
    COUNT(*) AS family_count
FROM abc_analysis
GROUP BY abc_category
ORDER BY abc_category;


USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY pf.product_family_id, pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,
        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 / SUM(total_sales) OVER () AS cumulative_percentage
    FROM family_revenue
),

abc_analysis AS (
    SELECT
        family_name,
        total_sales,
        CASE
            WHEN cumulative_percentage <= 80 THEN 'A'
            WHEN cumulative_percentage <= 95 THEN 'B'
            ELSE 'C'
        END AS abc_category
    FROM ranked_families
)

SELECT
    abc_category,
    COUNT(*) AS family_count,
    ROUND(SUM(total_sales), 2) AS category_revenue,
    ROUND(
        SUM(total_sales) * 100 /
        (SELECT SUM(total_sales) FROM family_revenue),
        2
    ) AS revenue_percentage
FROM abc_analysis
GROUP BY abc_category
ORDER BY abc_category;


-- QUERY 21: CATEGORY A PRODUCT FAMILIES

USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY
        pf.product_family_id,
        pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,

        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER () AS cumulative_percentage

    FROM family_revenue
),

abc_analysis AS (
    SELECT
        family_name,
        total_sales,
        ROUND(cumulative_percentage, 2)
            AS cumulative_percentage,

        CASE
            WHEN cumulative_percentage <= 80 THEN 'A'
            WHEN cumulative_percentage <= 95 THEN 'B'
            ELSE 'C'
        END AS abc_category

    FROM ranked_families
)

SELECT
    family_name,
    total_sales,
    cumulative_percentage,
    abc_category
FROM abc_analysis
WHERE abc_category = 'A'
ORDER BY total_sales DESC;


-- QUERY 22: CATEGORY B PRODUCT FAMILIES

USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY pf.product_family_id, pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,
        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER () AS cumulative_percentage
    FROM family_revenue
),

abc_analysis AS (
    SELECT
        family_name,
        total_sales,
        ROUND(cumulative_percentage, 2)
            AS cumulative_percentage,
        CASE
            WHEN cumulative_percentage <= 80 THEN 'A'
            WHEN cumulative_percentage <= 95 THEN 'B'
            ELSE 'C'
        END AS abc_category
    FROM ranked_families
)

SELECT
    family_name,
    total_sales,
    cumulative_percentage,
    abc_category
FROM abc_analysis
WHERE abc_category = 'B'
ORDER BY total_sales DESC;


-- QUERY 23: CATEGORY C PRODUCT FAMILIES

USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY pf.product_family_id, pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,
        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER () AS cumulative_percentage
    FROM family_revenue
),

abc_analysis AS (
    SELECT
        family_name,
        total_sales,
        ROUND(cumulative_percentage, 2)
            AS cumulative_percentage,
        CASE
            WHEN cumulative_percentage <= 80 THEN 'A'
            WHEN cumulative_percentage <= 95 THEN 'B'
            ELSE 'C'
        END AS abc_category
    FROM ranked_families
)

SELECT
    family_name,
    total_sales,
    cumulative_percentage,
    abc_category
FROM abc_analysis
WHERE abc_category = 'C'
ORDER BY total_sales DESC;


-- QUERY 24: COMPLETE ABC CLASSIFICATION REPORT

USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY pf.product_family_id, pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,
        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER () AS cumulative_percentage
    FROM family_revenue
),

abc_analysis AS (
    SELECT
        family_name,
        total_sales,
        ROUND(cumulative_percentage, 2)
            AS cumulative_percentage,
        CASE
            WHEN cumulative_percentage <= 80 THEN 'A'
            WHEN cumulative_percentage <= 95 THEN 'B'
            ELSE 'C'
        END AS abc_category
    FROM ranked_families
)

SELECT
    family_name,
    ROUND(total_sales, 2) AS total_sales,
    cumulative_percentage,
    abc_category,

    CASE
        WHEN abc_category = 'A'
            THEN 'HIGH PRIORITY'
        WHEN abc_category = 'B'
            THEN 'MEDIUM PRIORITY'
        ELSE 'LOW PRIORITY'
    END AS inventory_priority

FROM abc_analysis
ORDER BY total_sales DESC;


-- QUERY 25: TOP 3 FAMILIES IN EACH ABC CATEGORY

USE demandiq;

WITH family_revenue AS (
    SELECT
        pf.family_name,
        SUM(ds.sales) AS total_sales
    FROM daily_sales ds
    JOIN product_families pf
        ON ds.product_family_id = pf.product_family_id
    GROUP BY pf.product_family_id, pf.family_name
),

ranked_families AS (
    SELECT
        family_name,
        total_sales,
        SUM(total_sales) OVER (
            ORDER BY total_sales DESC
        ) * 100 /
        SUM(total_sales) OVER () AS cumulative_percentage
    FROM family_revenue
),

abc_analysis AS (
    SELECT
        family_name,
        total_sales,
        CASE
            WHEN cumulative_percentage <= 80 THEN 'A'
            WHEN cumulative_percentage <= 95 THEN 'B'
            ELSE 'C'
        END AS abc_category
    FROM ranked_families
),

category_ranking AS (
    SELECT
        family_name,
        total_sales,
        abc_category,
        ROW_NUMBER() OVER (
            PARTITION BY abc_category
            ORDER BY total_sales DESC
        ) AS category_rank
    FROM abc_analysis
)

SELECT
    family_name,
    ROUND(total_sales, 2) AS total_sales,
    abc_category,
    category_rank
FROM category_ranking
WHERE category_rank <= 3
ORDER BY abc_category, category_rank;


SELECT
    pf.family_name,
    ROUND(SUM(ds.sales), 2) AS total_sales,
    COUNT(*) AS active_records,
    ROUND(AVG(ds.sales), 2) AS average_sales
FROM daily_sales ds
JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id
GROUP BY
    pf.product_family_id,
    pf.family_name
ORDER BY total_sales ASC
LIMIT 5;


SELECT
    pf.family_name,
    ROUND(AVG(ds.sales), 2) AS average_sales,
    ROUND(SUM(ds.sales), 2) AS total_sales
FROM daily_sales ds
JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id
GROUP BY
    pf.product_family_id,
    pf.family_name
ORDER BY average_sales DESC
LIMIT 5;


SELECT
    pf.family_name,
    COUNT(*) AS total_records,
    COUNT(ds.sales) AS valid_sales_records,
    ROUND(SUM(ds.sales), 2) AS total_sales,
    ROUND(AVG(ds.sales), 2) AS average_sales
FROM daily_sales ds
JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id
GROUP BY
    pf.product_family_id,
    pf.family_name
ORDER BY total_sales DESC;