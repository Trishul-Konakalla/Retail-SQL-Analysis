"""Stage 2: Create the retail_sales database and raw_superstore table, then load the CSV."""

from pathlib import Path
import pandas as pd
import db

ROOT_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT_DIR / "data" / "superstore.csv"
SQL_PATH = ROOT_DIR / "sql" / "01_create_raw_table.sql"

CSV_COLUMNS = [
    "Row ID",
    "Order ID",
    "Order Date",
    "Ship Date",
    "Ship Mode",
    "Customer ID",
    "Segment",
    "Country",
    "City",
    "State",
    "Region",
    "Product ID",
    "Category",
    "Sub-Category",
    "Product Name",
    "Sales",
    "Quantity",
    "Discount",
    "Profit",
]

DB_COLUMNS = [
    "row_id",
    "order_id",
    "order_date",
    "ship_date",
    "ship_mode",
    "customer_id",
    "segment",
    "country",
    "city",
    "state",
    "region",
    "product_id",
    "category",
    "sub_category",
    "product_name",
    "sales",
    "quantity",
    "discount",
    "profit",
]


def run_sql_statements(cur, sql_text: str) -> None:
    for stmt in sql_text.split(";"):
        cleaned = "\n".join(
            line for line in stmt.splitlines() if not line.strip().startswith("--")
        ).strip()
        if cleaned:
            cur.execute(cleaned)


def main() -> None:
    df = pd.read_csv(CSV_PATH, encoding="utf-8", dtype=str, keep_default_na=False)
    df = df[CSV_COLUMNS]
    rows = list(df.itertuples(index=False, name=None))

    conn = db.get_connection(include_db=False)
    try:
        with conn.cursor() as cur:
            run_sql_statements(cur, SQL_PATH.read_text(encoding="utf-8"))
            cur.execute("TRUNCATE TABLE raw_superstore")

            placeholders = ", ".join(["%s"] * len(DB_COLUMNS))
            cols_sql = ", ".join(DB_COLUMNS)
            insert_sql = f"INSERT INTO raw_superstore ({cols_sql}) VALUES ({placeholders})"
            cur.executemany(insert_sql, rows)
        conn.commit()

        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*),
                    SUM(CAST(sales AS DECIMAL(18, 4))),
                    SUM(CAST(profit AS DECIMAL(18, 4))),
                    SUM(CAST(quantity AS UNSIGNED))
                FROM raw_superstore
                """
            )
            count, sales_sum, profit_sum, qty_sum = cur.fetchone()

        print("=== STAGE 2: RAW TABLE LOAD COMPLETE ===")
        print(f"Database      : {db.get_config()['database']}")
        print(f"Table         : raw_superstore")
        print(f"CSV rows read : {len(rows):,}")
        print(f"DB rows loaded: {count:,}")
        print(f"Raw Sales sum : {sales_sum:,.4f}")
        print(f"Raw Profit sum: {profit_sum:,.4f}")
        print(f"Raw Qty sum   : {qty_sum:,}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
