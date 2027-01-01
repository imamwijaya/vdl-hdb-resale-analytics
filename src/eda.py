"""Reproduce FP-07 evidence from the immutable snapshot.

Run: python -m src.eda [--charts] [--write-prepared]
JSON evidence is deterministic. Optional local HTML charts and parquet are
derived, ignored by Git, and can be regenerated from the exact raw snapshot.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.snapshot import ROOT, EXPECTED_COLUMNS, verify_snapshot
from src.preprocess import read_raw, prepare_data
from src.metrics import annual_trend, group_summary, select_scope, town_ranking, task_oracles


def _records(frame: pd.DataFrame) -> list[dict]:
    return frame.astype(object).where(pd.notna(frame), None).to_dict("records")


def _native(value):
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"Unsupported JSON value: {type(value)}")


def numeric_profile(s: pd.Series) -> dict:
    q = s.quantile([.01, .25, .5, .75, .95, .99], interpolation="linear")
    iqr = q.loc[.75] - q.loc[.25]
    low, high = q.loc[.25] - 1.5 * iqr, q.loc[.75] + 1.5 * iqr
    return {
        "n": int(s.size), "minimum": float(s.min()), "maximum": float(s.max()),
        "mean": float(s.mean()), "std_sample": float(s.std()),
        "p01": float(q.loc[.01]), "q1": float(q.loc[.25]), "median": float(q.loc[.5]),
        "q3": float(q.loc[.75]), "p95": float(q.loc[.95]), "p99": float(q.loc[.99]),
        "iqr": float(iqr), "lower_fence": float(low), "upper_fence": float(high),
        "low_iqr_flags": int(s.lt(low).sum()), "high_iqr_flags": int(s.gt(high).sum()),
    }


def build_evidence(raw: pd.DataFrame, df: pd.DataFrame, integrity: dict) -> dict:
    blank = {c: int(raw[c].isna().sum() + raw[c].str.strip().eq("").sum()) for c in EXPECTED_COLUMNS}
    monthly = df.groupby("month", observed=True).size().rename("n").reset_index()
    all_2026 = select_scope(df, years=[2026])
    four = select_scope(df, flat_types=["4 ROOM"])
    four_2026 = select_scope(four, years=[2026])
    tampines = select_scope(four_2026, towns=["TAMPINES"])
    flags = df["lease_approx_delta_months"].abs()
    severe = df.loc[flags.gt(24), ["source_row", "month", "town", "flat_type", "lease_commence_date",
                                   "remaining_lease", "remaining_lease_months", "lease_approx_delta_months"]]
    # Spearman rank correlation computed as Pearson correlation of average ranks
    # (no scipy required). Descriptive only, conditional on the chosen scope.
    pearson = tampines["remaining_lease_months"].corr(tampines["price_per_sqm"])
    spearman = tampines["remaining_lease_months"].rank().corr(tampines["price_per_sqm"].rank())
    expected_months = pd.period_range("2017-01", "2026-12", freq="M").astype(str)
    return {
        "integrity": integrity,
        "source": {"shape": list(raw.shape), "first_month": str(df["month"].min()),
                   "last_month": str(df["month"].max()), "months_observed": int(df["month"].nunique()),
                   "missing_calendar_months": sorted(set(expected_months) - set(df["month"])),
                   "unique_values_raw": {c: int(raw[c].nunique()) for c in EXPECTED_COLUMNS}},
        "quality": {"blank_cells_by_column": blank, "total_blank_cells": sum(blank.values()),
                    "strict_schema_and_type_validation": "PASS",
                    "additional_exact_duplicate_rows": int(raw.duplicated().sum()),
                    "rows_in_exact_duplicate_groups": int(raw.duplicated(keep=False).sum()),
                    "retained_rows": len(df), "removed_rows": len(raw) - len(df),
                    "lease_approx_abs_delta_gt_12_months": int(flags.gt(12).sum()),
                    "lease_approx_abs_delta_gt_24_months": int(flags.gt(24).sum()),
                    "severe_lease_approx_discrepancy": _records(severe),
                    "q4_scope_lease_flags": int(tampines["lease_approx_flag"].sum())},
        "prepared": {"shape": list(df.shape), "derived_columns": [c for c in df.columns if c not in EXPECTED_COLUMNS],
                     "dtypes": {c: str(df[c].dtype) for c in df.columns},
                     "memory_bytes_deep": int(df.memory_usage(deep=True).sum())},
        "numeric_profiles": {c: numeric_profile(df[c]) for c in
                             ("resale_price", "floor_area_sqm", "price_per_sqm", "remaining_lease_months")},
        "annual_all": _records(annual_trend(df)),
        "annual_4room": _records(annual_trend(four)),
        "monthly_counts": _records(monthly),
        "flat_type_summary_2026": _records(group_summary(all_2026, "flat_type")),
        "town_summary_4room_2026": _records(group_summary(four_2026, "town").sort_values("median", ascending=False)),
        "town_ranking_4room_2026_min30": _records(town_ranking(four_2026)),
        "tampines_4room_2026_lease_bands": _records(group_summary(tampines, "lease_band_start")),
        "tampines_4room_2026_relationship": {"n": len(tampines), "pearson_r": float(pearson),
                                           "spearman_rho": float(spearman)},
        "task_oracles": task_oracles(df),
        "limitations": [
            "Raw observations retained; exact duplicate tuples have no unique transaction ID.",
            "IQR outlier flags describe distribution, not confirmed data errors; no removal.",
            "Nominal 99-year lease diagnostic is approximate because exact start date is unavailable; source lease values retained.",
            "Price per m² is calculated at the transaction-record level; median is pooled within the selected scope.",
            "December 2026 reflects the 2027-01-01 retrieval and may be revised.",
            "Transaction shares are conditional on observed records, not housing stock or buyer population.",
            "Associations are descriptive; no causal inference, affordability or prediction.",
        ],
    }


def write_charts(df: pd.DataFrame, evidence: dict, destination: Path) -> None:
    """Offline, self-contained EDA figures; not the final dashboard."""
    import plotly.graph_objects as go
    import plotly.io as pio

    figs = []
    annual = evidence["annual_4room"]
    figs.append(go.Figure(go.Scatter(x=[r["year"] for r in annual], y=[r["median"] for r in annual],
                                    mode="lines+markers")).update_layout(
        title="Annual pooled median · Singapore 4-room", yaxis_title="SGD/m²", xaxis_title="Year"))
    counts = evidence["annual_all"]
    figs.append(go.Figure(go.Bar(x=[r["year"] for r in counts], y=[r["n"] for r in counts])).update_layout(
        title="Observed resale records by year · all flat types", yaxis_title="Records", xaxis_title="Year"))
    town = list(reversed(evidence["town_ranking_4room_2026_min30"]))
    figs.append(go.Figure(go.Bar(y=[r["town"] for r in town], x=[r["median"] for r in town],
                                orientation="h", customdata=[r["n"] for r in town],
                                hovertemplate="%{y}: SGD %{x:,.2f}/m²<br>Records: %{customdata}<extra></extra>"))
                .update_layout(title="2026 4-room · town ranking (n ≥ 30)", xaxis_title="Median SGD/m²", height=760))
    chosen = select_scope(df, years=[2026], towns=["TAMPINES"], flat_types=["3 ROOM", "4 ROOM", "5 ROOM"])
    box = go.Figure()
    for row in evidence["task_oracles"]["Q2"]["groups"]:
        typ, q1, median, q3, iqr = (row[k] for k in ("flat_type", "q1", "median", "q3", "iqr"))
        values = chosen.loc[chosen["flat_type"].eq(typ), "price_per_sqm"]
        inside = values.loc[values.between(q1 - 1.5 * iqr, q3 + 1.5 * iqr)]
        # Explicit precomputed quartiles avoid a chart-library quantile mismatch.
        box.add_trace(go.Box(name=f"{typ} (n={row['n']})", q1=[q1], median=[median], q3=[q3],
                             lowerfence=[float(inside.min())], upperfence=[float(inside.max())],
                             boxpoints=False))
        outliers = values.loc[~values.between(q1 - 1.5 * iqr, q3 + 1.5 * iqr)]
        if not outliers.empty:
            box.add_trace(go.Scatter(x=[f"{typ} (n={row['n']})"] * len(outliers), y=outliers,
                                     mode="markers", name=f"{typ} beyond 1.5 IQR",
                                     marker={"size": 4, "opacity": .4}, showlegend=False))
    box.update_layout(title="Tampines · 2026 price distribution (precomputed quartiles)",
                      yaxis_title="SGD/m²", showlegend=False)
    figs.append(box)
    tampines = select_scope(df, years=[2026], towns=["TAMPINES"], flat_types=["4 ROOM"])
    figs.append(go.Figure(go.Scatter(x=tampines["remaining_lease_years"], y=tampines["price_per_sqm"],
                                    mode="markers", marker={"opacity": .35, "size": 6}))
                .update_layout(title="Tampines 4-room · 2026 · lease versus price (descriptive)",
                               xaxis_title="Remaining lease (years)", yaxis_title="SGD/m²"))
    html = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>FP-07 HDB EDA</title></head>',
            '<body style="font-family:system-ui;margin:24px auto;max-width:1080px"><h1>HDB resale transaction EDA</h1>',
            '<p>Frozen 2017–2026 snapshot. Exploratory evidence only, not final dashboard. '
            'Observed transaction records, not unique properties. Source: Singapore HDB via data.gov.sg; Open Data Licence.</p>',
            '<p>Annual raw counts are diagnostic only; final app will show conditional normalized shares by default.</p>']
    for i, figure in enumerate(figs):
        html.append(pio.to_html(figure, full_html=False, include_plotlyjs=(i == 0),
                                config={"responsive": True}, div_id=f"eda-{i+1}"))
    html.append("</body></html>")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(html), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--charts", action="store_true")
    parser.add_argument("--write-prepared", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "docs" / "EDA_SUMMARY.json")
    args = parser.parse_args()
    integrity = verify_snapshot()
    raw = read_raw()
    df = prepare_data(raw)
    evidence = build_evidence(raw, df, integrity)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2, ensure_ascii=False, default=_native, allow_nan=False) + "\n",
                           encoding="utf-8")
    if args.charts:
        write_charts(df, evidence, ROOT / "data" / "processed" / "eda_charts.html")
    if args.write_prepared:
        target = ROOT / "data" / "processed" / "hdb_prepared.parquet"
        target.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(target, index=False)
    print(f"EDA evidence written: {args.output.relative_to(ROOT) if args.output.is_relative_to(ROOT) else args.output}")
    print(f"Prepared {len(df):,} records, {len(df.columns)} columns; {len(raw) - len(df)} removed.")


if __name__ == "__main__":
    main()
