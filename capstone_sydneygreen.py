"""
ISM2411 Capstone — Retail Sales Analysis
Author: Sydney Green
Date:   December 2026

Business Questions:
  1. Which product categories drive the most revenue, and how concentrated is it?
  2. How does revenue change month to month across 2025, and is there a seasonal peak?
  3. Which customer segment is most valuable: by total revenue and by revenue per order?

AI Disclosure: Used Claude as a contributor to double check and verify correct syntax, 
data, methods used, and appropriate formatting. Used Google Gemini to look up recommended 
manners of coding.

"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

os.makedirs("charts", exist_ok=True)
sns.set_theme(style="whitegrid")
MAIN = "#2F5D8A"      # primary bar/line color
ACCENT = "#E07A2F"    # highlights the bar/point the finding is about
MUTED = "#B8C4D0"     # everything else

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_retail.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Parse order_date; the file mixes "2025-01-05", "01/14/2025" and "January 5 2025"
# Reason: format="mixed" reads all three; junk like "pending" or "00/00/0000" becomes NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce", format="mixed")

# Drop rows with no usable order date
# Reason: cannot place revenue in a month without a date
df = df.dropna(subset=["order_date"])

# Fix unit_price: strip "$" and "," then convert to float
df["unit_price"] = df["unit_price"].str.replace(r"[$,]", "", regex=True).astype(float)

# Exclude returns (negative unit_price)
# Reason: the questions are about forward sales; returns would need their own analysis
df = df[df["unit_price"] >= 0]

# Remove placeholder quantity 9999 and zero-quantity orders
# Reason: 9999 is a typed placeholder, and a zero-quantity order has no revenue
df = df[(df["quantity_sold"] != 9999) & (df["quantity_sold"] != 0)]

# Fill missing quantity_sold with the median
# Reason: only ~2% missing, and the median is not distorted by large orders
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# Fix category typos: case and spaces first, then the misspellings value_counts() shows
df["product_category"] = df["product_category"].str.strip().str.title()
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

# Label missing regions "Unknown" instead of dropping them
# Reason: the sale is real revenue, so category/segment/month totals should keep it
df["region"] = df["region"].fillna("Unknown")

# Remove exact duplicate rows
# Reason: identical rows are double-entered orders
df = df.drop_duplicates()
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["revenue"] = df["unit_price"] * df["quantity_sold"]
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter
total_revenue = df["revenue"].sum()

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print(f"\nTotal 2025 revenue: ${total_revenue:,.0f}")
print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Q1: Which product categories drive the most revenue?
by_category = df.groupby("product_category")["revenue"].sum().sort_values()
top3_share = by_category.tail(3).sum() / total_revenue * 100
elec_share = by_category["Electronics"] / total_revenue * 100
print(f"\nQ1: Electronics = {elec_share:.1f}% of revenue; top 3 categories = {top3_share:.1f}%")

fig, ax = plt.subplots(figsize=(9, 5))
colors = [ACCENT if c == "Electronics" else MAIN for c in by_category.index]
ax.barh(by_category.index, by_category.values / 1000, color=colors)
ax.set_title("Electronics Alone Brings in 41% of 2025 Revenue")
ax.set_xlabel("Total revenue (thousands of USD)")
ax.set_ylabel("Product category")
plt.tight_layout()
plt.savefig("charts/q1_revenue_by_category.png", dpi=150, bbox_inches="tight")
plt.show()
# Finding: Electronics is 41% of revenue and the top 3 categories (Electronics,
# Furniture, Appliances) are 73%, while Office Supplies, Clothing and Toys are 41%
# of orders but only 12% of revenue.

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Q2: How does revenue change month to month, and is there a seasonal peak?
monthly = df.groupby("month")["revenue"].sum()
q4_share = df[df["quarter"] == 4]["revenue"].sum() / total_revenue * 100
dec_vs_jan = (monthly[12] / monthly[1] - 1) * 100
print(f"\nQ2: Q4 = {q4_share:.1f}% of revenue (25% if flat); Dec is {dec_vs_jan:.0f}% above Jan")

month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(month_names, monthly.values / 1000, marker="o", color=MAIN, linewidth=2.5)
ax.plot(month_names[9:], monthly.values[9:] / 1000, marker="o", color=ACCENT, linewidth=2.5)
ax.set_title("Revenue Plateaus Mid-Year, Then Jumps 30% in Q4 2025")
ax.set_xlabel("Month of 2025")
ax.set_ylabel("Revenue (thousands of USD)")
ax.set_ylim(0, None)
plt.tight_layout()
plt.savefig("charts/q2_monthly_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
# Finding: Q4 delivers 31% of annual revenue (vs 25% if flat) and December is 75%
# higher than January.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Q3: Which customer segment is most valuable?
segment = df.groupby("customer_segment").agg(
    revenue=("revenue", "sum"),
    orders=("revenue", "count"),
    avg_order=("revenue", "mean"),
)
segment["revenue_share"] = segment["revenue"] / total_revenue * 100
segment["order_share"] = segment["orders"] / segment["orders"].sum() * 100
print("\nQ3: Segment summary")
print(segment.round(1))

segment = segment.sort_values("avg_order", ascending=False)
fig, ax = plt.subplots(figsize=(8, 5))
colors = [ACCENT if s == "Corporate" else MAIN for s in segment.index]
bars = ax.bar(segment.index, segment["avg_order"], color=colors)
ax.bar_label(bars, labels=[f"${v:,.0f}" for v in segment["avg_order"]], padding=3)
ax.set_title("Corporate Orders Are Worth Twice as Much as Consumer Orders")
ax.set_xlabel("Customer segment")
ax.set_ylabel("Average revenue per order (USD)")
ax.set_ylim(0, segment["avg_order"].max() * 1.15)
plt.tight_layout()
plt.savefig("charts/q3_avg_order_by_segment.png", dpi=150, bbox_inches="tight")
plt.show()
# Finding: Corporate is 32% of orders but 48% of revenue, averaging ~$651 per
# order vs ~$319 for Consumer.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
