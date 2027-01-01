"""Shared analytical definitions from PROJECT_CHARTER.md.

All prices in SGD, per-area prices in SGD/m². Counts are observed records.
The caller supplies the intended filter scope; no silent exclusions.
"""
from __future__ import annotations

from collections.abc import Sequence
import pandas as pd


def select_scope(df: pd.DataFrame, *, years: Sequence[int] | None = None,
                 towns: Sequence[str] | None = None,
                 flat_types: Sequence[str] | None = None) -> pd.DataFrame:
    mask = pd.Series(True, index=df.index)
    for col, selected in (("year", years), ("town", towns), ("flat_type", flat_types)):
        if selected is not None:
            mask &= df[col].isin(selected)
    return df.loc[mask]


def group_summary(scope: pd.DataFrame, group: str) -> pd.DataFrame:
    """Counts, linear quartiles, median, IQR and within-scope share.

    Denominator is every row in the supplied scope, BEFORE any ranking
    suppression. If scope is empty no groups are returned (share is N/A).
    """
    columns = [group, "n", "denominator", "share_pct", "q1", "median", "q3", "iqr"]
    if scope.empty:
        return pd.DataFrame(columns=columns)
    g = scope.groupby(group, observed=True, sort=True)["price_per_sqm"]
    result = g.agg(n="size", median="median")
    result["q1"] = g.quantile(.25, interpolation="linear")
    result["q3"] = g.quantile(.75, interpolation="linear")
    result["iqr"] = result["q3"] - result["q1"]
    result["denominator"] = len(scope)
    result["share_pct"] = result["n"] / len(scope) * 100
    return result.reset_index()[columns]


def town_ranking(scope: pd.DataFrame, *, min_n: int = 30) -> pd.DataFrame:
    if min_n < 1:
        raise ValueError("min_n must be at least one")
    result = group_summary(scope, "town")
    result = result.loc[result["n"].ge(min_n)].copy()
    return result.sort_values(["median", "town"], ascending=[False, True], kind="stable").reset_index(drop=True)


def annual_trend(scope: pd.DataFrame) -> pd.DataFrame:
    """Annual pooled record medians (NOT means of monthly medians)."""
    if scope.empty:
        return pd.DataFrame(columns=["year", "n", "median", "change_pct"])
    result = scope.groupby("year", observed=True)["price_per_sqm"].agg(n="size", median="median").reset_index()
    result = result.sort_values("year").reset_index(drop=True)
    prior = result["median"].shift()
    adjacent = result["year"].diff().eq(1)
    result["change_pct"] = ((result["median"] / prior) - 1).mul(100).where(adjacent)
    return result


def relative_change(new: float, base: float) -> float | None:
    if pd.isna(new) or pd.isna(base) or base == 0:
        return None
    return (new / base - 1) * 100


def highest_price_details(scope: pd.DataFrame) -> pd.DataFrame:
    """All observed records tied at the highest TOTAL resale price."""
    if scope.empty:
        return scope.copy()
    return scope.loc[scope["resale_price"].eq(scope["resale_price"].max())].sort_values("source_row")


def task_oracles(df: pd.DataFrame) -> dict:
    """Recompute the five fixed task answers from prepared records."""
    room4_26 = select_scope(df, years=[2026], flat_types=["4 ROOM"])
    all_towns = group_summary(room4_26, "town")
    ranking = town_ranking(room4_26)
    first = ranking.loc[ranking["median"].eq(ranking["median"].max())]
    q1 = {
        "scope_n": len(room4_26), "total_towns": len(all_towns), "eligible_towns": len(ranking),
        "excluded_towns": all_towns.loc[all_towns["n"].lt(30), ["town", "n"]].to_dict("records"),
        "winners": first[["town", "n", "median", "share_pct"]].to_dict("records"),
    }
    chosen = select_scope(df, years=[2026], towns=["TAMPINES"], flat_types=["3 ROOM", "4 ROOM", "5 ROOM"])
    by_type = group_summary(chosen, "flat_type")
    best = by_type.loc[by_type["iqr"].eq(by_type["iqr"].max()), "flat_type"]
    q2 = {"scope_n": len(chosen), "groups": by_type.to_dict("records"), "winners": best.astype("string").tolist()}
    s = select_scope(df, years=[2025, 2026], flat_types=["4 ROOM"])
    annual = annual_trend(s)
    med = annual.set_index("year")["median"]
    q3 = {"years": annual[["year", "n", "median"]].to_dict("records"),
          "change_pct": relative_change(med.loc[2026], med.loc[2025])}
    tampines = select_scope(df, years=[2026], towns=["TAMPINES"], flat_types=["4 ROOM"])
    lease = group_summary(tampines, "lease_band_start")
    lease = lease.loc[lease["lease_band_start"].isin([60, 80])]
    m = lease.set_index("lease_band_start")["median"]
    q4 = {"scope_n": len(tampines), "groups": lease.to_dict("records"),
          "change_pct": relative_change(m.loc[80], m.loc[60])}
    central = select_scope(df, years=[2026], towns=["CENTRAL AREA"], flat_types=["4 ROOM"])
    top = highest_price_details(central)
    q5 = {"scope_n": len(central), "records": top[["source_row", "month", "town", "flat_type", "block",
            "street_name", "storey_range", "floor_area_sqm", "flat_model", "remaining_lease",
            "resale_price", "price_per_sqm"]].to_dict("records")}
    return {"Q1": q1, "Q2": q2, "Q3": q3, "Q4": q4, "Q5": q5}
