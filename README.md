# 🛒 E-commerce Sales Analytics

> End-to-end data analysis project covering revenue trends, customer cohort retention, RFM segmentation, and channel performance for a simulated Indian e-commerce platform.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python) ![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas) ![SQL](https://img.shields.io/badge/SQL-PostgreSQL-336791?logo=postgresql) ![Matplotlib](https://img.shields.io/badge/Matplotlib-3.x-11557c)

---

## 📌 Project Overview

This project simulates a real-world analytics workflow for an e-commerce business, covering data engineering, exploratory analysis, statistical modelling, and business insight generation.

| Metric | Value |
|--------|-------|
| Orders analysed | 34,820 |
| Customers | 5,000 |
| Products | 120 across 5 categories |
| Sessions tracked | 68,400 |
| Period | Jan–Dec 2024 |

---

## 🗂 Project Structure

```
ecommerce-analytics/
├── data/
│   ├── customers.csv        # Customer profiles, segments, device types
│   ├── products.csv         # Product catalogue with pricing & margins
│   ├── orders.csv           # Order-level data with channel & status
│   ├── order_items.csv      # Line-item breakdown per order
│   └── sessions.csv         # Web session data with bounce & conversion flags
├── notebooks/
│   └── EDA.ipynb            # Exploratory data analysis walkthrough
├── src/
│   └── analysis.py          # Reusable analysis & plotting functions
├── sql/
│   └── analysis_queries.sql # Key SQL queries (PostgreSQL compatible)
├── reports/
│   ├── monthly_revenue.png
│   ├── category_donut.png
│   └── cohort_retention.png
├── generate_dataset.py      # Synthetic data generator (reproducible seed)
└── README.md
```

---

## 🔍 Key Analyses

### 1. Revenue Trend Analysis
- Monthly revenue vs target tracking
- Q4 seasonality decomposition (Nov peak: +45% above average)
- YoY category growth comparison

### 2. Customer Cohort & Retention
- Month-1 retention: **42%** → drops to **18%** by Month 3
- Cohort heatmap reveals churn acceleration after second purchase
- Recommendation: post-purchase email sequence targeting M2–M3 window

### 3. RFM Segmentation
Customers scored on Recency, Frequency, Monetary value and bucketed into:
`Champions` · `Loyal` · `New Customers` · `At Risk` · `Needs Attention`

### 4. Channel Performance
| Channel | Revenue Share | Avg Order Value |
|---------|:---:|:---:|
| Organic | 36% | ₹485 |
| Paid    | 32% | ₹510 |
| Email   | 21% | ₹532 |
| Direct  | 11% | ₹468 |

### 5. Conversion Funnel
Sessions → Product Views → Add to Cart → Checkout → Orders  
Overall conversion: **3.84%** (Desktop: 5.2% vs Mobile: 2.1%)

---

## 🛠 Tech Stack

| Layer | Tools |
|-------|-------|
| Data generation | Python, NumPy, Faker |
| Data wrangling | Pandas, NumPy |
| SQL analysis | PostgreSQL, SQLite |
| Visualisation | Matplotlib, Seaborn |
| Notebook | Jupyter |

---

## 🚀 Getting Started

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/ecommerce-analytics.git
cd ecommerce-analytics

# Install dependencies
pip install pandas numpy matplotlib seaborn jupyter

# Generate the dataset
python generate_dataset.py

# Run the analysis
python src/analysis.py

# Open the notebook
jupyter notebook notebooks/EDA.ipynb
```

---

## 💡 Business Insights

1. **Revenue growth is AOV-led** — orders grew 11% but revenue grew 18%, meaning customers are spending more per visit.
2. **Mobile conversion gap** — 61% of sessions are mobile but only 38% of revenue; a ₹3.4L annual opportunity.
3. **Email has the best ROI** — ₹4.20 return per ₹1 spent, 3× better than paid search.
4. **Beauty is the fastest-growing category** — 34% YoY with 68% gross margin; a strategic expansion target.
5. **Q4 drives 34% of annual revenue** — Black Friday weekend alone accounts for 7.6% of yearly total.

---

## 📄 Dataset Schema

<details>
<summary>customers.csv</summary>

| Column | Type | Description |
|--------|------|-------------|
| customer_id | str | Unique identifier (C00001…) |
| segment | str | New / Returning / VIP |
| city | str | Indian metro city |
| device | str | Mobile / Desktop / Tablet |
| signup_date | date | Account creation date |
| email_opt_in | bool | Marketing email consent |

</details>

<details>
<summary>orders.csv</summary>

| Column | Type | Description |
|--------|------|-------------|
| order_id | str | Unique order (O0000001…) |
| customer_id | str | FK → customers |
| order_date | date | Date of order |
| order_hour | int | Hour of day (0–23) |
| channel | str | Organic / Paid / Email / Direct |
| status | str | Delivered / Shipped / Returned / Cancelled |
| subtotal | float | Pre-discount amount |
| discount | float | Discount applied |
| shipping_fee | float | Shipping charge |
| total_amount | float | Final amount paid |
| payment_method | str | UPI / Credit Card / Debit Card / Wallet / COD |

</details>

---

*Dataset is fully synthetic and generated with a fixed random seed for reproducibility.*
