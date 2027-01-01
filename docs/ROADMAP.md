# MASTER ROADMAP — VDL HDB Final Project
Version 1.3 (FP-08 design proposal ready for review) | 1 January 2027 (WIB)
Team: Two students (identifiers omitted).
Final deadline: 3 January 2027, 23:59 WIB
Proposed internal deadline: 3 January 2027, 21:00 WIB (buffer)
Reference: PROJECT_CHARTER.md; course guideline and private dataset selection audit retained outside the public repository.

## Definition of status
DONE = evidence verified or decision finalized by user.
NEXT = immediate next action, not started.
REVIEW = design prepared; remaining review/approval gates are explicitly pending.
PLANNED = future work; not evidence of implementation.
Targets are proposed until measured. Dates are recommended working windows, not promised completion times.

| ID | Phase | Status | Deliverable / gate |
|---|---|---|---|
| FP-01 | Requirement analysis | DONE | Guideline, rubric and deliverables identified. |
| FP-02 | Course material review | DONE (initial) | 11 decks/376 pages mapped; verify details as needed during design. |
| FP-03 | Dataset discovery and validation | DONE | HDB selection and initial raw CSV structural audit; 248,021 rows/11 fields, fixed hash. Full EDA remains FP-07. |
| FP-04 | Dataset registration | DONE | Official dataset registration verified; private details omitted. |
| FP-05 | Project definition | DONE | Final title, case, persona, five task questions, data-derived oracle and proposed targets recorded in the Charter. |
| FP-06 | Workspace and repository setup | DONE | Public repo and frozen snapshot published; clean dependency install, smoke tests and local-to-remote file hash checks passed. |
| FP-07 | Data preparation and EDA | DONE | 248,021 records retained, 24 columns prepared; data quality audit, reproducible EDA, five independent task oracles and 13 automated tests passed. |
| FP-08 | Visual and interaction design | REVIEW | Numbered data-backed wireframe, default state, linked task paths and design rationale prepared. Static state checks pass; actual visual review and user approval pending. |
| FP-09 | Streamlit development | PLANNED | Functional app with overview, selection-driven coordinated views, explicit denominators, comparison and detail table; local tests. |
| FP-10 | Testing and deployment | PLANNED | Verify 5 tasks against oracle, usability with real users where feasible, reset/empty states, incognito access, warm load under 5 seconds, public deployment. |
| FP-11 | Report and presentation | PLANNED | Six-page maximum PDF using lecturer template; rehearse 8-minute live demo + 4-minute Q&A with both members. |
| FP-12 | Final audit and submission | PLANNED | Rubric checklist, three live public URLs, repo completeness, authorized submission and receipt verification. |

## Timebox (WIB)
- Friday 1 Jan, remaining evening: FP-06, prioritize FP-07 and FP-08 design decisions; map tasks to test oracle and start report documentation.
- Saturday 2 Jan: FP-07/08 finish early, FP-09 implementation; FP-10 local tests and deployment preparation; parallel report drafts.
- Sunday 3 Jan morning/afternoon: FP-10 verification and deployment, resolve blockers, document actual usability and timing; finalize report and demo rehearsal.
- Sunday 3 Jan before 21:00: FP-12 final audit and submit only after both members approve. Buffer until 23:59 if needed.

## Minimal repository structure
```text
vdl-hdb-resale-analytics/
├── app.py
├── data/                  # frozen source or acquisition script; check licence
├── src/                  # loading, metrics, and chart helpers
├── tests/                # oracle/task and data checks
├── docs/
│   ├── PROJECT_CHARTER.md
│   ├── ROADMAP.md
│   ├── DESIGN_DECISIONS.md
│   └── TESTING.md
├── requirements.txt
├── README.md
└── .gitignore
```

Repository created and authorized for initial setup. Keep public code/data reproducible; avoid posting student IDs in public source unless necessary and agreed. Track changes in Git; keep raw CSV unchanged. Only create additional directories if needed. Keep report draft in agreed workspace.

## Work allocation (proposal)
Coordinate two parallel tracks after shared design: data/metrics/implementation and report/design rationale/testing evidence, subject to agreement by both members. Both must understand the entire app and speak during the demo; cross-review essential before submission.

## Gates
1. DATA: fixed snapshot, verified definitions, no unexplained exclusions, all task answers reproduce.
2. DESIGN: each task has clear path and expected answer; coordinated selection genuinely updates another panel; default useful; controls justified.
3. APP: all five tasks succeed, normalized count share default and comparator, reset/empty/invalid selection handling, no clipping, public deployment and second load <5 seconds verified if possible.
4. SUBMISSION: public PDF/app/repo links, report ≤6 pages, app remains live through presentation week, both members ready, submit once authorized; confirm acceptance.
5. Document evidence and limitations; if scope/time is tight, prioritize rubric-essential features over optional maps, animation, predictive models, and decorative effects.

## Immediate next action
FP-08: review [design specification](INTERACTION_DESIGN.md) and open [data-backed wireframes](WIREFRAMES.html) in a browser (visual QA still pending); obtain design approval. FP-09 implementation follows approval. No changes to the finalized questions, oracle or dataset.
