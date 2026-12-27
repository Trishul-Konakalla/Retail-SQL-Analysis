"""Stage 3: Build normalized 4-table schema, load cleaned data, and run integrity + reconciliation checks."""

from pathlib import Path
import db

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMA_SQL = ROOT_DIR / "sql" / "02_create_schema.sql"
CHECK_SQL = ROOT_DIR / "sql" / "03_checks_and_reconcile.sql"


def split_statements(sql_text: str) -> list[str]:
    stmts = []
    for raw in sql_text.split(";"):
        lines = [line for line in raw.splitlines() if not line.strip().startswith("--")]
        cleaned = "\n".join(lines).strip()
        if cleaned:
            stmts.append(cleaned)
    return stmts


def main() -> None:
    conn = db.get_connection(include_db=True)
    try:
        with conn.cursor() as cur:
            for stmt in split_statements(SCHEMA_SQL.read_text(encoding="utf-8")):
                cur.execute(stmt)
        conn.commit()

        print("=== STAGE 3: SCHEMA BUILT & DATA NORMALIZED ===")
        with conn.cursor() as cur:
            # Verify no trailing/leading spaces or literal NBSP bytes (0xC2A0) left in products
            cur.execute(
                """
                SELECT product_id, product_name
                FROM products
                WHERE BINARY product_name <> BINARY TRIM(product_name)
                   OR INSTR(BINARY product_name, UNHEX('C2A0')) > 0
                """
            )
            dirty_rows = cur.fetchall()
            print(f"Dirty product_names remaining (pad ws or NBSP bytes): {len(dirty_rows)}")
            for pid, pname in dirty_rows[:5]:
                print(f"  {pid}: {pname!r}")

            check_stmts = [
                s for s in split_statements(CHECK_SQL.read_text(encoding="utf-8"))
                if not s.upper().startswith("USE ")
            ]

            print("\n--- ID / DUPLICATE CONFLICT CHECKS ---")
            for stmt in check_stmts[:7]:
                cur.execute(stmt)
                for row in cur.fetchall():
                    print(f"  {row[0]:44s}: {row[1]}")

            print("\n--- NORMALIZED TABLE ROW COUNTS ---")
            cur.execute(check_stmts[7])
            for table_name, cnt in cur.fetchall():
                print(f"  {table_name:14s}: {cnt:,}")

            print("\n--- RAW VS CLEAN RECONCILIATION ---")
            cur.execute(check_stmts[8])
            rows = cur.fetchall()
            for r in rows:
                print(
                    f"  {r[0]:16s} | rows={r[1]:,} | sales={r[2]:,.4f} "
                    f"| profit={r[3]:,.4f} | qty={r[4]:,}"
                )
            raw_r, clean_r = rows[0], rows[1]
            exact_match = (
                raw_r[1] == clean_r[1]
                and raw_r[2] == clean_r[2]
                and raw_r[3] == clean_r[3]
                and raw_r[4] == clean_r[4]
            )
            print(f"\n  EXACT MATCH (rows, sales, profit, qty): {exact_match}")

            print("\n--- SAMPLE PRODUCT_ID -> MULTIPLE PRODUCT_NAMES ---")
            cur.execute(
                """
                SELECT product_id, COUNT(*) AS name_count,
                       GROUP_CONCAT(product_name SEPARATOR ' || ') AS names
                FROM products
                GROUP BY product_id
                HAVING COUNT(*) > 1
                ORDER BY product_id
                LIMIT 5
                """
            )
            for pid, cnt, names in cur.fetchall():
                print(f"  {pid} ({cnt}): {names}")

            print("\n--- CHECK ORDER DATE & SHIP DATE RANGE IN CLEAN TABLE ---")
            cur.execute(
                """
                SELECT MIN(order_date), MAX(order_date), MIN(ship_date), MAX(ship_date),
                       SUM(CASE WHEN ship_date < order_date THEN 1 ELSE 0 END)
                FROM orders
                """
            )
            o_min, o_max, s_min, s_max, bad_dates = cur.fetchone()
            print(f"  order_date: {o_min} to {o_max}")
            print(f"  ship_date : {s_min} to {s_max}")
            print(f"  ship_date < order_date: {bad_dates}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
