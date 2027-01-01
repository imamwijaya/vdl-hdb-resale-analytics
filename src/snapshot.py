"""Verify and access the immutable raw HDB transaction snapshot."""
from __future__ import annotations

import csv
import gzip
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "HDB_Resale_Flat_Prices_2017-2026_snapshot_2027-01-01.csv.gz"
RAW_SHA256 = "2f1ba7f991c19d5df9724ba260b17eb26d1ba6826a98c8fd1f9007eadeabf391"
RAW_BYTES = 24_540_324
EXPECTED_ROWS = 248_021
EXPECTED_COLUMNS = (
    "month", "town", "flat_type", "block", "street_name", "storey_range",
    "floor_area_sqm", "flat_model", "lease_commence_date",
    "remaining_lease", "resale_price",
)


def verify_snapshot(path: Path = DATA_PATH) -> dict:
    """Audit raw bytes and basic CSV structure; no transformation or deduplication."""
    digest = hashlib.sha256()
    nbytes = 0
    with gzip.open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            digest.update(chunk)
            nbytes += len(chunk)
    if digest.hexdigest() != RAW_SHA256 or nbytes != RAW_BYTES:
        raise ValueError("Decompressed raw snapshot does not match the frozen checksum/size.")
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        columns = tuple(next(reader))
        if columns != EXPECTED_COLUMNS:
            raise ValueError(f"Unexpected columns: {columns}")
        count = 0
        for row in reader:
            if len(row) != len(columns):
                raise ValueError(f"Malformed CSV row {count + 2}.")
            count += 1
    if count != EXPECTED_ROWS:
        raise ValueError(f"Unexpected row count: {count}")
    return {"rows": count, "columns": len(columns), "raw_bytes": nbytes, "raw_sha256": digest.hexdigest()}


if __name__ == "__main__":
    import json
    print(json.dumps(verify_snapshot(), indent=2))
