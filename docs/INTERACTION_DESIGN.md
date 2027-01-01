# FP-08 — Visual and interaction design
**Version 1.0 | 1 January 2027 WIB | REVIEW (not implemented).**

This proposal preserves the finalized questions and FP-07 oracles. The target is an HDB resale market analyst, not a verified HDB employee or interviewed person. [Data-backed wireframe](WIREFRAMES.html) is a standalone preview of four states, with outer preview buttons (not final app controls). Download and open the HTML in a browser. It is not the app, and is not evidence of completed usability tests.

## 1. Layout and numbered wireframes
Design direction: a restrained analytical data desk. Keep chart area large and align labels, axes, and exact values. Single scrolling page with anchors Overall/Overview, Compare, Lease and Transactions; avoid splitting context into unrelated tabs. Desktop: two columns with P1 tall left, P2 and P3 right, full-width P4 then P5. Narrow screens reflow P1→P2→P3→P4→P5; allow horizontal scrolling only in the detailed table. The labels P1–P5/C01–C07 are documentation identifiers, not visible badges required in the final UI.

| Screen | Entry / focus | Intended evidence |
|---|---|---|
| W01 | Reset: 2026, 4-room, all towns | National ranking and trend; Q1 and Q3 immediately answerable; distribution, lease and table have useful national scope. |
| W02 | Select Tampines in P1 | Selected bar highlighted; P3 distribution, P4 lease and P5 transactions scoped to Tampines. Q2/Q4 answers visible as numbers and graphics. |
| W03 | Select Central Area in P1 | P5 sorted by highest total SGD; Q5 visible with block, street, month, price. P1/P2 national context remains. |
| W04 | Set 2026, 1-room focus, Tampines | P1 no eligible town (national 9 rows); P4/P5 no records, N/A; P3 retains selected comparison types (3/4/5-room) because C02 does not constrain it. |
| W05 (reflow of same screen) | Narrow viewport | Same panel order and controls, chart labels readable, detail-table overflow contained; actual viewport review pending. |

## 2. Control model and scope
| ID | Control | Reset state | Affected panels |
|---|---|---|---|
| C01 | Single calendar registration year 2017–2026 | 2026 | P1, P3–P5 filter; P2 highlights selected year and previous benchmark. |
| C02 | Single focus flat type, seven observed types | 4 ROOM | P1, P2, P4, P5. P3 independent. |
| C03 | Town, all 26 options + All towns; plot selection is primary, accessible dropdown is equivalent fallback | All towns | P3, P4, P5; selected mark in P1. P1/P2 stay national. |
| C04 | Reset all | Restores every default incl. sort, row count, selection, comparison and band choices | All panels. |
| C05 | Comparison flat types (one or more of seven) | 3 ROOM, 4 ROOM, 5 ROOM | P3 only. Empty selection → prompt to select type(s), not implicit All. |
| C06 | Base lease decade (30–39 to 90–99) | 60–69 | P4 statistic. |
| C07 | Comparison lease decade (same options) | 80–89 | P4 statistic. |

Selection state: one town in shared state, not a hidden chart-only filter. Plotly town bar mark selection (points only) carries town in customdata; process new event and synchronize C03. Use explicit selection identity/epoch to invalidate stale marks on C01/C02/C04 and C03 changes. Keep explicitly chosen town when year/type changes even if empty, show why; no implicit scope substitution. All towns/Reset clears mark including Plotly widget state. Preserve single selection, suppress duplicate events, no recursive updates. P1 click → P3/P4/P5 recompute on same state + visibly report active scope. Plotly/Streamlit selection API available in pinned environment; actual event behavior must be tested in FP-09/10. No reliance on dropdown alone to satisfy requirement. All controls labelled; chart selection is not a keyboard-only requirement because C03 is equivalent.

## 3. Task-to-encoding design
| Panel | Primary encoding and decision | Scope, units, normalization |
|---|---|---|
| P1 Town ranking | Horizontal bars, position/length on zero-based common scale, descending unrounded median. Direct SGD/m² and share/count labels. n≥30, ties explicitly display. Long town names readable. Click bar updates three panels. | Year & focus type; all towns regardless of C03. Share = town rows / all national year/type rows, including suppressed groups; show denominator and eligibility. Not the share of housing stock. |
| P2 National price trend | Ordered annual line with points; highlight selected year and direct prior/current medians plus signed percentage. This avoids a giant disconnected KPI. Missing years break line; no interpolation. No zero baseline required but scales labeled; full range visible. | All 2017–2026 years, C02 only; C01 highlights/computes adjacent-year comparison. Pooled per-record median, never average monthly medians; n per year in hover. Missing previous year or zero base → N/A. |
| P3 Price distribution | Horizontal aligned boxplots using exact precomputed linear quartiles, median, observed whiskers within 1.5×IQR; aligned IQR numbers and largest-IQR text. Optional beyond-whisker points only if legible; omitted in design preview, not deleted from calculations. | Year + town + C05 compared types; explicitly independent of C02. Share denominator = total rows in the selected compared types, not all types. Q1/Q3/IQR and n in details/hover. Empty type or no rows → N/A. |
| P4 Lease and price | Position on scatter plot, transparent marks; aligned two-band table with actual medians/counts/shares and signed relative difference. Avoid causal line/claim. | Year + town + focus type; reported months / 12, SGD/m². At most 3,000 deterministic displayed points (seed 42), axes from full scope, disclose displayed/total; all stats use complete scope. Lease bands based on integer months [lower×12,(lower+10)×12); share denominator = full scope across all bands. Missing comparator, same band, zero base or no data → N/A and explain. |
| P5 Transactions | Sortable detail table, highest **total SGD** descending by default, up to 50 rows plus all exact maximum ties. Separate total and unit price. Row locator available on demand, not a private transaction ID. | Year + town + focus type. State row count and scope; allow changing sort and limit; disclose truncation, tie exception and source. Do not imply row = distinct property. |

