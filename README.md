# Manufacturing Line Productivity, Downtime and Operational Efficiency Analysis

AnalystLab Africa Experience Lab Internship | Week 8 | Track 1: Data Analytics

**Author:** Divine Okezie Nwaoha

## Overview

This project analyses 38 production batches from a soda bottling line (29 August to 3 September 2024) to measure production efficiency, find the main causes of downtime, and compare operators and products. The data is cleaned in Python, checked with SQL, and presented in a five-page Power BI dashboard.

## Key findings

- Production efficiency is **64.0%** (2,470 min standard / 3,858 min actual).
- Recorded downtime (1,388 min) equals excess production time in all 38 batches.
- Five causes account for **80.4%** of downtime: machine adjustment, machine failure, inventory shortage, batch change and batch coding error.
- Operator-related factors (per the Downtime Factors table) account for 776 min (55.9%).
- Operator efficiency ranges from 60.9% to 66.8%, but batch counts and product mixes differ, so operators are not ranked.
- With 38 batches over 5 days, all findings are descriptive, not conclusive.

## Definitions

| Measure | Definition |
|---|---|
| Actual duration | End time minus start time in minutes (+24 h if the batch crosses midnight) |
| Excess time | Actual duration minus the product's minimum batch time |
| Production efficiency | Total standard time / total actual time x 100 |
| Operator-related downtime | Downtime for factors flagged Operator Error = Yes |

## Repository structure

```
.
├── README.md
├── data/
│   ├── raw/        Manufacturing_Line_Productivity.xlsx, data_dictionary_mlp.csv
│   └── cleaned/    fact_batch.csv, fact_downtime_long.csv, dim_products.csv, dim_downtime_factors.csv
├── scripts/
│   ├── 01_data_prep.py        load, clean, unpivot, join, export
│   ├── 02_analysis.py         efficiency, downtime, operator and product analysis
│   ├── 03a_setup_database.sql MySQL tables
│   └── 03b_kpi_queries.sql    KPI queries
├── dashboard/      Week8_Manufacturing_Dashboard.pbix and PDF export
├── report/         Analytical report
└── presentation/   Dashboard presentation
```

## Data preparation

1. Loaded the four workbook tables and fixed the two-row header in Line downtime.
2. Unpivoted Line downtime from wide to long (one row per batch and downtime factor).
3. Calculated actual duration, handling the batch that crosses midnight.
4. Joined batches to products and to the downtime factors.
5. Checked for duplicates, missing values and unmatched IDs (none found).

**Assumptions:** blank downtime cells mean no downtime was recorded for that factor; downtime is not added to actual duration because elapsed time already includes it; batch 422148 has a likely date entry error (durations are unaffected).

## How to run

Requirements: Python 3 with `pandas`, `numpy` and `openpyxl`; MySQL 8.0 (optional); Power BI Desktop.

1. Put the raw files in `data/raw/`.
2. In `scripts/01_data_prep.py`, set `SRC` and `OUT` to your local paths, then run it to create the cleaned CSVs.
3. In `scripts/02_analysis.py`, set `D` to the cleaned folder and run it to reproduce every figure.
4. Optional: run `03a_setup_database.sql`, import the CSVs, then run `03b_kpi_queries.sql`.
5. Open the `.pbix` in Power BI Desktop and refresh. If the CSV paths differ, update them under Transform data.

## Dashboard pages

1. Production Overview
2. Downtime Analysis
3. Operator Performance
4. Product Performance
5. Findings and Recommendations

## Limitations

- Small sample: 38 batches, 5 production days, four operators, six products.
- Operator and product effects cannot be separated.
- Emergency stop has no recorded minutes, and the blank-means-none assumption is unverified.
- Recorded downtime equals excess time in every batch, which may reflect how it was recorded.

## Tools

Python (pandas), SQL (MySQL), Power BI (Power Query, DAX).
