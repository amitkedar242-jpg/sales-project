import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

# ── Config ──────────────────────────────────────────────────────────────────
N_CUSTOMERS   = 5_000
N_PRODUCTS    = 120
N_ORDERS      = 34_820
START_DATE    = datetime(2024, 1, 1)
END_DATE      = datetime(2024, 12, 31)

CATEGORIES = {
    "Electronics": 0.38,
    "Apparel":     0.24,
    "Home":        0.20,
    "Beauty":      0.11,
    "Other":       0.07,
}

CHANNELS = {
    "Organic":  0.36,
    "Paid":     0.32,
    "Email":    0.21,
    "Direct":   0.11,
}

PRICE_RANGES = {
    "Electronics": (25, 800),
    "Apparel":     (15, 150),
    "Home":        (20, 250),
    "Beauty":      (8,  80),
    "Other":       (5,  60),
}

MARGIN_RANGES = {
    "Electronics": (0.28, 0.45),
    "Apparel":     (0.42, 0.62),
    "Home":        (0.30, 0.48),
    "Beauty":      (0.55, 0.75),
    "Other":       (0.35, 0.60),
}

PRODUCT_NAMES = {
    "Electronics": [
        "4K Smart TV 55\"", "Wireless ANC Headphones", "Laptop Stand Adjustable",
        "Mechanical Keyboard RGB", "USB-C Hub 7-in-1", "Webcam 1080p HD",
        "Bluetooth Speaker Portable", "Smart Watch Series 5", "Gaming Mouse",
        "Noise Cancelling Earbuds", "LED Desk Lamp Smart", "External SSD 1TB",
    ],
    "Apparel": [
        "Running Shoes Pro", "Yoga Mat Premium", "Denim Jacket Classic",
        "Merino Wool Sweater", "Compression Leggings", "Waterproof Windbreaker",
        "Bamboo T-Shirt 3-Pack", "Ankle Socks 6-Pack", "Baseball Cap Unisex",
        "Canvas Tote Bag", "Athletic Shorts", "Fleece Hoodie",
    ],
    "Home": [
        "Instant Pot 8qt", "Air Fryer XL", "Bamboo Cutting Board Set",
        "Cast Iron Skillet 12\"", "Robot Vacuum Lite", "Aroma Diffuser",
        "Blackout Curtains Pair", "Memory Foam Pillow", "Dish Rack Stainless",
        "Compost Bin Kitchen", "LED String Lights", "Shower Caddy Adjustable",
    ],
    "Beauty": [
        "Vitamin C Serum", "SPF 50 Sunscreen", "Hyaluronic Acid Moisturiser",
        "Retinol Night Cream", "Jade Face Roller", "Bamboo Charcoal Masks 10pk",
        "Rose Hip Face Oil", "Collagen Eye Patches", "Argan Hair Oil",
        "Vegan Lip Balm 4pk",
    ],
    "Other": [
        "Reusable Water Bottle", "Foam Roller", "Resistance Bands Set",
        "Meditation Cushion", "Desk Organiser", "Stainless Steel Straw Set",
        "Travel Packing Cubes", "Motivational Planner 2024",
    ],
}

# ── Helpers ──────────────────────────────────────────────────────────────────
def weighted_choice(d):
    keys, weights = zip(*d.items())
    return random.choices(keys, weights=weights, k=1)[0]

def random_date(start, end):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))

# seasonal multiplier: peak in Nov-Dec, dip in Jan-Feb
def seasonal_weight(dt):
    m = dt.month
    return {1:0.7,2:0.75,3:0.85,4:0.90,5:0.95,6:0.92,
            7:0.93,8:0.95,9:0.97,10:1.05,11:1.45,12:1.10}[m]

# ── Customers ────────────────────────────────────────────────────────────────
print("Generating customers...")
segments = np.random.choice(["New","Returning","VIP"], N_CUSTOMERS, p=[0.45,0.40,0.15])
customers = pd.DataFrame({
    "customer_id":   [f"C{str(i).zfill(5)}" for i in range(1, N_CUSTOMERS+1)],
    "segment":       segments,
    "city":          np.random.choice(
        ["Mumbai","Delhi","Bangalore","Hyderabad","Chennai","Pune","Kolkata","Ahmedabad"],
        N_CUSTOMERS, p=[0.20,0.18,0.16,0.12,0.10,0.09,0.08,0.07]
    ),
    "device":        np.random.choice(["Mobile","Desktop","Tablet"], N_CUSTOMERS, p=[0.61,0.31,0.08]),
    "signup_date":   [random_date(datetime(2020,1,1), END_DATE).date() for _ in range(N_CUSTOMERS)],
    "email_opt_in":  np.random.choice([True, False], N_CUSTOMERS, p=[0.68,0.32]),
})
customers.to_csv("/home/claude/ecommerce-analytics/data/customers.csv", index=False)
print(f"  {len(customers):,} customers written.")

# ── Products ─────────────────────────────────────────────────────────────────
print("Generating products...")
rows = []
for cat, names in PRODUCT_NAMES.items():
    for name in names:
        lo, hi = PRICE_RANGES[cat]
        mlo, mhi = MARGIN_RANGES[cat]
        price = round(random.uniform(lo, hi), 2)
        rows.append({
            "product_id":    f"P{str(len(rows)+1).zfill(4)}",
            "product_name":  name,
            "category":      cat,
            "price":         price,
            "cost":          round(price * (1 - random.uniform(mlo, mhi)), 2),
            "gross_margin":  round(random.uniform(mlo, mhi), 4),
            "is_active":     True,
            "launch_date":   random_date(datetime(2022,1,1), datetime(2024,6,1)).date(),
        })

