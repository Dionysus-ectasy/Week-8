"""
Week 8 - Manufacturing Line Productivity | Data Preparation (Track 1: Data Analytics)
Reads the source workbook, cleans/validates, reshapes Line Downtime (wide -> long),
joins tables and exports CSVs for Power BI / SQL.
"""
import pandas as pd, numpy as np, datetime as dt
from pathlib import Path

SRC = Path("/mnt/user-data/uploads/Manufacturing_Line_Productivity.xlsx")
OUT = Path("/mnt/user-data/outputs/cleaned_data"); OUT.mkdir(parents=True, exist_ok=True)

# ---------- 1. Load ----------
lp   = pd.read_excel(SRC, sheet_name="Line productivity")
prod = pd.read_excel(SRC, sheet_name="Products")
fac  = pd.read_excel(SRC, sheet_name="Downtime factors")
ld_raw = pd.read_excel(SRC, sheet_name="Line downtime", header=None)

# ---------- 2. Line downtime: fix 2-row header, then unpivot ----------
ld = ld_raw.iloc[2:].copy()                         # row0 = 'Downtime factor' label, row1 = factor IDs
ld.columns = ["Batch"] + [int(float(c)) for c in ld_raw.iloc[1, 1:]]
ld["Batch"] = ld["Batch"].astype(int)
ld_long = ld.melt(id_vars="Batch", var_name="Factor", value_name="Downtime_Min")
ld_long["Factor"] = ld_long["Factor"].astype(int)
# ASSUMPTION: blank = no downtime recorded for that factor -> keep only recorded (non-null) rows
ld_long = ld_long.dropna(subset=["Downtime_Min"]).astype({"Downtime_Min": float})
ld_long = ld_long.sort_values(["Batch", "Factor"]).reset_index(drop=True)

# ---------- 3. Times: handle Excel artefact + midnight crossing ----------
def to_time(v):
    if isinstance(v, dt.datetime): return v.time()      # e.g. 1900-01-01 01:05:00 -> 01:05
    if isinstance(v, dt.time):     return v
    return pd.to_datetime(str(v)).time()
lp["Start Time"] = lp["Start Time"].map(to_time)
lp["End Time"]   = lp["End Time"].map(to_time)
mins = lambda t: t.hour * 60 + t.minute + t.second / 60
lp["Start_Min"] = lp["Start Time"].map(mins)
lp["End_Min"]   = lp["End Time"].map(mins)
lp["Crosses_Midnight"] = lp["End_Min"] < lp["Start_Min"]
lp["Actual_Min"] = np.where(lp["Crosses_Midnight"], lp["End_Min"] + 1440 - lp["Start_Min"],
                            lp["End_Min"] - lp["Start_Min"])

# ---------- 4. Integrity checks ----------
checks = {
    "batch rows": len(lp),
    "duplicate batch IDs": int(lp["Batch"].duplicated().sum()),
    "null cells in Line productivity": int(lp.isna().sum().sum()),
    "batches in productivity not in downtime": sorted(set(lp.Batch) - set(ld["Batch"])),
    "batches in downtime not in productivity": sorted(set(ld["Batch"]) - set(lp.Batch)),
    "products not in Products table": sorted(set(lp.Product) - set(prod.Product)),
    "factor IDs not in Factors table": sorted(set(ld_long.Factor) - set(fac.Factor)),
    "negative/zero durations": int((lp.Actual_Min <= 0).sum()),
    "batches crossing midnight": int(lp.Crosses_Midnight.sum()),
    "batches with zero recorded downtime": int((~lp.Batch.isin(ld_long.Batch)).sum()),
    "blank downtime cells (wide table)": int(ld.drop(columns="Batch").isna().sum().sum()),
}
for k, v in checks.items(): print(f"{k:45s}{v}")

# ---------- 5. Build analytical tables ----------
fact_batch = (lp.merge(prod, on="Product", how="left")
                .rename(columns={"Min batch time": "Min_Batch_Min"}))
fact_batch["Excess_Min"] = fact_batch["Actual_Min"] - fact_batch["Min_Batch_Min"]
fact_batch["Efficiency_Pct"] = fact_batch["Min_Batch_Min"] / fact_batch["Actual_Min"] * 100
dt_by_batch = ld_long.groupby("Batch")["Downtime_Min"].sum().rename("Recorded_Downtime_Min")
fact_batch = fact_batch.merge(dt_by_batch, on="Batch", how="left")
fact_batch["Recorded_Downtime_Min"] = fact_batch["Recorded_Downtime_Min"].fillna(0)
fact_batch["Downtime_Minus_Excess"] = fact_batch["Recorded_Downtime_Min"] - fact_batch["Excess_Min"]

downtime_long = (ld_long.merge(fac, on="Factor", how="left")
                        .merge(fact_batch[["Batch","Date","Product","Operator","Flavor","Size"]], on="Batch", how="left"))
downtime_long = downtime_long.rename(columns={"Description":"Factor_Description","Operator Error":"Operator_Error"})

fact_batch_out = fact_batch.drop(columns=["Start_Min","End_Min"])
fact_batch_out.to_csv(OUT/"fact_batch.csv", index=False)
downtime_long.to_csv(OUT/"fact_downtime_long.csv", index=False)
prod.to_csv(OUT/"dim_products.csv", index=False)
fac.to_csv(OUT/"dim_downtime_factors.csv", index=False)
print("\nExported:", [p.name for p in OUT.glob("*.csv")])
