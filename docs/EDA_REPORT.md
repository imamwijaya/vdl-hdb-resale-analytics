# FP-07 — Data preparation & exploratory data analysis
Date: 1 January 2027 (WIB)  
Scope: fixed HDB resale transaction snapshot, January 2017–December 2026. No dashboard design or deployment is performed in this phase.

## 1. Reproduction

From the repository root, in the Python 3.12 virtual environment:

```bash
python -m src.snapshot
python -m src.eda --charts --write-prepared
python -m unittest discover -s tests -v
```

- `src/preprocess.py`: deterministic strict validation and canonical typed preparation.
- `src/metrics.py`: scope-aware medians, inclusive linear quartiles, conditional shares, trend change, ranks and all highest-price ties.
- `src/eda.py`: generates the committed [machine-readable evidence](EDA_SUMMARY.json) plus optional local `data/processed/eda_charts.html` (five exploratory Plotly figures, self-contained) and `data/processed/hdb_prepared.parquet`.
- Raw source retained losslessly under `data/`. Processed parquet and HTML are reproducible, ignored artifacts rather than additional source-of-truth files. The app will use the canonical preparation/metric functions; app caching and UI design are later phases.
- Source: HDB via data.gov.sg, Singapore Open Data Licence; [provenance and source limitations](../data/README.md).

## 2. Data quality and cleaning policy

| Check | Observed result | Handling |
|---|---|---|
| Frozen raw SHA-256 | 2f1ba7f991c19d5df9724ba260b17eb26d1ba6826a98c8fd1f9007eadeabf391 | Exact match, 24,540,324 decompressed bytes |
| Raw shape | 248,021 rows × 11 fields | All retained |
| Blank cells | 0 across 11 fields | No imputation |
| Invalid month, numeric price/area, lease string, commencement year, flat type, storey range | 0 under implemented validation rules | No exclusion; fail explicitly if a malformed source is encountered |
| Additional exact-identical tuples | 320 (639 rows across duplicate groups) | Preserve — no unique transaction ID and same fields do not prove same transaction |
| Calendar coverage | 120/120 months, 2017-01 through 2026-12 | No missing calendar months; snapshot may be revised |
| Towns / types / models | 26 / 7 / 21 | Preserve labels and categories |
| Lease commencement year | 1966–2023; none after registration year | Keep typed year |
| Nominal lease consistency diagnostic | 136 records absolute difference >12 months; one >24 months | Flag, keep original source lease |
| Prepared shape | 248,021 rows × 24 columns | Zero rows removed or imputed |

The lease diagnostic is **not** a confirmed error label. It compares reported lease months with `12 × (99 − (registration year − commencement year))`, using only the available year, not exact commencement/registration dates. Source row 206482 (one-based CSV record position), Jurong East 3-room in January 2025, commencement year 1981, published remaining lease 40 years 1 month (481 months), has an approximate discrepancy of −179 months. The source value is retained, and no flagged row is present in the Tampines 4-room 2026 Q4 scope. A sensitivity analysis or authoritative correction would require additional evidence; no change to the fixed dataset is authorized.

### Distribution and outlier diagnosis

Global 1.5×IQR fences are diagnostic rather than evidence of errors; heterogeneous flat types, towns, lease lengths and years have different distributions. All flagged records are retained.

| Field | Minimum | Q1 | Median | Q3 | Maximum | Outside global IQR fences |
|---|---:|---:|---:|---:|---:|---:|
| Total resale price (SGD) | 140,000 | 395,000 | 508,888 | 649,000 | 1,818,000 | 4,755 (1.92%) |
| Floor area (m²) | 31 | 81 | 93 | 112 | 366.7 | 1,319 (0.53%) |
| Price/m² (SGD) | 2,089.55 | 4,440.48 | 5,357.14 | 6,407.77 | 17,582.42 | 9,710 (3.91%) |
| Remaining lease (months) | 467 | 744 | 884 | 1,062 | 1,173 | 0 |

