"""Deterministic, fail-fast preparation of the immutable HDB snapshot.

No row removal, deduplication, imputation, winsorisation, or rewriting of raw
source values. Numeric typing and derived fields are separate from the CSV.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from src.snapshot import DATA_PATH, EXPECTED_COLUMNS, verify_snapshot

FLAT_TYPES = ("1 ROOM", "2 ROOM", "3 ROOM", "4 ROOM", "5 ROOM", "EXECUTIVE", "MULTI-GENERATION")


def read_raw(path: Path = DATA_PATH) -> pd.DataFrame:
    # Strings avoid accidental numeric conversion of blocks such as '1A' or
    # storey ranges with leading zeros (and avoid pandas' default NA lexicon).
    return pd.read_csv(path, dtype="string", keep_default_na=False)


def _require(mask: pd.Series, label: str) -> None:
    invalid = ~mask.fillna(False)
    if invalid.any():
        examples = (np.flatnonzero(invalid.to_numpy())[:5] + 1).tolist()
        raise ValueError(f"{label}: {int(invalid.sum())} invalid rows; 1-based source rows {examples}")


def prepare_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Validate and type all source fields, then derive analytical columns.

    A malformed snapshot fails explicitly instead of silently removing rows.
    'source_row' is a positional locator in this snapshot only, not a HDB ID.
    """
    if tuple(raw.columns) != EXPECTED_COLUMNS:
        raise ValueError(f"Unexpected source schema: {tuple(raw.columns)}")
    if raw.empty:
        raise ValueError("Source snapshot is empty")
    df = raw.reset_index(drop=True).copy()
    for col in EXPECTED_COLUMNS:
        s = df[col].astype("string")
        _require(s.notna() & s.str.strip().ne("") & s.eq(s.str.strip()), f"blank or untrimmed {col}")
    _require(df["month"].str.fullmatch(r"\d{4}-(0[1-9]|1[0-2])"), "month format")
    df["registration_date"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
    _require(df["registration_date"].notna(), "registration month")
    df["year"] = df["registration_date"].dt.year.astype("int16")
    df["month_number"] = df["registration_date"].dt.month.astype("int8")
    _require(df["flat_type"].isin(FLAT_TYPES), "flat type")
    for col in ("floor_area_sqm", "resale_price"):
        x = pd.to_numeric(df[col], errors="coerce").astype("float64")
        _require(x.notna() & np.isfinite(x) & x.gt(0), f"positive finite {col}")
        df[col] = x
    _require(df["lease_commence_date"].str.fullmatch(r"\d{4}"), "lease commencement year")
    start = pd.to_numeric(df["lease_commence_date"], errors="coerce")
    _require(start.notna() & start.ge(1900) & start.le(df["year"]), "lease commencement range")
    df["lease_commence_date"] = start.astype("int16")

    lease = df["remaining_lease"].str.extract(r"^(\d+) years?(?: (\d+) months?)?$")
    y = pd.to_numeric(lease[0], errors="coerce")
    m = pd.to_numeric(lease[1].fillna("0"), errors="coerce")
    total = y * 12 + m
    _require(y.notna() & m.between(0, 11) & total.gt(0) & total.le(99 * 12), "remaining lease format/range")
    df["remaining_lease_months"] = total.astype("int16")
    df["remaining_lease_years"] = total.astype("float64") / 12
    # Decade bands: integer month boundaries, e.g. 720 <= m < 840.
    df["lease_band_start"] = ((df["remaining_lease_months"] // 120) * 10).astype("int16")
    band_start = df["lease_band_start"]
    df["lease_band"] = band_start.astype("string") + "–" + (band_start + 9).astype("string")

    storey = df["storey_range"].str.extract(r"^(\d+) TO (\d+)$")
    lo, hi = (pd.to_numeric(storey[i], errors="coerce") for i in (0, 1))
    _require(lo.notna() & hi.notna() & lo.gt(0) & hi.ge(lo), "storey range")
    df["storey_low"] = lo.astype("int16")
    df["storey_high"] = hi.astype("int16")

    df["price_per_sqm"] = df["resale_price"] / df["floor_area_sqm"]
    _require(np.isfinite(df["price_per_sqm"]) & df["price_per_sqm"].gt(0), "derived price/m²")
    # Diagnostic only: the commencement month/date is unavailable. Nominal
    # 99-year arithmetic ignores partial years; never replace published lease.
    nominal_months = (99 - (df["year"].astype("int32") - start.astype("int32"))) * 12
    df["lease_approx_delta_months"] = (total - nominal_months).astype("int32")
    df["lease_approx_flag"] = df["lease_approx_delta_months"].abs().gt(12)
    df["source_row"] = np.arange(1, len(df) + 1, dtype="int32")
    for col in ("town", "flat_type", "flat_model", "storey_range", "lease_band"):
        df[col] = df[col].astype("category")
    return df


def load_data(path: Path = DATA_PATH, *, verify: bool = True) -> pd.DataFrame:
    """Canonical loader for EDA and later app; verify immutable input by default."""
    if verify:
        verify_snapshot(path)
    return prepare_data(read_raw(path))
