create database if not exists demandiq;
use demandiq;
select database();

USE demandiq;

SELECT
    product_family_id,
    family_name
FROM product_families
ORDER BY product_family_id;