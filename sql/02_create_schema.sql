-- Stage 3: Normalized 4-table schema with primary keys, foreign keys, and constraints.

USE retail_sales;

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
  customer_id VARCHAR(20) NOT NULL,
  segment     VARCHAR(30) NOT NULL,
  PRIMARY KEY (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Surrogate product_key is used because 32 product_ids map to 2 different product_names.
CREATE TABLE products (
  product_key  INT NOT NULL AUTO_INCREMENT,
  product_id   VARCHAR(30) NOT NULL,
  product_name VARCHAR(200) NOT NULL,
  category     VARCHAR(50) NOT NULL,
  sub_category VARCHAR(50) NOT NULL,
  PRIMARY KEY (product_key),
  UNIQUE KEY uq_product_id_name (product_id, product_name),
  INDEX idx_products_category (category, sub_category),
  INDEX idx_products_id (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE orders (
  order_id    VARCHAR(30) NOT NULL,
  order_date  DATE NOT NULL,
  ship_date   DATE NOT NULL,
  ship_mode   VARCHAR(30) NOT NULL,
  customer_id VARCHAR(20) NOT NULL,
  country     VARCHAR(50) NOT NULL,
  city        VARCHAR(60) NOT NULL,
  state       VARCHAR(50) NOT NULL,
  region      VARCHAR(20) NOT NULL,
  PRIMARY KEY (order_id),
  CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
  CONSTRAINT chk_ship_after_order CHECK (ship_date >= order_date),
  INDEX idx_orders_date (order_date),
  INDEX idx_orders_customer (customer_id),
  INDEX idx_orders_region (region)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Source row_id is kept as PK so duplicate (order_id, product_id) lines are preserved without losing revenue.
CREATE TABLE order_items (
  row_id      INT NOT NULL,
  order_id    VARCHAR(30) NOT NULL,
  product_key INT NOT NULL,
  sales       DECIMAL(12, 4) NOT NULL,
  quantity    INT NOT NULL,
  discount    DECIMAL(5, 4) NOT NULL,
  profit      DECIMAL(12, 4) NOT NULL,
  PRIMARY KEY (row_id),
  CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES orders (order_id),
  CONSTRAINT fk_items_product FOREIGN KEY (product_key) REFERENCES products (product_key),
  CONSTRAINT chk_qty_positive CHECK (quantity > 0),
  CONSTRAINT chk_discount_range CHECK (discount >= 0 AND discount <= 1),
  INDEX idx_items_order (order_id),
  INDEX idx_items_product (product_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Populate customers
INSERT INTO customers (customer_id, segment)
SELECT DISTINCT
  TRIM(customer_id),
  TRIM(segment)
FROM raw_superstore
ORDER BY TRIM(customer_id);

-- Populate products (replace non-breaking space 0xC2A0 with standard space and trim)
INSERT INTO products (product_id, product_name, category, sub_category)
SELECT DISTINCT
  TRIM(product_id),
  TRIM(REPLACE(product_name, CONVERT(UNHEX('C2A0') USING utf8mb4), ' ')),
  TRIM(category),
  TRIM(sub_category)
FROM raw_superstore
ORDER BY TRIM(product_id), TRIM(REPLACE(product_name, CONVERT(UNHEX('C2A0') USING utf8mb4), ' '));

-- Populate orders (standardize mixed MM-DD-YYYY and MM/DD/YYYY dates)
INSERT INTO orders (
  order_id, order_date, ship_date, ship_mode,
  customer_id, country, city, state, region
)
SELECT DISTINCT
  TRIM(order_id),
  STR_TO_DATE(REPLACE(TRIM(order_date), '-', '/'), '%m/%d/%Y'),
  STR_TO_DATE(REPLACE(TRIM(ship_date), '-', '/'), '%m/%d/%Y'),
  TRIM(ship_mode),
  TRIM(customer_id),
  TRIM(country),
  TRIM(city),
  TRIM(state),
  TRIM(region)
FROM raw_superstore
ORDER BY TRIM(order_id);

-- Populate order_items by joining back to products on cleaned (product_id, product_name)
INSERT INTO order_items (
  row_id, order_id, product_key, sales, quantity, discount, profit
)
SELECT
  CAST(TRIM(r.row_id) AS UNSIGNED),
  TRIM(r.order_id),
  p.product_key,
  CAST(TRIM(r.sales) AS DECIMAL(12, 4)),
  CAST(TRIM(r.quantity) AS UNSIGNED),
  CAST(TRIM(r.discount) AS DECIMAL(5, 4)),
  CAST(TRIM(r.profit) AS DECIMAL(12, 4))
FROM raw_superstore r
INNER JOIN products p
  ON p.product_id = TRIM(r.product_id)
 AND p.product_name = TRIM(REPLACE(r.product_name, CONVERT(UNHEX('C2A0') USING utf8mb4), ' '))
ORDER BY CAST(TRIM(r.row_id) AS UNSIGNED);
