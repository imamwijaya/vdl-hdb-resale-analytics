# Testing log

## FP-06 — bootstrap checks
- Frozen raw snapshot: verified against the source SHA-256 and row count using the standard-library smoke test.
- Test command: `python -m unittest discover -s tests -v`.
- Python environment: 3.12.
- The bootstrap app is intentionally not the final analytical dashboard.
- Clean Python 3.12 virtual environment: Streamlit 1.48.1, pandas 2.2.3, Plotly 6.3.0 installed successfully; pip check passed.
- Streamlit AppTest bootstrap: passed; title rendered and no application exception. This is not a live deployment or UX test.
- Full data EDA, five task answers in app, interaction paths, usability timing, warm-load performance, and deployment are later gates. No user tests have been conducted.

## Repository synchronization
- Repository: https://github.com/imamwijaya/vdl-hdb-resale-analytics (public, main).
- Bootstrap commit: adf7150f00d3e099a4cf13cff702316465710501.
- Frozen dataset commit: f9ff6612a0d5b2b5fec6e2a32a8c2b68015ed3f9.
- Verified all 15 tracked file blob hashes and sizes against the local workspace before recording FP-06 completion. Gzip Git blob: c46d257396ed3edd8a66f6ed2ecd7338aec4cf8b (2,936,356 bytes). Uncompressed SHA-256 is documented in data/README.md.
- Native Git clone from this execution environment was blocked by a TLS certificate-chain error. No security bypass was used. Synchronization used the authorized GitHub connector and repository upload UI; the user's personal computer has not been modified.

## FP-07 — data preparation and EDA (1 January 2027 WIB)

- Base commit verified: 6136ff8b319a8e58180a7c47f5e30ce2b5943bfe (all 16 blobs matched local workspace before changes).
- `python -m src.snapshot`: PASS; frozen CSV hash and size unchanged.
- `python -m src.eda --charts --write-prepared`: PASS; 248,021 rows × 24 columns, 0 removed; five EDA plot containers, parquet equality of values/row order passed; JSON deterministically reproduced byte-for-byte (SHA-256 2adb6360ec25771287cd47d97ae9d761e90ee08ce6da1366f56de2dd654be14b).
- `python -m unittest discover -s tests -v`: 13 passed in 5.972 s, including independent standard-library oracle calculation (Q1–Q5), precision, retained rows, band boundaries, malformed rows, normalization, empty scope, nonadjacent year changes and detail ties.
- `pip check`: PASS.
- Three local load/prepare runs including raw verification: 2.360 / 2.116 / 2.201 s (median 2.201 s); deep dataframe memory 71.95 MiB. Prepared parquet 5,703,272 bytes. This is not a measured user-task time, final app performance, or Streamlit Cloud warm-load test.
- See [EDA report](EDA_REPORT.md) and [JSON evidence](EDA_SUMMARY.json) for all data quality findings, actual oracles and scope limitations. FP-08 is next; no change to app.py, the five questions, or raw snapshot in this phase.

## FP-08 — audit and design proposal (1 January 2027 WIB)
- Prior FP-07 commit 99beed8edc8ebe13e7f2d24656c2774786a0bb9b; 23 tracked file blobs independently matched workspace before work. Original guideline rechecked; snapshot verification, dependency integrity and all 13 automated tests passed again (6.091 s test runtime). No raw/data/metrics/oracle changes.
- Created [design specification](INTERACTION_DESIGN.md), standalone [wireframes](WIREFRAMES.html), deterministic data refresh script and static state test. W01, W02, W03, W04 plus return to W01: **PASS** with DOM-stub JavaScript checks verifying exact numerical texts, empty scope messages and active preview state. This is not a headless-browser rendering test.
- Actual visual review of browser layout/responsiveness: **PENDING**. Local Chromium launcher failed (missing browser executable), so no screenshot or visual QA pass claimed. Real app controls, selected-mark coordination, task completion/timing, usability, incognito and repeat-load are **NOT TESTED**; app remains the placeholder. Review design before FP-09.
