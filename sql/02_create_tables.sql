
USE demandiq;

-- 1. Stores dimension table
CREATE TABLE IF NOT EXISTS stores (
    store_nbr INT PRIMARY KEY,
    city VARCHAR(100),
    state VARCHAR(100),
    store_type VARCHAR(10),
    cluster INT
) ENGINE=InnoDB;

-- 2. Product families dimension table
CREATE TABLE IF NOT EXISTS product_families (
    product_family_id INT AUTO_INCREMENT PRIMARY KEY,
    family_name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- 3. Daily sales fact table
CREATE TABLE IF NOT EXISTS daily_sales (
    source_id BIGINT PRIMARY KEY,
    sales_date DATE NOT NULL,
    store_nbr INT NOT NULL,
    product_family_id INT NOT NULL,
    sales DECIMAL(14,2) NOT NULL,
    onpromotion INT NOT NULL DEFAULT 0,

    CONSTRAINT fk_sales_store
        FOREIGN KEY (store_nbr)
        REFERENCES stores(store_nbr),

    CONSTRAINT fk_sales_family
        FOREIGN KEY (product_family_id)
        REFERENCES product_families(product_family_id),

    INDEX idx_sales_date (sales_date),
    INDEX idx_sales_store_date (store_nbr, sales_date),
    INDEX idx_sales_family_date (product_family_id, sales_date)
) ENGINE=InnoDB;

-- Verify table creation
SHOW TABLES;

use demandiq;
show tables;
describe stores;
describe product_families;
describe daily_sales;



use demandiq;
select count(*) from product_families;
select count(*) from stores;
select * from product_families;
select * from stores;


USE demandiq;

SHOW CREATE TABLE daily_sales;

SHOW CREATE TABLE product_families;

SHOW CREATE TABLE stores;

SELECT COUNT(*) FROM daily_sales;
SELECT COUNT(*) FROM product_families;
SELECT COUNT(*) FROM stores;


USE demandiq;

SHOW CREATE TABLE daily_sales;

SELECT COUNT(*) AS product_family_count
FROM product_families;

SELECT COUNT(*) AS store_count
FROM stores;

SELECT COUNT(*) AS sales_record_count
FROM daily_sales;

use demandiq;
describe daily_sales;
