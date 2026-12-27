"""Stage 5: Create MySQL views and generate 3 Matplotlib charts from live view data."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import db

ROOT_DIR = Path(__file__).resolve().parent.parent
VIEWS_SQL = ROOT_DIR / "sql" / "05_views.sql"
CHARTS_DIR = ROOT_DIR / "charts"


def split_statements(sql_text: str) -> list[str]:
    stmts = []
    for raw in sql_text.split(";"):
        lines = [line for line in raw.splitlines() if not line.strip().startswith("--")]
        cleaned = "\n".join(lines).strip()
        if cleaned:
            stmts.append(cleaned)
    return stmts


def fetch_df(conn, query: str) -> pd.DataFrame:
    with conn.cursor() as cur:
        cur.execute(query)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
    return pd.DataFrame(rows, columns=cols)


def plot_monthly_trend(df: pd.DataFrame, out_path: Path) -> None:
    df = df.copy()
    df["order_month_dt"] = pd.to_datetime(df["order_month"] + "-01")
    df["total_sales"] = df["total_sales"].astype(float)
    df["total_profit"] = df["total_profit"].astype(float)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    fig.patch.set_facecolor("white")

    ax1.plot(df["order_month_dt"], df["total_sales"], color="#1f4e78", linewidth=2.2, marker="o", markersize=3.5, label="Sales")
    ax1.fill_between(df["order_month_dt"], df["total_sales"], color="#1f4e78", alpha=0.08)
    peak = df.loc[df["total_sales"].idxmax()]
    ax1.annotate(
        f"Peak: {peak['order_month']}\n${peak['total_sales']:,.0f}",
        xy=(peak["order_month_dt"], peak["total_sales"]),
        xytext=(-85, -5),
        textcoords="offset points",
        fontsize=9,
        fontweight="bold",
        color="#1f4e78",
        arrowprops=dict(arrowstyle="->", color="#1f4e78", lw=1),
    )
    ax1.set_title("Monthly Retail Sales & Profit Trend (2014–2017)", fontsize=14, fontweight="bold", pad=12)
    ax1.set_ylabel("Sales ($)", fontsize=10)
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    colors = ["#2e8b57" if v >= 0 else "#c0392b" for v in df["total_profit"]]
    ax2.bar(df["order_month_dt"], df["total_profit"], width=22, color=colors, alpha=0.88)
    ax2.axhline(0, color="#333333", linewidth=0.8)
    ax2.set_ylabel("Profit ($)", fontsize=10)
    ax2.set_xlabel("Order Month", fontsize=10)
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_subcategory_and_region(sub_df: pd.DataFrame, reg_df: pd.DataFrame, out_path: Path) -> None:
    sub_df = sub_df.copy()
    sub_df["total_profit"] = sub_df["total_profit"].astype(float)
    sub_df = sub_df.sort_values("total_profit", ascending=True)

    reg_df = reg_df.copy()
    reg_df["total_sales"] = reg_df["total_sales"].astype(float)
    reg_df["total_profit"] = reg_df["total_profit"].astype(float)
    reg_df = reg_df.sort_values("total_profit", ascending=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1.35, 1]})
    fig.patch.set_facecolor("white")

    colors = ["#2e8b57" if v >= 0 else "#c0392b" for v in sub_df["total_profit"]]
    bars = ax1.barh(sub_df["sub_category"], sub_df["total_profit"], color=colors, alpha=0.9)
    ax1.axvline(0, color="#333333", linewidth=0.9)
    ax1.set_title("Total Profit by Sub-Category", fontsize=12.5, fontweight="bold", pad=10)
    ax1.set_xlabel("Total Profit ($)")
    ax1.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for bar, val in zip(bars, sub_df["total_profit"]):
        ha = "left" if val >= 0 else "right"
        offset = 900 if val >= 0 else -900
        label = f"${val:,.0f}" if val >= 0 else f"-${abs(val):,.0f}"
        ax1.text(val + offset, bar.get_y() + bar.get_height() / 2, label, va="center", ha=ha, fontsize=7.5)

    ax1.set_xlim(sub_df["total_profit"].min() * 1.72, sub_df["total_profit"].max() * 1.24)
    ax1.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, pos: f"${v:,.0f}" if v >= 0 else f"-${abs(v):,.0f}"))

    x = range(len(reg_df))
    w = 0.36
    b1 = ax2.bar([i - w / 2 for i in x], reg_df["total_sales"], width=w, color="#1f4e78", label="Sales")
    b2 = ax2.bar([i + w / 2 for i in x], reg_df["total_profit"], width=w, color="#2e8b57", label="Profit")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(reg_df["region"], fontsize=10)
    ax2.set_title("Sales & Profit by Region", fontsize=12.5, fontweight="bold", pad=10)
    ax2.set_ylabel("Amount ($)")
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.legend(frameon=False)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    for bar in b2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 10000, f"${h/1000:,.0f}k", ha="center", va="bottom", fontsize=8, color="#1e5631")

    fig.suptitle("Profitability Breakdown: Sub-Categories & Regions", fontsize=14, fontweight="bold", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_discount_impact(df: pd.DataFrame, out_path: Path) -> None:
    df = df.copy()
    df["discount_pct"] = (df["discount"].astype(float) * 100).round(0).astype(int)
    df["total_profit"] = df["total_profit"].astype(float)
    df["profit_margin_pct"] = df["profit_margin_pct"].astype(float)

    labels = [f"{d}%" for d in df["discount_pct"]]
    x = range(len(df))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.8), sharex=True)
    fig.patch.set_facecolor("white")

    colors = ["#2e8b57" if v >= 0 else "#c0392b" for v in df["total_profit"]]
    bars = ax1.bar(x, df["total_profit"], color=colors, alpha=0.9)
    ax1.axhline(0, color="#333333", linewidth=0.9)
    ax1.set_title("Impact of Discount Rate on Total Profit & Profit Margin", fontsize=14, fontweight="bold", pad=12)
    ax1.set_ylabel("Total Profit ($)")
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for bar, val in zip(bars, df["total_profit"]):
        va = "bottom" if val >= 0 else "top"
        offset = 5000 if val >= 0 else -6000
        label = f"${val/1000:,.0f}k" if val >= 0 else f"-${abs(val)/1000:,.0f}k"
        ax1.text(bar.get_x() + bar.get_width() / 2, val + offset, label, ha="center", va=va, fontsize=8)

    ax1.set_ylim(df["total_profit"].min() * 1.55, df["total_profit"].max() * 1.18)
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, pos: f"${v:,.0f}" if v >= 0 else f"-${abs(v):,.0f}"))

    ax2.plot(x, df["profit_margin_pct"], color="#1f4e78", marker="o", linewidth=2.2, markersize=6)
    ax2.axhline(0, color="#c0392b", linestyle="--", linewidth=1)
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(labels, fontsize=9.5)
    ax2.set_xlabel("Discount Level")
    ax2.set_ylabel("Profit Margin (%)")
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    conn = db.get_connection(include_db=True)
    try:
        with conn.cursor() as cur:
            for stmt in split_statements(VIEWS_SQL.read_text(encoding="utf-8")):
                cur.execute(stmt)
        conn.commit()

        with conn.cursor() as cur:
            cur.execute("SHOW FULL TABLES WHERE Table_type = 'VIEW'")
            views = [row[0] for row in cur.fetchall()]
        print("=== STAGE 5: SQL VIEWS CREATED ===")
        for v in views:
            print(f"  - {v}")

        monthly_df = fetch_df(conn, "SELECT * FROM vw_monthly_sales ORDER BY order_month")
        subcat_df = fetch_df(conn, "SELECT * FROM vw_category_profit")
        region_df = fetch_df(conn, "SELECT * FROM vw_region_performance")
        discount_df = fetch_df(conn, "SELECT * FROM vw_discount_impact ORDER BY discount")

        c1 = CHARTS_DIR / "01_monthly_sales_profit.png"
        c2 = CHARTS_DIR / "02_category_region_profit.png"
        c3 = CHARTS_DIR / "03_discount_vs_profit.png"

        plot_monthly_trend(monthly_df, c1)
        plot_subcategory_and_region(subcat_df, region_df, c2)
        plot_discount_impact(discount_df, c3)

        print("\n=== CHARTS SAVED ===")
        for c in (c1, c2, c3):
            print(f"  - {c.relative_to(ROOT_DIR)} ({c.stat().st_size:,} bytes)")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