For example, the largest floor area (366.7 m²) is associated with a recorded Terrace flat model, illustrating why a global threshold alone is not grounds for deletion. The dataset cannot independently prove the accuracy of each extreme observation.

## 3. Typed data and feature engineering

Raw month/identifier-like strings remain strings, including block and street. Price and area become float64, commencement year and derived integer fields use integer types; repeated categorical values are represented compactly. Month is parsed to the first day of the registration month **for time indexing only**, not an exact transaction date.

| Derived field(s) | Definition / units |
|---|---|
| registration_date, year, month_number | Parsed YYYY-MM; month starts used as period labels |
| price_per_sqm | Transaction resale_price / floor_area_sqm, SGD/m² |
| remaining_lease_months, remaining_lease_years | 12 × years + months; divide by 12 for decimal years |
| lease_band_start, lease_band | Decade bins on integer months, e.g. [720,840) = 60–69 years |
| storey_low, storey_high | Parsed numerical bounds from source storey_range |
| lease_approx_delta_months, lease_approx_flag | Nominal lease diagnostic; abs(delta)>12 months |
| source_row | 1-based row position in this snapshot, not HDB transaction ID |

All price metrics use full precision internally, and round for display only. Group medians are calculated from individual price/m² values. The shared group summary reports sample n, inclusive linear Q1/Q3, IQR, and **share = n / all records in the non-group-filtered scope × 100**. Rank suppression does not remove records from the denominator. Empty scope returns no groups, so the UI must show a clear N/A or empty state (not 0% of an undefined denominator).

## 4. Exploratory findings

### 4.1 Time and volume

| Year | All records | 4-room records | 4-room median SGD/m² |
|---|---:|---:|---:|
| 2017 | 20,509 | 8,604 | 4,263.74 |
| 2018 | 21,561 | 8,769 | 4,194.17 |
| 2019 | 22,186 | 9,228 | 4,187.46 |
| 2020 | 23,333 | 9,647 | 4,434.78 |
| 2021 | 29,087 | 12,346 | 5,000.00 |
| 2022 | 26,720 | 11,309 | 5,434.78 |
| 2023 | 25,754 | 11,357 | 5,806.45 |
| 2024 | 27,832 | 11,988 | 6,236.56 |
| 2025 | 25,084 | 10,843 | 6,634.41 |
| 2026 | 25,955 | 11,316 | 6,612.90 |

The 4-room median increased 55.10% from 2017 to 2026, but fell 0.32% from 2025 to 2026. The values are nominal SGD, unadjusted for inflation or composition shifts. The December 2026 snapshot contains 2,058 records as of the retrieval, not a guarantee of final revised totals. Raw counts above are audit context, not the final dashboard's default visual encoding.

### 4.2 Cross-town and flat-type patterns

2026 4-room, Singapore: 11,316 rows across 26 towns; 25 qualify for the n≥30 ranking. Bukit Timah (n=20) is suppressed in the ranking only and remains in the denominator.

| Town | Median SGD/m² | n | Share of all 11,316 |
|---|---:|---:|---:|
| Central Area | 12,305.63 | 88 | 0.78% |
| Queenstown | 11,629.98 | 330 | 2.92% |
| Toa Payoh | 11,162.79 | 437 | 3.86% |
| Bukit Merah | 10,130.00 | 427 | 3.77% |
| Kallang/Whampoa | 9,715.95 | 320 | 2.83% |

4-room is the most frequently observed flat type in 2026 (11,316 / 25,955 = 43.60%); 1-room (n=9) and multi-generation (n=11) are very sparse. For Tampines' 2026 three-type comparison: 3-room IQR 1,427.78 (n=388); 4-room IQR 2,100.48 (n=950); 5-room IQR 2,064.29 (n=642). This supports use of a distribution plot instead of mean-only bars. Show IQR values and sample sizes, since the 4-room/5-room IQRs differ by only about 36.19 SGD/m².

### 4.3 Relationship of remaining lease and price

Tampines 4-room, 2026 (n=950):

