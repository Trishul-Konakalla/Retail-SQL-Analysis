"""Stage 4: Execute all 10 analysis queries from sql/04_analysis_queries.sql and print results."""

from pathlib import Path
import pandas as pd
import db

ROOT_DIR = Path(__file__).resolve().parent.parent
SQL_PATH = ROOT_DIR / "sql" / "04_analysis_queries.sql"


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    queries = []
    for block in sql_text.split(";"):
        lines = block.splitlines()
        title = ""
        body_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("-- Q"):
                title = stripped.lstrip("- ").strip()
            elif stripped.startswith("--"):
                continue
            else:
                body_lines.append(line)
        body = "\n".join(body_lines).strip()
        if not body or body.upper().startswith("USE "):
            continue
        queries.append((title or "Query", body))
    return queries


def main() -> None:
    pd.set_option("display.max_columns", 20)
    pd.set_option("display.width", 180)
    pd.set_option("display.max_colwidth", 55)

    queries = parse_named_queries(SQL_PATH.read_text(encoding="utf-8"))
    conn = db.get_connection(include_db=True)
    try:
        with conn.cursor() as cur:
            for title, sql in queries:
                cur.execute(sql)
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                df = pd.DataFrame(rows, columns=cols)
                print(f"\n=== {title} ({len(df)} rows) ===")
                if len(df) > 15:
                    print(df.head(6).to_string(index=False))
                    print("...")
                    print(df.tail(6).to_string(index=False))
                    # Print exact min/max highlights for monthly / MoM queries
                    if "total_sales" in df.columns:
                        sales_num = df["total_sales"].astype(float)
                        peak = df.loc[sales_num.idxmax()]
                        low = df.loc[sales_num.idxmin()]
                        print(f"Peak sales month: {peak.iloc[0]} -> sales={peak['total_sales']}, profit={peak['total_profit']}")
                        print(f"Lowest sales month: {low.iloc[0]} -> sales={low['total_sales']}, profit={low['total_profit']}")
                    if "total_profit" in df.columns:
                        prof_num = df["total_profit"].astype(float)
                        worst_p = df.loc[prof_num.idxmin()]
                        best_p = df.loc[prof_num.idxmax()]
                        print(f"Best profit month: {best_p.iloc[0]} -> profit={best_p['total_profit']}")
                        print(f"Worst profit month: {worst_p.iloc[0]} -> profit={worst_p['total_profit']}")
                    if "mom_sales_growth_pct" in df.columns:
                        g = df["mom_sales_growth_pct"].dropna().astype(float)
                        hi = df.loc[g.idxmax()]
                        lo = df.loc[g.idxmin()]
                        print(f"Highest MoM jump: {hi['order_month']} ({hi['mom_sales_growth_pct']}%)")
                        print(f"Sharpest MoM drop: {lo['order_month']} ({lo['mom_sales_growth_pct']}%)")
                else:
                    print(df.to_string(index=False))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
