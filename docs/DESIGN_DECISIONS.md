# Design decision log

| ID | Decision | Rationale | Status |
|---|---|---|---|
| D-01 | Frozen lossless gzip CSV | Reproducible answers; compact repository; verify decompressed hash | Implemented locally; remote verification pending |
| D-02 | Streamlit, pandas, Plotly; Python 3.12 | Practical interactive visual analytics stack; pinned direct dependencies | Direct pins installed and bootstrap tested; deployment pending |
| D-03 | Minimal project structure | Keep focus on official rubric and deadline | Implemented locally |
| D-04 | No student IDs or private course files in public repo | Protect personal information and course materials | Required |
| D-05 | Five questions and task oracle retained | Preserve finalized project definition | Finalized |
| D-06 | No final chart or control layout yet | FP-08 wireframes and interaction mapping precede implementation | Planned |

Full visual encoding, defaults, linked interactions, denominator and missing-data design must be finalized in FP-08. Any change affecting the five questions or oracle must be recorded.