# pad to N_PRODUCTS with generic items
while len(rows) < N_PRODUCTS:
    cat = weighted_choice(CATEGORIES)
    lo, hi = PRICE_RANGES[cat]
    mlo, mhi = MARGIN_RANGES[cat]
    price = round(random.uniform(lo, hi), 2)
    rows.append({
        "product_id":    f"P{str(len(rows)+1).zfill(4)}",
        "product_name":  f"{cat} Item {len(rows)}",
        "category":      cat,
        "price":         price,
        "cost":          round(price * (1 - random.uniform(mlo, mhi)), 2),
        "gross_margin":  round(random.uniform(mlo, mhi), 4),
        "is_active":     True,
        "launch_date":   random_date(datetime(2022,1,1), datetime(2024,6,1)).date(),
    })

products = pd.DataFrame(rows)
products.to_csv("/home/claude/ecommerce-analytics/data/products.csv", index=False)
print(f"  {len(products):,} products written.")

# ── Orders ───────────────────────────────────────────────────────────────────
print("Generating orders & order_items...")
order_rows, item_rows = [], []
customer_ids = customers["customer_id"].tolist()

# VIP customers get more orders
seg_map = customers.set_index("customer_id")["segment"].to_dict()

for i in range(1, N_ORDERS+1):
    # seasonal date sampling
    while True:
        dt = random_date(START_DATE, END_DATE)
        if random.random() < seasonal_weight(dt) / 1.5:
            break

    cid = random.choice(customer_ids)
    channel = weighted_choice(CHANNELS)
    n_items = np.random.choice([1,2,3,4,5], p=[0.50,0.28,0.13,0.06,0.03])

    picked = products.sample(n_items)
    subtotal = 0
    for _, prod in picked.iterrows():
        qty = np.random.choice([1,2,3], p=[0.70,0.22,0.08])
        line = round(prod["price"] * qty, 2)
        subtotal += line
        item_rows.append({
            "order_item_id": f"OI{str(len(item_rows)+1).zfill(7)}",
            "order_id":      f"O{str(i).zfill(7)}",
            "product_id":    prod["product_id"],
            "qty":           qty,
            "unit_price":    prod["price"],
            "line_total":    line,
        })

    discount = round(subtotal * random.choice([0, 0, 0, 0.05, 0.10, 0.15]), 2)
    shipping = 0 if subtotal >= 500 else round(random.uniform(40, 120), 2)

    order_rows.append({
        "order_id":       f"O{str(i).zfill(7)}",
        "customer_id":    cid,
        "order_date":     dt.date(),
        "order_hour":     dt.hour,
        "channel":        channel,
        "status":         np.random.choice(["Delivered","Shipped","Returned","Cancelled"],
                                           p=[0.82,0.10,0.05,0.03]),
        "subtotal":       round(subtotal, 2),
        "discount":       discount,
        "shipping_fee":   shipping,
        "total_amount":   round(subtotal - discount + shipping, 2),
        "payment_method": np.random.choice(["UPI","Credit Card","Debit Card","Wallet","COD"],
                                            p=[0.35,0.28,0.18,0.12,0.07]),
    })

orders = pd.DataFrame(order_rows)
order_items = pd.DataFrame(item_rows)
orders.to_csv("/home/claude/ecommerce-analytics/data/orders.csv", index=False)
order_items.to_csv("/home/claude/ecommerce-analytics/data/order_items.csv", index=False)
print(f"  {len(orders):,} orders written.")
print(f"  {len(order_items):,} order items written.")

# ── Sessions (web traffic) ────────────────────────────────────────────────────
print("Generating sessions...")
N_SESSIONS = 68_400
session_rows = []
for i in range(1, N_SESSIONS+1):
    dt = random_date(START_DATE, END_DATE)
    device = np.random.choice(["Mobile","Desktop","Tablet"], p=[0.61,0.31,0.08])
    session_rows.append({
        "session_id":      f"S{str(i).zfill(8)}",
        "session_date":    dt.date(),
        "device":          device,
        "channel":         weighted_choice(CHANNELS),
        "page_views":      np.random.choice(range(1,15), p=[0.25,0.20,0.15,0.12,0.09,0.06,0.04,0.03,0.02,0.01,0.01,0.01,0.005,0.005]),
        "session_duration_sec": int(np.random.exponential(180)),
        "bounced":         np.random.choice([True,False], p=[0.42,0.58]),
        "converted":       np.random.choice([True,False], p=[0.038,0.962]),
    })
sessions = pd.DataFrame(session_rows)
sessions.to_csv("/home/claude/ecommerce-analytics/data/sessions.csv", index=False)
print(f"  {len(sessions):,} sessions written.")

# ── Summary stats ─────────────────────────────────────────────────────────────
total_rev = orders.loc[orders["status"].isin(["Delivered","Shipped"]), "total_amount"].sum()
print(f"\n✓ Dataset complete.")
print(f"  Total revenue : ₹{total_rev:,.0f}")
print(f"  Avg order val : ₹{orders['total_amount'].mean():,.2f}")
print(f"  Conversion    : {(sessions['converted'].sum()/len(sessions))*100:.2f}%")
