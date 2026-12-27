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
| Unique Product IDs | 1,862 |
| Total Quantity Sold | 37,873 |
| Total Sales | $2,297,200.86 |
| Total Profit | $286,397.02 |
| Profit Margin | 12.47% |

## Key Business Insights

- **Discounts:** Lines discounted above 20% had about $363K in sales but lost about $135K. Recommendation: require approval above 20% and test the effect on sales volume.
- **Furniture:** Margin is only 2.5%, compared with about 17% for Technology and Office Supplies. Recommendation: review Furniture pricing and discounts.
- **Loss Makers:** Tables lost about $17.7K overall, and Furniture in the Central region lost about $2.9K. Recommendation: review these first.
- **Best Performers:** West earned the most profit (about $108K, 14.9% margin), and Technology contributed about 51% of total profit.
- **Sales vs Profit:** Machines sold about $189K but earned only a 1.8% margin.
- **Repeat Purchases:** 98.5% of customers ordered more than once during 2014–2017.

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
- MySQL Workbench (optional)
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

Run these from the project root, in order. The Python scripts execute the required SQL files, so you don't need to run them by hand.

```bash
python scripts/01_inspect_csv.py         # optional: inspect the raw data
python scripts/02_load_raw.py            # create the database and load raw data
python scripts/03_transform_and_check.py # build clean tables and verify them
python scripts/04_run_queries.py         # run the 10 analysis queries
python scripts/05_make_charts.py         # create the views and charts
```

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