### Visual system
- Palette: paper #F5F7F8, white panels, ink #182E3A, secondary #465C67, grid #E4E9EC; primary teal #14566A, selected burnt orange #A4470B + visible selected text/marker and active filter. Negative change uses sign and label, not color alone. Test actual text contrast and chart accessibility in final app.
- System sans serif; tabular numerals, consistent unit/decimal conventions. Desktop chart labels target ≥12px, body ≥14px; scale/reflow on narrow screens and test. Distinguish heading levels via type, whitespace and placement, not large decorative cards.
- No hero art, filler badges, neon gradients, oversized KPI rows, gauges, gratuitous shadows, animation or unrelated map. Source has town names but no coordinates/boundaries; bars are more precise for Q1; map is not required.
- Visible context above each panel: year, flat type/town, metric and denominator where relevant; accessible labels/hover supplements, not substitutes for essential numbers. Fixed snapshot/source, explicit known limitations; no external data dependency.
- Default rationale: freshest complete snapshot period is 2026 (December observations may still be revised by source); 4-room is a central focus of Q1/Q3/Q4/Q5. All towns preserves overview. Prior 2025 benchmark and default comparison 3/4/5 and bands 60–69 vs 80–89 support tasks while still configurable. No fragile personalised default or preselected answer town.

## 4. Interaction map per finalized task
Start each task from reset. Overview → filter/selection → details where necessary. Anchor navigation is counted conservatively as an intentional click, scrolling as navigation rather than a required data-changing action. Reading time still counts in measured usability timing. All times below are **targets**, not observations.

| Task | Overview / filter / detail path | Proposed actions | Charter maximum | Oracle |
|---|---|---:|---|---|
| Q1 | W01 → P1 read top eligible row and exact label (overview). | 0 | 2 / 15 s | Central Area, SGD 12,305.63/m², n=88; 25/26 eligible, denominator 11,316. |
| Q2 | W01 P1 → select Tampines (filter) → Compare anchor/P3 (detail) → read IQR with all three boxes. | 2 | 3 / 25 s | 4-room IQR 2,100.48 n=950; 3-room 1,427.78 n=388; 5-room 2,064.29 n=642; denominator 1,980. |
| Q3 | W01 → P2 read signed change 2025→2026 (overview). | 0 | 2 / 20 s | 6,634.41 → 6,612.90; −0.32%, n=10,843 → 11,316. |
| Q4 | W01 P1 → select Tampines (filter) → Lease anchor/P4 (detail) → read band table and signed comparison. | 2 | 4 / 30 s | 8,666.67 vs 6,261.68; +38.41%; n=85 vs 257; denominator 950. |
| Q5 | W01 P1 → select Central Area (filter) → Transactions anchor/P5 (detail) → read first row, tied maximum handling as applicable. | 2 | 3 / 25 s | Block 1A CANTONMENT RD, 2026-10, SGD 1,588,000; n=88, one matching highest record. |

## 5. Missingness, precision and limitations
FP-07: 248,021 observed source rows retained; no current missing required values; 320 additional identical observed rows retained (no transaction ID); 136 approximate lease consistency flags and one severe flag retained, no Q4 flagged rows. Report limitations; use recorded lease not reconstruction. If future valid-source schema/data changes fail preprocessing, stop with actionable error, not impute. Missing required fields in any authorized future snapshot must trigger explicit per-metric exclusion/denominator audit; current frozen snapshot is unchanged. Keep full floating precision in computations, display prices and percentages to two decimals (total SGD integer for this source), and never display zero for an undefined percentage. No causal, valuation or affordability claims.

## 6. QA and approval gate
- Data-backed state generation: use `python docs/design/refresh_wireframe_data.py` after dependency install; generated JSON embedded in standalone HTML. Four states based on existing metrics and actual snapshot.
- Static preview renderer checks: `node docs/design/test_wireframe.js` from repo root; checks state text and exception-free render in DOM stub, **not** actual browser rendering, layout, user interaction or accessibility testing. W01→W02→W03→W04→W01 asserted.
- Browser visual QA: PENDING; local Chromium executable absent (broken launcher). Review actual HTML on a real browser and final app at desktop/mobile widths; capture evidence, correct text clipping/scale and focus before closure.
- Final app: NOT IMPLEMENTED, no Streamlit task steps/timings, real selection or public deploy claimed. User approval required before FP-09. Following approval translate P1–P5/C01–C07 into app; test all oracle values, no-stale selection, independent scopes, reset, n<30, missing band, same bands, ties, no records and equivalent fallback; real users when feasible, incognito access & warm second load <5 s. Record actual failures and timings. 
