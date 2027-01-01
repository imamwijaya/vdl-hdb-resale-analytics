# Interactive Visual Analytics of Singapore HDB Resale Flat Transactions (2017–2026)

Final project for Advanced Data Visualization (Visualisasi Data Lanjut). The intended user is a resale housing market analyst exploring historical HDB transaction prices by town, flat type, time and remaining lease.

**Status:** FP-07 verified complete; FP-08 design proposal ready for review. Browser visual review and design approval pending; FP-09 implementation begins after approval. The analytical dashboard and public Streamlit deployment are not yet complete.

## Reproduce the workspace

Python 3.12 recommended. From the project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.snapshot
python -m src.eda --charts --write-prepared
python -m unittest discover -s tests -v
streamlit run app.py
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. The app is currently a placeholder, not a completed dashboard. The snapshot smoke test alone uses the Python standard library; the full FP-07 tests require the dependencies above. The optional HTML charts and processed parquet are reproducible, ignored local outputs in data/processed/. For exact resolved dependency versions from the tested Linux/Python 3.12 environment, use requirements-lock.txt on a compatible platform.

## Data and traceability

The frozen HDB dataset is a gzip-compressed, lossless CSV snapshot from data.gov.sg (248,021 rows, January 2017–December 2026). See [data provenance](data/README.md). Do not substitute the current live feed without documenting a dataset change. All price summaries are descriptive, not causal or investment recommendations.

## Project documents

- [Project charter and five user tasks](docs/PROJECT_CHARTER.md)
- [Roadmap and acceptance gates](docs/ROADMAP.md)
- [Design decisions](docs/DESIGN_DECISIONS.md)
- [Testing record](docs/TESTING.md)
- [FP-07 data preparation and EDA report](docs/EDA_REPORT.md)
- [Machine-readable EDA evidence](docs/EDA_SUMMARY.json)
- [FP-08 interaction design and task mapping](docs/INTERACTION_DESIGN.md)
- [FP-08 data-backed wireframe preview](docs/WIREFRAMES.html) (download HTML and open locally; not final app)

The project uses Streamlit, pandas and Plotly; direct dependencies are pinned for the initial setup. A clean Python 3.12 environment passed dependency installation and a bootstrap AppTest. The resolved environment is recorded in requirements-lock.txt. FP-07 revalidated the five task oracles independently with 13 automated tests. Deployment compatibility remains to be verified. Private student identification and course material are not included in the public repo.
