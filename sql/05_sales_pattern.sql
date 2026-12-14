use demandiq;
select store_nbr, round(sum(sales), 2) as total_sales
from daily_sales
where sales_date >= '2013-01-01'
	and sales_date < '2013-02-01'
group by store_nbr
order by total_sales desc
limit 10;


SELECT
    pf.family_name,
    ROUND(SUM(ds.sales), 2) AS total_sales
FROM daily_sales ds
JOIN product_families pf
    ON ds.product_family_id = pf.product_family_id
where ds. sales_date >= '2013-01-01'
	and ds. sales_date < '2013-02-01'
GROUP BY pf.family_name
ORDER BY total_sales DESC
LIMIT 10;

select sales_date, round(sum(sales), 2) as daily_sales
from daily_sales
where sales_date >= '2013-01-01'
	and sales_date < '2013-02-01'
group by sales_date 
order by sales_date;


SELECT
    DAYNAME(sales_date) AS weekday,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(AVG(sales), 2) AS average_sales
FROM daily_sales
WHERE sales_date >= '2013-01-01'
  AND sales_date < '2014-01-01'
GROUP BY DAYOFWEEK(sales_date), DAYNAME(sales_date)
ORDER BY total_sales DESC;



SELECT
    DAYNAME(sales_date) AS weekday,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(AVG(sales), 2) AS average_sales
FROM daily_sales
WHERE sales_date >= '2013-01-01'
  AND sales_date < '2014-01-01'
GROUP BY DAYOFWEEK(sales_date), DAYNAME(sales_date)
ORDER BY DAYOFWEEK(sales_date);


SELECT
    DAYNAME(sales_date) AS weekday,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(AVG(sales), 2) AS average_sales
FROM daily_sales
WHERE sales_date >= '2013-01-01'
  AND sales_date < '2014-01-01'
GROUP BY DAYOFWEEK(sales_date), DAYNAME(sales_date)
ORDER BY total_sales DESC;

-- Monthly Sales Comparison


SELECT
    MONTH(sales_date) AS sales_month,
    MONTHNAME(sales_date) AS month_name,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(AVG(sales), 2) AS average_sales
FROM daily_sales
GROUP BY MONTH(sales_date), MONTHNAME(sales_date)
ORDER BY total_sales DESC;

-- Lowest Sales Month

SELECT
    MONTHNAME(sales_date) AS month_name,
    ROUND(SUM(sales), 2) AS total_sales
FROM daily_sales
GROUP BY MONTH(sales_date), MONTHNAME(sales_date)
ORDER BY total_sales ASC
LIMIT 1;

-- Revenue difference between highest and lowest months

SELECT
    ROUND(MAX(monthly_revenue) - MIN(monthly_revenue), 2)
    AS revenue_difference
FROM (
    SELECT
        MONTH(sales_date) AS month_number,
        SUM(sales) AS monthly_revenue
    FROM daily_sales
    GROUP BY MONTH(sales_date)
) AS monthly_summary;