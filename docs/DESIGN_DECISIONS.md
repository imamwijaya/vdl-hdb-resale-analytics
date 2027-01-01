# Design decision log

| ID | Decision | Rationale | Status |
|---|---|---|---|
| D-01 | Frozen lossless gzip CSV | Reproducible answers; compact repository; verify decompressed hash | Published; local Git blob hash matched remote |
| D-02 | Streamlit, pandas, Plotly; Python 3.12 | Practical interactive visual analytics stack; pinned direct dependencies | Direct pins installed and bootstrap tested; deployment pending |
| D-03 | Minimal project structure | Keep focus on official rubric and deadline | Published and verified |
| D-04 | No student IDs or private course files in public repo | Protect personal information and course materials | Required |
| D-05 | Five questions and task oracle retained | Preserve finalized project definition | Finalized |
| D-06 | No final chart or control layout yet | FP-08 wireframes and interaction mapping precede implementation | Planned |

Full visual encoding, defaults, linked interactions, denominator and missing-data design must be finalized in FP-08. Any change affecting the five questions or oracle must be recorded.

## FP-07 decisions

| ID | Decision | Rationale | Status |
|---|---|---|---|
| D-07 | Preserve all 248,021 source records; no imputation, deduplication or global outlier deletion | No blanks/structural failures; no unique transaction ID; heterogeneous price/area distributions | Implemented |
| D-08 | Use typed canonical preprocessing and source-row locator; price/m² from per-record ratio | Reproducibility and exact task definitions; locator is not a transaction ID | Implemented |
| D-09 | Parse reported remaining lease in integer months and use exact decade-bin boundaries; flag approximate nominal inconsistencies without changing source | Exact Q4 grouping; commencement year alone is insufficient for correction | Implemented |
| D-10 | Group counts and shares use all rows in supplied scope before ranking suppression; explicit denominator; empty scope N/A | Rubric normalization; truthful denominator; no housing-stock rate claim | Implemented in metrics, UI pending |
| D-11 | Explicit linear quartiles and pooled annual medians; highest total price ties retained | Match oracles and avoid visualization-library calculation mismatch | Implemented and independently tested |
| D-12 | Keep derived parquet/HTML reproducible and ignored; commit compact machine-readable evidence and report | Avoid redundant raw-data copies and simplify collaboration | Implemented |
| D-13 | Pin NumPy 2.6.0 and PyArrow 27.0.0 as direct dependencies, already present in tested FP-06 lock | Explicit preprocessing and parquet dependency | Tested locally; cloud pending |
