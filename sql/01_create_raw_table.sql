-- Stage 2: Create database and raw staging table (all text to preserve CSV faithfully).

CREATE DATABASE IF NOT EXISTS retail_sales
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE retail_sales;

CREATE TABLE IF NOT EXISTS raw_superstore (
  row_id       VARCHAR(20),
  order_id     VARCHAR(30),
  order_date   VARCHAR(20),
  ship_date    VARCHAR(20),
  ship_mode    VARCHAR(30),
  customer_id  VARCHAR(20),
  segment      VARCHAR(30),
  country      VARCHAR(50),
  city         VARCHAR(60),
  state        VARCHAR(50),
  region       VARCHAR(20),
  product_id   VARCHAR(30),
  category     VARCHAR(50),
  sub_category VARCHAR(50),
  product_name VARCHAR(200),
  sales        VARCHAR(30),
  quantity     VARCHAR(20),
  discount     VARCHAR(20),
  profit       VARCHAR(30)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
