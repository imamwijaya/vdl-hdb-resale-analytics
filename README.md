# Interactive Visual Analytics of Singapore HDB Resale Flat Transactions (2017–2026)

Final project for Advanced Data Visualization (Visualisasi Data Lanjut). The intended user is a resale housing market analyst exploring historical HDB transaction prices by town, flat type, time and remaining lease.

**Status:** FP-06 workspace bootstrap complete. Next: FP-07 data preparation and EDA. The analytical dashboard and public Streamlit deployment are not yet complete.

## Reproduce the workspace

Python 3.12 recommended. From the project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.snapshot
python -m unittest discover -s tests -v
streamlit run app.py
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. The app is currently a placeholder, not a completed dashboard. The snapshot smoke test uses the Python standard library, without Streamlit dependencies. For exact resolved dependency versions from the tested Linux/Python 3.12 environment, use requirements-lock.txt on a compatible platform.

## Data and traceability

The frozen HDB dataset is a gzip-compressed, lossless CSV snapshot from data.gov.sg (248,021 rows, January 2017–December 2026). See [data provenance](data/README.md). Do not substitute the current live feed without documenting a dataset change. All price summaries are descriptive, not causal or investment recommendations.

## Project documents

- [Project charter and five user tasks](docs/PROJECT_CHARTER.md)
- [Roadmap and acceptance gates](docs/ROADMAP.md)
- [Design decisions](docs/DESIGN_DECISIONS.md)
- [Testing record](docs/TESTING.md)

The project uses Streamlit, pandas and Plotly; direct dependencies are pinned for the initial setup. A clean Python 3.12 environment passed dependency installation and a bootstrap AppTest. The resolved environment is recorded in requirements-lock.txt; deployment compatibility remains to be verified. Private student identification and course material are not included in the public repo.
