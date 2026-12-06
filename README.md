# ISM2411 Capstone — Retail Sales Analysis

[![Capstone video](https://img.youtube.com/vi/VIDEO_ID/0.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)

**Video:** https://youtu.be/VIDEO_ID  *(TODO: replace VIDEO_ID with the real YouTube ID)*

Sydney Green · ISM2411 Python for Business · December 2026

## How to run it
1. Install the libraries: `pip install pandas matplotlib seaborn`
2. Open a terminal in this folder (the one containing `capstone_sydneygreen.py`).
3. Run `python3 capstone_sydneygreen.py`. It reads `data/capstone_retail.csv`, writes three PNGs to `charts/` and saves `data/clean_data.csv`.

## What it finds (5,000 raw orders, 4,747 after cleaning, $2.03M of 2025 revenue)
1. **Electronics is 41% of revenue**, and the top three categories (Electronics, Furniture, Appliances) are 73%. Office Supplies, Clothing and Toys are 41% of orders but only 12% of revenue.
2. **Q4 delivers 31% of annual revenue** (25% if flat). December revenue is 75% above January.
3. **Corporate customers are 32% of orders but 48% of revenue**, averaging $651 per order vs. $319 for Consumer.

Full write-up: [`Capstone_Report_SydneyGreen.pdf`](Capstone_Report_SydneyGreen.pdf)

## Files
- `capstone_sydneygreen.py` — load, clean, analyze, chart
- `data/` — raw `capstone_retail.csv` and `clean_data.csv`
- `charts/` — one PNG per business question

## AI disclosure
Used Claude as a contributor to double check and verify correct syntax, data, methods used, and appropriate formatting. Used Google Gemini to look up recommended manners of coding. 
