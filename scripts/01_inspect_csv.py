"""Stage 1: Inspect the raw Superstore CSV for columns, data types, and data quality issues."""

from pathlib import Path
import pandas as pd

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "superstore.csv"


def load_raw_csv(path: Path) -> tuple[pd.DataFrame, str]:
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            df = pd.read_csv(path, encoding=enc, dtype=str, keep_default_na=False)
            return df, enc
        except UnicodeDecodeError:
            continue
    raise RuntimeError("Could not decode CSV with common encodings.")


def main() -> None:
    df_str, encoding = load_raw_csv(CSV_PATH)
    print(f"File: {CSV_PATH.name}")
    print(f"File size (bytes): {CSV_PATH.stat().st_size:,}")
    print(f"Encoding used: {encoding}")
    print(f"Rows: {len(df_str):,} | Columns: {len(df_str.columns)}")

    print("\n--- COLUMNS & BASIC PROFILES (read as raw text) ---")
    for i, col in enumerate(df_str.columns, start=1):
        s = df_str[col]
        empty_count = (s == "").sum()
        ws_only_count = ((s.str.strip() == "") & (s != "")).sum()
        lead_trail_count = (s != s.str.strip()).sum()
        nunique = s.nunique()
        max_len = s.str.len().max()
        sample_val = s.iloc[0]
        print(
            f"{i:2d}. {col!r:15s} | unique={nunique:5d} | empty={empty_count:3d} "
            f"| ws_only={ws_only_count:2d} | pad_ws={lead_trail_count:3d} "
            f"| max_len={max_len:3d} | sample={sample_val!r}"
        )

    print("\n--- PANDAS AUTO-INFERRED DTYPES (default read_csv) ---")
    df_auto = pd.read_csv(CSV_PATH, encoding=encoding)
    for col, dtype in df_auto.dtypes.items():
        nulls = df_auto[col].isna().sum()
        print(f"  {col!r:15s} -> {str(dtype):10s} (nulls={nulls})")

    print("\n--- LEADING/TRAILING WHITESPACE EXAMPLES ---")
    for col in df_str.columns:
        s = df_str[col]
        mask = s != s.str.strip()
        if mask.any():
            examples = s[mask].drop_duplicates().head(10).tolist()
            print(f"  {col!r} ({int(mask.sum())} rows):")
            for ex in examples:
                print(f"    {ex!r}")

    print("\n--- DUPLICATES CHECK ---")
    print("Exact duplicate rows (all cols):", int(df_str.duplicated().sum()))
    cols_no_rowid = [c for c in df_str.columns if c != "Row ID"]
    dup_mask = df_str.duplicated(subset=cols_no_rowid, keep=False)
    print("Duplicate rows ignoring 'Row ID':", int(df_str.duplicated(subset=cols_no_rowid).sum()))
    if dup_mask.any():
        print(df_str[dup_mask].sort_values(by=["Order ID", "Product ID"]).to_string(index=False))

    print("\n--- DATE COLUMNS FORMAT CHECK ---")
    for col in ("Order Date", "Ship Date"):
        raw = df_str[col]
        has_slash = raw.str.contains("/", regex=False)
        has_dash = raw.str.contains("-", regex=False)
        other = ~(has_slash | has_dash)
        print(f"\n{col}:")
        print(f"  slash count = {int(has_slash.sum())}, dash count = {int(has_dash.sum())}, other = {int(other.sum())}")

        # Verify whether dash dates are MM-DD-YYYY or DD-MM-YYYY
        dash_vals = raw[has_dash]
        dash_parts = dash_vals.str.split("-", expand=True).astype(int)
        print(
            f"  dash part1 range: {dash_parts[0].min()}..{dash_parts[0].max()} "
            f"| part2 range: {dash_parts[1].min()}..{dash_parts[1].max()} "
            f"| part3 range: {dash_parts[2].min()}..{dash_parts[2].max()}"
        )
        print(f"  dash sample: {dash_vals.head(5).tolist()}")

        slash_vals = raw[has_slash]
        slash_parts = slash_vals.str.split("/", expand=True).astype(int)
        print(
            f"  slash part1 range: {slash_parts[0].min()}..{slash_parts[0].max()} "
            f"| part2 range: {slash_parts[1].min()}..{slash_parts[1].max()} "
            f"| part3 range: {slash_parts[2].min()}..{slash_parts[2].max()}"
        )
        print(f"  slash sample: {slash_vals.head(5).tolist()}")

        # Parse strictly as MM/DD/YYYY or MM-DD-YYYY
        parsed = pd.to_datetime(raw.str.replace("-", "/", regex=False), format="%m/%d/%Y", errors="coerce")
        print(f"  parsed strictly as MM/DD/YYYY after replacing '-' with '/': {int(parsed.notna().sum())} / {len(raw)}")
        print(f"  min={parsed.min().date()} | max={parsed.max().date()}")

    order_dt = pd.to_datetime(df_str["Order Date"].str.replace("-", "/", regex=False), format="%m/%d/%Y")
    ship_dt = pd.to_datetime(df_str["Ship Date"].str.replace("-", "/", regex=False), format="%m/%d/%Y")
    ship_diff = (ship_dt - order_dt).dt.days
    print(f"\nRows where Ship Date < Order Date: {int((ship_diff < 0).sum())}")
    print(f"Shipping days min={ship_diff.min()}, max={ship_diff.max()}, median={ship_diff.median()}")

    print("\n--- NUMERIC COLUMNS CHECK ---")
    for col in ("Row ID", "Sales", "Quantity", "Discount", "Profit"):
        num = pd.to_numeric(df_str[col], errors="coerce")
        bad = int(num.isna().sum())
        neg = int((num < 0).sum())
        zero = int((num == 0).sum())
        print(
            f"  {col:10s} | bad={bad} | min={num.min():.4f} | max={num.max():.4f} "
            f"| sum={num.sum():,.4f} | neg={neg} | zero={zero}"
        )

    print("\n--- NON-ASCII CHARACTERS CHECK ---")
    found_non_ascii = False
    for col in df_str.columns:
        mask = df_str[col].apply(lambda x: any(ord(ch) > 127 for ch in x))
        if mask.any():
            found_non_ascii = True
            samples = df_str.loc[mask, col].drop_duplicates().head(3).tolist()
            print(f"  {col!r}: {int(mask.sum())} rows, samples={samples}")
    if not found_non_ascii:
        print("  None found.")

    print("\n--- CHECK ID / ATTRIBUTE CONFLICTS ---")
    def check_1_to_many(id_col: str, target_cols: list[str]) -> None:
        for t in target_cols:
            if t in df_str.columns:
                grp = df_str.groupby(id_col)[t].nunique()
                conflicts = grp[grp > 1]
                print(f"  {id_col} -> {t}: {len(conflicts)} IDs with multiple values")

    check_1_to_many("Customer ID", ["Segment"])
    check_1_to_many("Product ID", ["Product Name", "Category", "Sub-Category"])
    check_1_to_many("Order ID", ["Order Date", "Ship Date", "Ship Mode", "Customer ID", "Region", "City", "State"])
    check_1_to_many("Product Name", ["Product ID"])

    dup_op_rows = int(df_str.duplicated(subset=["Order ID", "Product ID"], keep=False).sum())
    dup_op_extra = int(df_str.duplicated(subset=["Order ID", "Product ID"]).sum())
    print(f"  Rows involved in duplicate (Order ID, Product ID): {dup_op_rows} (extra rows: {dup_op_extra})")

    print("\n--- ROW ID CHECK ---")
    rid = pd.to_numeric(df_str["Row ID"], errors="coerce")
    print(
        f"  Row ID min={rid.min()}, max={rid.max()}, unique={rid.nunique()}, "
        f"contiguous_1_to_N={sorted(rid) == list(range(1, len(df_str) + 1))}"
    )

    print("\n--- LOW-CARDINALITY VALUES ---")
    for col in ("Ship Mode", "Segment", "Country", "Region", "Category", "Sub-Category"):
        vals = sorted(df_str[col].unique().tolist())
        print(f"  {col} ({len(vals)}): {vals}")

    print("\n--- CHECK NEGATIVE DISCOUNT/SALES OR UNUSUAL DISCOUNTS ---")
    print("  Unique Discount values:", sorted(df_str["Discount"].astype(float).unique().tolist()))


if __name__ == "__main__":
    main()
