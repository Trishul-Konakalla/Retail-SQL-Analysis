# Retail Sales Analysis using SQL and Python

## About the Project

This project focuses on analyzing retail sales data using MySQL and Python.

The dataset contains information about customers, products, orders, sales, discounts, and profits.

The main goal was to clean the data, organize it into database tables, write SQL queries, and find useful business insights.

## Technologies Used

| Technology | Purpose |
|---|---|
| MySQL 8.0 | Database management and SQL analysis |
| Python 3.13 | Project workflow and data processing |
| Pandas | Reading and inspecting CSV data |
| PyMySQL | Connecting Python with MySQL |
| Matplotlib | Creating charts |
| MySQL Workbench | Running and managing SQL queries |

## Project Workflow

### 1. Data Inspection
- Loaded and inspected the original CSV file.
- Checked for missing values and duplicate records.
- Identified inconsistent date formats.
- Found unwanted spaces in product names.
- Checked product ID and product name inconsistencies.

### 2. Data Loading
- Created a MySQL database.
- Loaded the original CSV data into a raw table.
- Stored the original columns as text before cleaning.
- Verified the number of records and initial sales totals.

### 3. Data Cleaning and Database Design
- Cleaned dates, product names, and numerical values.
- Created four related tables:
  - Customers
  - Products
  - Orders
  - Order Items
- Added primary keys, foreign keys, constraints, and indexes.
- Checked the cleaned data against the original data.

### 4. SQL Analysis
Wrote 10 SQL queries to analyze different aspects of the business.

Topics covered:
- Sales and profit analysis
- Monthly sales trends
- Category and region performance
- Customer purchasing behavior
- Product performance
- Discount impact on profit
- Month-over-month sales growth

SQL concepts used:
- JOINs
- GROUP BY
- Aggregate functions
- CASE statements
- CTEs
- Window functions
- ROW_NUMBER()
- LAG()
- SUM() OVER()

### 5. Views and Data Visualization
- Created five reusable SQL views.
- Connected Python to MySQL.
- Retrieved data directly from SQL views.
- Used Matplotlib to create three charts.

## Project Results

| Metric | Result |
|---|---:|
| Total Records | 9,994 |
| Total Orders | 5,009 |
| Customers | 793 |
| Products | 1,894 |
| Total Quantity Sold | 37,873 |
| Total Sales | $2,297,200.86 |
| Total Profit | $286,397.02 |
| Profit Margin | 12.47% |

## Key Business Insights

- **Best Performing Region:** West generated the highest profit.
- **Best Performing Category:** Technology contributed the largest share of total profit.
- **Low Profit Category:** Furniture had a much lower profit margin compared to other categories.
- **Discount Impact:** Higher discounts often resulted in losses.
- **Customer Retention:** Most customers placed multiple orders.
- **Sales vs Profit:** High sales do not always mean high profit.

## Data Visualizations

### 1. Monthly Sales and Profit

This chart shows how sales and profit changed over time.

![Monthly Sales and Profit](charts/01_monthly_sales_profit.png)

### 2. Category and Region Performance

This chart compares profit across sub-categories and sales performance across regions.

![Category and Region Profit](charts/02_category_region_profit.png)

### 3. Discount vs Profit

This chart shows how different discount levels affect profit.

![Discount vs Profit](charts/03_discount_vs_profit.png)

## Project Structure

```text
Retail-SQL-Analysis/
│
├── charts/
│   ├── 01_monthly_sales_profit.png
│   ├── 02_category_region_profit.png
│   └── 03_discount_vs_profit.png
│
├── data/
│   └── superstore.csv
│
├── scripts/
│   ├── db.py
│   ├── 01_inspect_csv.py
│   ├── 02_load_raw.py
│   ├── 03_transform_and_check.py
│   ├── 04_run_queries.py
│   └── 05_make_charts.py
│
├── sql/
│   ├── 01_create_raw_table.sql
│   ├── 02_create_schema.sql
│   ├── 03_checks_and_reconcile.sql
│   ├── 04_analysis_queries.sql
│   └── 05_views.sql
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## How to Run the Project

### Prerequisites
- Python 3.13
- MySQL Server 8.0
- MySQL Workbench
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/Trishul-Konakalla/Retail-SQL-Analysis.git
```

Move into the project directory:

```bash
cd Retail-SQL-Analysis
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Database Connection

Create a `.env` file in the project root using `.env.example`.

Add your own MySQL credentials:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=retail_sales
```

### Step 4: Run the Python and SQL Scripts

Follow the project stages in order:

1. Run `01_inspect_csv.py` to inspect the dataset.
2. Run `02_load_raw.py` to load the raw data.
3. Execute `01_create_raw_table.sql` to create the raw database table.
4. Execute `02_create_schema.sql` to clean and organize the data.
5. Execute `03_checks_and_reconcile.sql` to verify the data.
6. Run `03_transform_and_check.py` for transformation checks.
7. Execute `04_analysis_queries.sql` to perform SQL analysis.
8. Run `04_run_queries.py` to display the query results.
9. Execute `05_views.sql` to create the SQL views.
10. Run `05_make_charts.py` to generate the charts.

**Note:** Configure the database connection before running the scripts. Follow the dependencies between the Python and SQL stages.

## What I Learned

Through this project, I gained practical experience in:

- Working with real-world datasets.
- Data cleaning and preprocessing.
- Database design and normalization.
- Writing SQL queries for business analysis.
- Using CTEs and window functions.
- Connecting Python with MySQL.
- Creating visualizations from database queries.
- Finding useful insights from business data.

## Author

**Trishul Konakalla**

B.Tech Computer Science and Engineering

GitHub: [Trishul-Konakalla](https://github.com/Trishul-Konakalla)

