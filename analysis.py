"""
E-commerce Sales Analytics
Core analysis module — run individual functions or the full pipeline.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import os

DATA_DIR   = os.path.join(os.path.dirname(__file__), "..", "data")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_data():
    orders      = pd.read_csv(f"{DATA_DIR}/orders.csv",      parse_dates=["order_date"])
    order_items = pd.read_csv(f"{DATA_DIR}/order_items.csv")
    customers   = pd.read_csv(f"{DATA_DIR}/customers.csv",   parse_dates=["signup_date"])
    products    = pd.read_csv(f"{DATA_DIR}/products.csv",    parse_dates=["launch_date"])
    sessions    = pd.read_csv(f"{DATA_DIR}/sessions.csv",    parse_dates=["session_date"])
    return orders, order_items, customers, products, sessions

# ── 1. Monthly Revenue ────────────────────────────────────────────────────────
def monthly_revenue(orders):
    active = orders[orders["status"].isin(["Delivered", "Shipped"])].copy()
    active["month"] = active["order_date"].dt.to_period("M")
    monthly = active.groupby("month")["total_amount"].sum().reset_index()
    monthly["month_label"] = monthly["month"].dt.strftime("%b")
    return monthly

def plot_monthly_revenue(orders):
    df = monthly_revenue(orders)
    fig, ax = plt.subplots(figsize=(12, 5))
    bars = ax.bar(df["month_label"], df["total_amount"] / 1e3,
                  color="#378ADD", width=0.6, zorder=3)
    target = df["total_amount"].mean() / 1e3
    ax.axhline(target, color="#B4B2A9", linestyle="--", linewidth=1.4, label="Avg target")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"₹{x:.0f}K"))
    ax.set_title("Monthly Revenue — 2024", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Month"); ax.set_ylabel("Revenue (₹ thousands)")
    ax.legend(); ax.grid(axis="y", alpha=0.3, zorder=0)
    ax.set_facecolor("#FAFAFA"); fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/monthly_revenue.png", dpi=150)
    plt.close()
    print("  Saved: monthly_revenue.png")
    return df

# ── 2. Category Breakdown ─────────────────────────────────────────────────────
def category_revenue(orders, order_items, products):
    active  = orders[orders["status"].isin(["Delivered","Shipped"])]["order_id"]
    merged  = order_items[order_items["order_id"].isin(active)].merge(products[["product_id","category"]], on="product_id")
    cat_rev = merged.groupby("category")["line_total"].sum().sort_values(ascending=False)
    return cat_rev

def plot_category_donut(orders, order_items, products):
    cat_rev = category_revenue(orders, order_items, products)
    colors  = ["#378ADD","#1D9E75","#EF9F27","#D4537E","#888780"]
    fig, ax = plt.subplots(figsize=(7, 6))
    wedges, texts, autotexts = ax.pie(
        cat_rev, labels=cat_rev.index, autopct="%1.1f%%",
        colors=colors, startangle=140, pctdistance=0.82,
        wedgeprops=dict(width=0.5)
    )
    for t in autotexts: t.set_fontsize(10)
    ax.set_title("Revenue by Category — 2024", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/category_donut.png", dpi=150)
    plt.close()
    print("  Saved: category_donut.png")

# ── 3. Cohort Retention ───────────────────────────────────────────────────────
def cohort_retention(orders, customers):
    active   = orders[orders["status"].isin(["Delivered","Shipped"])].copy()
    active   = active.merge(customers[["customer_id","signup_date"]], on="customer_id")
    active["cohort_month"]  = pd.to_datetime(active["signup_date"]).dt.to_period("M")
    active["order_month"]   = active["order_date"].dt.to_period("M")
    active["month_offset"]  = (active["order_month"] - active["cohort_month"]).apply(lambda x: x.n)
    cohort_sizes = active[active["month_offset"] == 0].groupby("cohort_month")["customer_id"].nunique()
    retention    = active.groupby(["cohort_month","month_offset"])["customer_id"].nunique()
    cohort_pct   = retention.div(cohort_sizes, level="cohort_month").unstack("month_offset")
    cohort_pct   = cohort_pct[[c for c in range(0, 7) if c in cohort_pct.columns]]
    return cohort_pct

def plot_cohort_heatmap(orders, customers):
    df = cohort_retention(orders, customers).iloc[:6]
    fig, ax = plt.subplots(figsize=(10, 5))
    im = ax.imshow(df.values, cmap="Blues", aspect="auto", vmin=0, vmax=1)
    ax.set_xticks(range(df.shape[1]))
    ax.set_xticklabels([f"M+{c}" for c in df.columns])
    ax.set_yticks(range(len(df)))
    ax.set_yticklabels([str(p) for p in df.index])
    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            v = df.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.0%}", ha="center", va="center",
                        color="white" if v > 0.5 else "#333", fontsize=9)
    plt.colorbar(im, ax=ax, format=mtick.PercentFormatter(1))
    ax.set_title("Customer Cohort Retention Heatmap", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Months after first purchase"); ax.set_ylabel("Acquisition cohort")
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/cohort_retention.png", dpi=150)
    plt.close()
    print("  Saved: cohort_retention.png")

# ── 4. KPI Summary ────────────────────────────────────────────────────────────
def kpi_summary(orders, sessions):
    active = orders[orders["status"].isin(["Delivered","Shipped"])]
    return {
        "total_revenue":    round(active["total_amount"].sum(), 2),
        "total_orders":     len(orders),
        "avg_order_value":  round(orders["total_amount"].mean(), 2),
        "conversion_rate":  round(sessions["converted"].mean() * 100, 2),
        "total_sessions":   len(sessions),
        "bounce_rate":      round(sessions["bounced"].mean() * 100, 2),
        "return_rate":      round((orders["status"]=="Returned").mean() * 100, 2),
    }

# ── 5. Channel Performance ────────────────────────────────────────────────────
def channel_performance(orders):
    active = orders[orders["status"].isin(["Delivered","Shipped"])]
    perf   = active.groupby("channel").agg(
        revenue=("total_amount","sum"),
        orders=("order_id","count"),
        aov=("total_amount","mean")
    ).round(2).sort_values("revenue", ascending=False)
    perf["revenue_share"] = (perf["revenue"] / perf["revenue"].sum() * 100).round(1)
    return perf

# ── Run all ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Loading data...")
    orders, order_items, customers, products, sessions = load_data()

    print("Computing KPIs...")
    kpis = kpi_summary(orders, sessions)
    for k, v in kpis.items():
        print(f"  {k}: {v}")

    print("\nChannel performance:")
    print(channel_performance(orders).to_string())

    print("\nGenerating plots...")
    plot_monthly_revenue(orders)
    plot_category_donut(orders, order_items, products)
    plot_cohort_heatmap(orders, customers)
    print("\n✓ All charts saved to /reports/")
