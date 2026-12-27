-- Stage 3: Data integrity checks (ID conflicts, duplicates) and raw-vs-clean reconciliation.

USE retail_sales;

-- 1. Check customer_id -> multiple segments
SELECT 'customer_id -> segment conflicts' AS check_name, COUNT(*) AS conflict_count
FROM (
  SELECT TRIM(customer_id) AS customer_id
  FROM raw_superstore
  GROUP BY TRIM(customer_id)
  HAVING COUNT(DISTINCT TRIM(segment)) > 1
) t;

-- 2. Check order_id -> multiple customers, dates, ship modes, cities, states, regions
SELECT 'order_id -> order/location conflicts' AS check_name, COUNT(*) AS conflict_count
FROM (
  SELECT TRIM(order_id) AS order_id
  FROM raw_superstore
  GROUP BY TRIM(order_id)
  HAVING COUNT(DISTINCT TRIM(customer_id)) > 1
      OR COUNT(DISTINCT STR_TO_DATE(REPLACE(TRIM(order_date), '-', '/'), '%m/%d/%Y')) > 1
      OR COUNT(DISTINCT STR_TO_DATE(REPLACE(TRIM(ship_date), '-', '/'), '%m/%d/%Y')) > 1
      OR COUNT(DISTINCT TRIM(ship_mode)) > 1
      OR COUNT(DISTINCT TRIM(city)) > 1
      OR COUNT(DISTINCT TRIM(state)) > 1
      OR COUNT(DISTINCT TRIM(region)) > 1
) t;

-- 3. Check product_id -> multiple product names
SELECT 'product_id -> product_name conflicts' AS check_name, COUNT(*) AS conflict_count
FROM (
  SELECT product_id
  FROM products
  GROUP BY product_id
  HAVING COUNT(*) > 1
) t;

-- 4. Check product_name -> multiple product_ids
SELECT 'product_name -> product_id conflicts' AS check_name, COUNT(*) AS conflict_count
FROM (
  SELECT product_name
  FROM products
  GROUP BY product_name
  HAVING COUNT(DISTINCT product_id) > 1
) t;

-- 5. Check product_id -> multiple categories / sub_categories
SELECT 'product_id -> category/sub_category conflicts' AS check_name, COUNT(*) AS conflict_count
FROM (
  SELECT product_id
  FROM products
  GROUP BY product_id
  HAVING COUNT(DISTINCT category) > 1
      OR COUNT(DISTINCT sub_category) > 1
) t;

-- 6. Check duplicate (order_id, product_id) lines in order_items
SELECT 'duplicate (order_id, product_id) groups' AS check_name, COUNT(*) AS conflict_count
FROM (
  SELECT oi.order_id, p.product_id
  FROM order_items oi
  JOIN products p ON p.product_key = oi.product_key
  GROUP BY oi.order_id, p.product_id
  HAVING COUNT(*) > 1
) t;

-- 7. Check exact duplicate rows ignoring row_id
SELECT 'exact dup rows ignoring row_id' AS check_name, COUNT(*) AS conflict_count
FROM (
  SELECT
    order_id, order_date, ship_date, ship_mode, customer_id,
    country, city, state, region, product_id, category,
    sub_category, product_name, sales, quantity, discount, profit
  FROM raw_superstore
  GROUP BY
    order_id, order_date, ship_date, ship_mode, customer_id,
    country, city, state, region, product_id, category,
    sub_category, product_name, sales, quantity, discount, profit
  HAVING COUNT(*) > 1
) t;

-- 8. Check row counts across normalized tables
SELECT 'customers'   AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL
SELECT 'products'    AS table_name, COUNT(*) AS row_count FROM products
UNION ALL
SELECT 'orders'      AS table_name, COUNT(*) AS row_count FROM orders
UNION ALL
SELECT 'order_items' AS table_name, COUNT(*) AS row_count FROM order_items;

-- 9. Reconcile row count, sales, profit, and quantity between raw and normalized tables
SELECT
  'raw_superstore' AS source,
  COUNT(*) AS row_count,
  SUM(CAST(sales AS DECIMAL(18, 4))) AS total_sales,
  SUM(CAST(profit AS DECIMAL(18, 4))) AS total_profit,
  SUM(CAST(quantity AS UNSIGNED)) AS total_quantity
FROM raw_superstore
UNION ALL
SELECT
  'order_items' AS source,
  COUNT(*) AS row_count,
  SUM(sales) AS total_sales,
  SUM(profit) AS total_profit,
  SUM(quantity) AS total_quantity
FROM order_items;
