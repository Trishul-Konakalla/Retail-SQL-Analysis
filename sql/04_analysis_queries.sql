-- Stage 4: 10 Core Retail Sales SQL Analysis Queries (MySQL 8)

USE retail_sales;

-- Q1: Total sales, total profit, profit margin, orders, customers, and units sold
SELECT
  COUNT(DISTINCT oi.order_id) AS total_orders,
  COUNT(DISTINCT o.customer_id) AS total_customers,
  SUM(oi.quantity) AS total_units,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id;

-- Q2: Monthly sales and profit trend
SELECT
  DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
  COUNT(DISTINCT o.order_id) AS orders_count,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY order_month;

-- Q3: Top 10 products by sales
SELECT
  p.product_id,
  p.product_name,
  p.category,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct
FROM order_items oi
JOIN products p ON p.product_key = oi.product_key
GROUP BY p.product_key, p.product_id, p.product_name, p.category
ORDER BY total_sales DESC
LIMIT 10;

-- Q4: Profit by category
SELECT
  p.category,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct,
  ROUND(SUM(oi.profit) / (SELECT SUM(profit) FROM order_items) * 100, 2) AS share_of_profit_pct
FROM order_items oi
JOIN products p ON p.product_key = oi.product_key
GROUP BY p.category
ORDER BY total_profit DESC;

-- Q5: Best region (sales, profit, margin, orders, customers)
SELECT
  o.region,
  COUNT(DISTINCT o.order_id) AS orders_count,
  COUNT(DISTINCT o.customer_id) AS customers_count,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
GROUP BY o.region
ORDER BY total_profit DESC;

-- Q6: Top 10 customers by sales
SELECT
  c.customer_id,
  c.segment,
  COUNT(DISTINCT o.order_id) AS orders_count,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.segment
ORDER BY total_sales DESC
LIMIT 10;

-- Q7: Repeat customers vs one-time customers
WITH customer_orders AS (
  SELECT
    o.customer_id,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(oi.sales) AS customer_sales,
    SUM(oi.profit) AS customer_profit
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  GROUP BY o.customer_id
)
SELECT
  CASE WHEN order_count > 1 THEN 'Repeat' ELSE 'One-Time' END AS customer_type,
  COUNT(*) AS customers_count,
  ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS customer_share_pct,
  ROUND(SUM(customer_sales), 2) AS total_sales,
  ROUND(SUM(customer_sales) / SUM(SUM(customer_sales)) OVER () * 100, 2) AS sales_share_pct,
  ROUND(SUM(customer_profit), 2) AS total_profit
FROM customer_orders
GROUP BY CASE WHEN order_count > 1 THEN 'Repeat' ELSE 'One-Time' END
ORDER BY customers_count DESC;

-- Q8: Discount level vs profit
SELECT
  oi.discount,
  COUNT(*) AS line_items,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(AVG(oi.profit), 2) AS avg_profit_per_line,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct,
  SUM(CASE WHEN oi.profit < 0 THEN 1 ELSE 0 END) AS loss_items,
  ROUND(SUM(CASE WHEN oi.profit < 0 THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS loss_rate_pct
FROM order_items oi
GROUP BY oi.discount
ORDER BY oi.discount;

-- Q9: Top 3 products per category by sales (window function)
WITH product_sales AS (
  SELECT
    p.category,
    p.product_id,
    p.product_name,
    SUM(oi.sales) AS total_sales,
    SUM(oi.profit) AS total_profit,
    ROW_NUMBER() OVER (
      PARTITION BY p.category
      ORDER BY SUM(oi.sales) DESC
    ) AS rn
  FROM order_items oi
  JOIN products p ON p.product_key = oi.product_key
  GROUP BY p.category, p.product_key, p.product_id, p.product_name
)
SELECT
  category,
  rn AS rank_in_category,
  product_id,
  product_name,
  ROUND(total_sales, 2) AS total_sales,
  ROUND(total_profit, 2) AS total_profit
FROM product_sales
WHERE rn <= 3
ORDER BY category, rn;

-- Q10: Month-over-month (MoM) sales and profit growth
WITH monthly AS (
  SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
    SUM(oi.sales) AS total_sales,
    SUM(oi.profit) AS total_profit
  FROM order_items oi
  JOIN orders o ON o.order_id = oi.order_id
  GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
)
SELECT
  order_month,
  ROUND(total_sales, 2) AS total_sales,
  ROUND(LAG(total_sales) OVER (ORDER BY order_month), 2) AS prev_month_sales,
  ROUND(
    (total_sales - LAG(total_sales) OVER (ORDER BY order_month))
    / NULLIF(LAG(total_sales) OVER (ORDER BY order_month), 0) * 100,
    2
  ) AS mom_sales_growth_pct,
  ROUND(total_profit, 2) AS total_profit
FROM monthly
ORDER BY order_month;
