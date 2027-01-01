# Testing log

## FP-06 — bootstrap checks
- Frozen raw snapshot: verified against the source SHA-256 and row count using the standard-library smoke test.
- Test command: `python -m unittest discover -s tests -v`.
- Python environment: 3.12.
- The bootstrap app is intentionally not the final analytical dashboard.
- Clean Python 3.12 virtual environment: Streamlit 1.48.1, pandas 2.2.3, Plotly 6.3.0 installed successfully; pip check passed.
- Streamlit AppTest bootstrap: passed; title rendered and no application exception. This is not a live deployment or UX test.
- Full data EDA, five task answers in app, interaction paths, usability timing, warm-load performance, and deployment are later gates. No user tests have been conducted.