| Remaining lease band | Median SGD/m² | n |
|---|---:|---:|
| 50–59 | 6,095.24 | 259 |
| 60–69 | 6,261.68 | 257 |
| 70–79 | 6,497.47 | 44 |
| 80–89 | 8,666.67 | 85 |
| 90–99 | 8,296.65 | 305 |

Descriptive Pearson r=0.8689 and Spearman rho=0.7607, indicating positive association within this scope. The 90–99 group has a lower median than 80–89, so the relationship is not strictly increasing across bands. Confounding, composition differences and unequal counts remain; correlation is not evidence of a causal lease-price effect.

### 4.4 Detail record

Central Area, 4-room, 2026: highest observed total transaction price SGD 1,588,000; block 1A, Cantonment Road, October 2026. 95 m², storey range 28–30, model Type S1, remaining lease 83 years 4 months. Price/m² SGD 16,715.79. This is the maximum total transaction price in that filtered scope, not necessarily the maximum price/m² or a valuation.

## 5. Revalidated five-task analytical oracle

| Question | Computed answer | Validation |
|---|---|---|
| Q1 | Central Area SGD 12,305.63/m²; n=88; 25/26 eligible towns | PASS |
| Q2 | 4-room largest IQR SGD 2,100.48/m²; n=950 | PASS |
| Q3 | 2025 6,634.41 → 2026 6,612.90 SGD/m²; −0.3241491% | PASS |
| Q4 | 80–89 years 8,666.67 (n=85) vs 60–69 years 6,261.68 (n=257); +38.4079602% | PASS |
| Q5 | Block 1A, Cantonment Rd, October 2026, SGD 1,588,000; one top record | PASS |

These answers match both the prior project charter and an independent raw-CSV implementation using Python csv/statistics (not production pandas metrics). Tests validate full-precision answers plus display rounding, populations, shares, and all maximum-price ties.

## 6. Verification, efficiency and constraints

- 13 automated tests passed (snapshot, data preservation, lease band edges, malformed-data rejection, lease flag, denominator, empty selections, nonadjacent year change, ties, five independent task checks).
- `pip check` passed; tested pandas 2.2.3, NumPy 2.6.0, PyArrow 27.0.0. NumPy and PyArrow were already resolved in the FP-06 lock; now explicitly listed as direct dependencies because preprocessing/parquet code imports or invokes them.
- Three local load/preparation runs, including decompressed checksum/record validation: 2.360, 2.116, 2.201 s (median 2.201 s) in the current Linux execution workspace. Prepared dataframe deep memory estimate 71.95 MiB. These are **not** Streamlit Cloud or warm-load UX measurements.
- Prepared parquet round-trip passed equality of values and row order; generated standalone EDA HTML contains five plot containers. EDA JSON reproduced byte-for-byte across independent runs (SHA-256 2adb6360ec25771287cd47d97ae9d761e90ee08ce6da1366f56de2dd654be14b). No final UI rendering or usability study performed.
- Remaining constraints: published values cannot be independently verified per transaction; no exact lease start dates, unique transaction/property IDs, housing-stock denominator, income, buyer population, or causal controls. Do not extrapolate to affordability, investment guidance, or prediction.

## 7. Handoff to FP-08 — design implications

1. Overview: ranked town median price/m², 2026 and 4-room as a candidate initial scope; display n and threshold/denominator. Central Area has a small share despite high median.
2. Comparison: box plot using precomputed inclusive linear quartiles, explicit IQR, counts and selected flat types.
3. Trend: annual pooled medians with period benchmark, precise percentage difference; show 2025 and 2026 context.
4. Relationship: scatter or binned view of reported remaining lease against price/m², explicit group sizes and percentage change. Avoid describing correlations as effects.
5. Details: selecting a town from a plotted mark must update scoped details/distribution; all maximum ties remain visible; use total price ordering for Q5.
6. Normalize counts with documented scope and show numerator/denominator, handle filtered-empty states and reset. Numbered screens, linked interactions and real task timing are **not yet completed**.

FP-07 analytical gate: passed. FP-08 wireframe and interaction design is next; dashboard implementation and deployment remain separate.
