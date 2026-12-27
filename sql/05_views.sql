-- Stage 5: Reusable SQL Views for reporting and Python visualization.

USE retail_sales;

CREATE OR REPLACE VIEW vw_monthly_sales AS
WITH monthly AS (
  SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
    COUNT(DISTINCT o.order_id) AS orders_count,
    SUM(oi.quantity) AS units_sold,
    SUM(oi.sales) AS total_sales,
    SUM(oi.profit) AS total_profit
  FROM order_items oi
  JOIN orders o ON o.order_id = oi.order_id
  GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
)
SELECT
  order_month,
  orders_count,
  units_sold,
  ROUND(total_sales, 2) AS total_sales,
  ROUND(total_profit, 2) AS total_profit,
  ROUND(total_profit / NULLIF(total_sales, 0) * 100, 2) AS profit_margin_pct,
  ROUND(
    (total_sales - LAG(total_sales) OVER (ORDER BY order_month))
    / NULLIF(LAG(total_sales) OVER (ORDER BY order_month), 0) * 100,
    2
  ) AS mom_sales_growth_pct
FROM monthly;

CREATE OR REPLACE VIEW vw_category_profit AS
SELECT
  p.category,
  p.sub_category,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct
FROM order_items oi
JOIN products p ON p.product_key = oi.product_key
GROUP BY p.category, p.sub_category;

CREATE OR REPLACE VIEW vw_region_performance AS
SELECT
  o.region,
  COUNT(DISTINCT o.order_id) AS orders_count,
  COUNT(DISTINCT o.customer_id) AS customers_count,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales), 0) * 100, 2) AS profit_margin_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
GROUP BY o.region;

CREATE OR REPLACE VIEW vw_discount_impact AS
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
GROUP BY oi.discount;

CREATE OR REPLACE VIEW vw_customer_summary AS
SELECT
  c.customer_id,
  c.segment,
  COUNT(DISTINCT o.order_id) AS orders_count,
  SUM(oi.quantity) AS units_sold,
  ROUND(SUM(oi.sales), 2) AS total_sales,
  ROUND(SUM(oi.profit), 2) AS total_profit,
  CASE WHEN COUNT(DISTINCT o.order_id) > 1 THEN 1 ELSE 0 END AS is_repeat
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY c.customer_id, c.segment;
