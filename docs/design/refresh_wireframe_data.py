"""Refresh data-backed design mockup states; not app implementation."""
from pathlib import Path
import json, sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.preprocess import load_data
from src.metrics import select_scope, group_summary, town_ranking, annual_trend, relative_change

def records(df):
    return df.astype(object).where(pd.notna(df), None).to_dict("records")

def state(df, name, year, flat_type, town):
    national = select_scope(df, years=[year], flat_types=[flat_type])
    scoped = select_scope(national, towns=None if town is None else [town])
    compare = select_scope(df, years=[year], towns=None if town is None else [town], flat_types=["3 ROOM","4 ROOM","5 ROOM"])
    rank = town_ranking(national)
    all_towns = group_summary(national, "town")
    trend = annual_trend(select_scope(df, flat_types=[flat_type]))
    groups = []
    for item in records(group_summary(compare,"flat_type")):
        values=compare.loc[compare.flat_type.eq(item["flat_type"]),"price_per_sqm"]
        inner=values.loc[values.between(item["q1"]-1.5*item["iqr"],item["q3"]+1.5*item["iqr"])]
        item["whisker_low"]=float(inner.min())
        item["whisker_high"]=float(inner.max())
        groups.append(item)
    lease=group_summary(scoped,"lease_band_start")
    band=lease.loc[lease["lease_band_start"].isin([60,80])] if len(lease) else lease
    mapping={r["lease_band_start"]:r for r in records(band)}
    delta=relative_change(mapping[80]["median"],mapping[60]["median"]) if 60 in mapping and 80 in mapping else None
    points=scoped.sample(min(3000,len(scoped)),random_state=42).sort_values("source_row") if len(scoped) else scoped
    domain=[float(scoped.remaining_lease_years.min()),float(scoped.remaining_lease_years.max()),float(scoped.price_per_sqm.min()),float(scoped.price_per_sqm.max())] if len(scoped) else None
    top=scoped.sort_values(["resale_price","source_row"],ascending=[False,True]).head(5)
    tr=trend.set_index("year") if len(trend) else trend
    prev=tr.loc[year-1,"median"] if year-1 in tr.index else None
    current=tr.loc[year,"median"] if year in tr.index else None
    return dict(name=name,year=year,flat_type=flat_type,town=town or "ALL TOWNS",national_n=len(national),scoped_n=len(scoped),rank=records(rank),observed_towns=len(all_towns),
         trend=records(trend),trend_previous=prev,trend_current=current,trend_change=relative_change(current,prev) if prev is not None and current is not None else None,
         compare_n=len(compare),compare=groups,lease=records(band),lease_delta=delta,points=np.round(points[["remaining_lease_years","price_per_sqm"]].to_numpy(),2).tolist(),domain=domain,
         details=records(top[["month","block","street_name","storey_range","floor_area_sqm","flat_model","remaining_lease","resale_price","price_per_sqm","source_row"]]))

def main():
    df=load_data()
    states=[state(df,"W01 · Initial overview",2026,"4 ROOM",None),state(df,"W02 · Tampines selected",2026,"4 ROOM","TAMPINES"),state(df,"W03 · Central Area selected",2026,"4 ROOM","CENTRAL AREA"),state(df,"W04 · No records in focus",2026,"1 ROOM","TAMPINES")]
    path=ROOT/"docs"/"WIREFRAMES.html"
    s=path.read_text(encoding="utf-8")
    a="/* BEGIN VERIFIED DATA */";b="/* END VERIFIED DATA */"
    payload=json.dumps(states,ensure_ascii=False,separators=(",",":"),allow_nan=False,default=lambda v:v.item())
    start=s.index(a)+len(a);end=s.index(b)
    path.write_text(s[:start]+"\nconst states="+payload+";\n"+s[end:],encoding="utf-8")
    print("Refreshed four design states from frozen snapshot; not app code.")

if __name__=="__main__":
    main()
