"""Week 8 - Core analysis: efficiency, downtime, operator & product views."""
import pandas as pd, numpy as np
from pathlib import Path
D = Path("/mnt/user-data/outputs/cleaned_data")
fb = pd.read_csv(D/"fact_batch.csv"); dl = pd.read_csv(D/"fact_downtime_long.csv")
pd.set_option("display.width", 250); pd.set_option("display.float_format", "{:.1f}".format)

def eff(g):  # total standard / total actual * 100
    return g.Min_Batch_Min.sum() / g.Actual_Min.sum() * 100

print("== OVERALL ==")
print(dict(batches=len(fb), actual=fb.Actual_Min.sum(), standard=fb.Min_Batch_Min.sum(),
           excess=fb.Excess_Min.sum(), efficiency=eff(fb), recorded_dt=fb.Recorded_Downtime_Min.sum(),
           avg_actual=fb.Actual_Min.mean(), median_actual=fb.Actual_Min.median()))

print("\n== BY FACTOR ==")
f = (dl.groupby(["Factor","Factor_Description","Operator_Error"])
       .agg(Minutes=("Downtime_Min","sum"), Occurrences=("Batch","nunique"), Avg_Min=("Downtime_Min","mean"))
       .reset_index().sort_values("Minutes", ascending=False))
f["Pct"] = f.Minutes / f.Minutes.sum() * 100; f["CumPct"] = f.Pct.cumsum()
print(f.to_string(index=False))

print("\n== OPERATOR-RELATED vs NOT ==")
o = dl.groupby("Operator_Error").Downtime_Min.agg(["sum","count"]); o["pct"]=o["sum"]/o["sum"].sum()*100; print(o)

print("\n== BY OPERATOR ==")
op = fb.groupby("Operator").apply(lambda g: pd.Series(dict(
    Batches=len(g), Avg_Actual=g.Actual_Min.mean(), Avg_Excess=g.Excess_Min.mean(),
    Efficiency=eff(g), Recorded_DT=g.Recorded_Downtime_Min.sum(), DT_per_batch=g.Recorded_Downtime_Min.mean(),
    Products=", ".join(sorted(g.Product.unique())))), include_groups=False)
opdt = dl[dl.Operator_Error=="Yes"].groupby("Operator").Downtime_Min.sum().rename("OpErr_DT")
op = op.join(opdt).fillna(0); op["OpErr_per_batch"]=op.OpErr_DT/op.Batches; print(op.to_string())

print("\n== OPERATOR x OPERATOR-ERROR FACTOR (minutes) ==")
print(dl[dl.Operator_Error=="Yes"].pivot_table(index="Operator", columns="Factor_Description",
      values="Downtime_Min", aggfunc="sum", fill_value=0).to_string())
print("\n== OPERATOR x PRODUCT (batches) ==")
print(pd.crosstab(fb.Operator, fb.Product).to_string())

print("\n== BY PRODUCT ==")
pr = fb.groupby("Product").apply(lambda g: pd.Series(dict(
    Batches=len(g), Min_Batch=g.Min_Batch_Min.iloc[0], Avg_Actual=g.Actual_Min.mean(),
    Avg_Excess=g.Excess_Min.mean(), Efficiency=eff(g), Recorded_DT=g.Recorded_Downtime_Min.sum())), include_groups=False)
print(pr.to_string())
print("\n== PRODUCT x FACTOR (minutes) ==")
print(dl.pivot_table(index="Product", columns="Factor_Description", values="Downtime_Min", aggfunc="sum", fill_value=0).to_string())

print("\n== DOWNTIME vs EXCESS ==")
print("corr:", fb[["Recorded_Downtime_Min","Excess_Min"]].corr().iloc[0,1])
print("batches where downtime > excess:", (fb.Downtime_Minus_Excess>0).sum(), "| < excess:", (fb.Downtime_Minus_Excess<0).sum(), "| equal:", (fb.Downtime_Minus_Excess==0).sum())
print("excess<0 batches:", (fb.Excess_Min<0).sum())
print(fb[["Batch","Product","Operator","Actual_Min","Min_Batch_Min","Excess_Min","Efficiency_Pct","Recorded_Downtime_Min","Downtime_Minus_Excess"]].to_string(index=False))
print("\n== Top 'significantly longer' (excess >= 40 min / >=+50%) ==")
print(fb[(fb.Excess_Min/fb.Min_Batch_Min)>=0.5][["Batch","Product","Operator","Actual_Min","Min_Batch_Min","Excess_Min"]].to_string(index=False))
print("\n== BY DATE ==")
print(fb.groupby("Date").apply(lambda g: pd.Series(dict(B=len(g),Eff=eff(g),DT=g.Recorded_Downtime_Min.sum())), include_groups=False))
