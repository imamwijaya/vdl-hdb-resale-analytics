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
