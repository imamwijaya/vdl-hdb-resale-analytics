# PROJECT CHARTER & FINAL USER TASK SPECIFICATION
## Visualisasi Data Lanjut (CAK7AGB4) — Final Project

**Version:** 1.0 — Finalized definition  
**Date:** 1 January 2027 (WIB)  
**Team:** Two students (private identifiers omitted from public repository).
**Official submission deadline:** Sunday, 3 January 2027, 23:59 WIB (user-confirmed hour; lecturer-confirmed date)  
**Working internal target:** 3 January 2027, 21:00 WIB (proposed buffer)  
**Registration:** Verified complete (private administrative evidence retained separately).

## 1. Title
**Interactive Visual Analytics of Singapore HDB Resale Flat Transactions (2017–2026)**

Indonesian: Analitik Visual Interaktif Transaksi Jual Kembali Perumahan HDB Singapura (2017–2026).

## 2. Case study, audience, decision context
Studi kasus: Pemantauan dinamika pasar jual kembali hunian HDB Singapura secara temporal dan lintas wilayah, tipe hunian, serta sisa masa sewa.

Pengguna sasaran: Analis pemantauan pasar jual kembali perumahan HDB (*HDB resale housing market analyst*). Peran ini adalah persona rancangan yang diusulkan dan disepakati untuk tugas, bukan bukti wawancara dengan pegawai HDB.

Kapan membuka aplikasi: ketika menyusun laporan pemantauan pasar bulanan atau tahunan, memeriksa perubahan harga, serta menindaklanjuti pola yang terlihat pada segmen tertentu.

Keputusan yang dihadapi: wilayah atau segmen hunian mana yang perlu diprioritaskan untuk analisis lebih mendalam, seberapa besar perubahan harga secara deskriptif terhadap periode pembanding, serta transaksi mana yang perlu diperiksa sebagai konteks temuan.

Pengetahuan awal: mengenal klasifikasi tipe hunian HDB, harga transaksi dalam SGD, luas hunian dalam m², masa sewa dan periodisasi. Pengguna tidak harus mengenal Python atau implementasi aplikasi.

Kebutuhan: meninjau ikhtisar, menyaring periode dan karakteristik hunian, membandingkan distribusi, memeriksa hubungan deskriptif, dan memperoleh detail transaksi tanpa bantuan pembuat aplikasi.

## 3. Motivation and project objective
Satu grafik statis tidak dapat mengakomodasi semua kombinasi 120 bulan, 26 town, tujuh tipe hunian, luas, harga, dan kelompok sisa sewa. Analis dapat mengajukan pertanyaan baru, misalnya mengganti town, periode, tipe hunian, atau kelompok sisa sewa, dan membutuhkan konteks pembanding serta rincian transaksi. Aplikasi visual analytics mendukung eksplorasi mandiri berdasarkan prinsip Visual Information-Seeking Mantra (overview first, zoom and filter, then details on demand; Week 12).

Objective: deliver a public, user-centered interactive visualization that lets an evaluator answer all five defined tasks independently and supports additional queries through the same controls. No predictions, investment recommendations, household income or affordability claims, or causal inference are in scope.

## 4. Dataset and reproducibility
- Official name: Resale flat prices based on registration date from Jan-2017 onwards
- Publisher: Housing & Development Board, Singapore
- Official source: https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view
- Licence: Open Data Licence (official page).
- Snapshot: HDB_Resale_Flat_Prices_2017-2026_snapshot_2027-01-01.csv.
- SHA-256: 2f1ba7f991c19d5df9724ba260b17eb26d1ba6826a98c8fd1f9007eadeabf391.
- 248,021 rows; 11 fields; January 2017–December 2026 (120 months); 26 towns and seven flat types. Data are as published when retrieved 1 January 2027, not guaranteed to be revised/final December totals.
- Raw fields: month, town, flat_type, block, street_name, storey_range, floor_area_sqm, flat_model, lease_commence_date, remaining_lease, resale_price.
- Preliminary audit: no blank cells or format/positive numeric failures in checked fields. 320 additional identical observed rows; retain pending semantic validation because there is no unique transaction ID. Avoid implying row count is a count of deduplicated unique properties.
- Source excludes certain non-market-price transactions; historical transaction prices are indicative, not valuations or causal estimates.
- Refer to data/README.md for the public dataset provenance; administrative audit is retained privately.

## 5. Final five user questions and test oracle
Baseline: each task begins from the reset/default application state, not from another task's filters. Steps are intentional UI actions (select, click, brush, hover that reveals an answer, or sort); one completed selection counts as one action. Timing begins when the task is given and ends when the user states the answer. These are design targets, not observed timings; implementation and usability testing must verify them.

| ID | Task class | Final question | Verified answer from raw snapshot | Target actions | Target seconds |
|---|---|---|---|---:|---:|
| Q1 | Overview / ranking | Pada 2026, town mana yang memiliki median harga per m² tertinggi untuk hunian 4-room dengan minimal 30 transaksi? | Central Area, SGD 12,305.63/m² (88 transactions; 25 of 26 towns eligible) | 2 | 15 |
| Q2 | Comparison / distribution | Di Tampines pada 2026, tipe hunian manakah yang memiliki rentang interkuartil harga per m² terbesar di antara 3-room, 4-room, dan 5-room? | 4-room; IQR SGD 2,100.48/m² (n=950; Q1=6,127.85 and Q3=8,228.33) | 3 | 25 |
| Q3 | Trend | Berapa persentase perubahan median harga per m² hunian 4-room di Singapura dari 2025 ke 2026? | -0.3241491% (display -0.32%); medians SGD 6,634.41 → 6,612.90/m²; n=10,843 → 11,316 | 2 | 20 |
| Q4 | Relationship | Pada hunian 4-room di Tampines tahun 2026, berapa persen perbedaan median harga per m² antara hunian dengan sisa sewa 80–89 tahun dan 60–69 tahun, relatif terhadap kelompok 60–69 tahun? | +38.4079602% (display +38.41%); SGD 8,666.67 vs 6,261.68/m²; n=85 vs 257 | 4 | 30 |
| Q5 | Details on demand | Pada 2026, di blok dan jalan manakah terdapat transaksi hunian 4-room dengan harga tertinggi di Central Area, kapan transaksi tersebut tercatat, dan berapa harganya? | Block 1A, CANTONMENT RD, 2026-10, SGD 1,588,000; one matching highest-price observed record | 3 | 25 |

Supporting Q2 price/m² IQR (SGD): 3-room 1,427.78 (n=388); 4-room 2,100.48 (n=950); 5-room 2,064.29 (n=642).

## 6. Analytical definitions and consistency rules
- Price per m² = resale_price / floor_area_sqm for every valid positive observation; median across records is not ratio of aggregated price to aggregated area.
- Time: month parsed as YYYY-MM, year from month. Q3 compares pooled per-record medians for calendar years, not arithmetic averages of monthly medians.
- Quantiles: inclusive linear interpolation, equivalent to Python statistics.quantiles(n=4, method="inclusive") for Q2. Display IQR = Q3 minus Q1 from the precomputed quantiles; ensure graph and tooltip use identical definitions.
- Q1 minimum 30 observations is a pragmatic design threshold to reduce very sparse groups, not a statistical significance claim; display sample counts and exclusion rule. Ranking descending by unrounded median, deterministic ties (show ties if exact).
- Sisa sewa is parsed into months. 60–69 years = 720 to 839 months; 80–89 years = 960 to 1079 months. Q4 percentage = (median_80_89 / median_60_69 - 1) × 100. Q4 is descriptive, not a lease effect estimate; location, floor, size, and other characteristics may confound it.
- Q3 percentage = (median_2026 / median_2025 - 1) × 100. Keep full precision for computation; display currency to 2 decimals and percentages to 2 decimals unless compact labels explicitly use rounded values.
- When displaying transaction counts provide normalized share by default: group rows / all eligible rows in the same period and non-group filters × 100. Show both numerator and denominator in tooltip. For year-over-year counts use each year's own denominator. A zero denominator yields not applicable, not 0%. No population of all HDB units or purchasers is available, so don't label transaction share as market-wide occupancy or rate per housing stock.
- Preserve raw rows and provenance; handle nonnumeric or missing required values transparently per metric, report exclusions and empty states, avoid inventing missing values. A record with same observed fields is not proof of same transaction.
- Q5 highest price refers to total transaction price SGD, not price/m²; public block/street labels display as available, not private unit identifiers. If ties occur in other user-defined selections, show all tied rows.

## 7. Planned visualization and interaction (subject to wireframe verification)
| Task | Intended encoding | Interaction |
|---|---|---|
| Q1 | Ranked horizontal bar, common scale for medians, sample count | Choose period and flat type; click town to update related panels |
| Q2 | Box plot with IQR tooltip or aligned numerical IQR | Select town and period; examine type distribution |
| Q3 | Time-series line with visible benchmark/previous period | Select type and relevant comparison years; show percent change |
| Q4 | Relationship plot with remaining lease and price/m² plus aligned group medians | Select town and type; compare explicit lease bands |
| Q5 | Detail table sorted by total price | Select town in ranking panel → scoped detail table; sort/retrieve highest |

The exact wireframe, click path, default state and performance are to be justified and verified in subsequent phases. A meaningful initial overview (e.g. 2026, 4-room, all towns) plus prior benchmark is a proposal, not yet final design. The required coordinated interaction must originate from selection in a plot (e.g. click town bar updates detail and distribution), not only a global filter. Avoid oversized bare-number KPI tiles and gauges. Use shared scales, descriptive labels, unambiguous units, accessible colour, explicit filter state, clear reset, and empty-state feedback. For geographic encoding, map is optional; source has town labels but no coordinates/boundaries, so a map is not mandatory.

## 8. Acceptance criteria and deliverables
- Five tasks can be answered correctly, without help, from public app. Compare answers with oracle above; collect clicks, timing and errors before submission. Do not fabricate testing.
- At least one coordinated panel interaction, initial view provides useful information, counts have normalized form, and repeat load under 5 seconds per guideline.
- Public Streamlit Community Cloud URL opens in incognito with no account/password; keep accessible until presentation week ends.
- Public GitHub repository contains app.py, dataset or reproducible acquisition script, requirements.txt, README. Do not publish NIM or other private information in public source unless needed and agreed.
- Six-page maximum PDF in lecturer's template: study case, motivation, five questions and targets, numbered wireframe/screens and task interaction paths, design rationales (encoding, default, denominators, missingness). Three links for final submission: PDF, app, repo.
- 8-minute live demo + 4-minute Q&A; both members speak and understand the entire app.
- Rubric: Evaluasi 1 30 points, Evaluasi 2 40 points, Evaluasi 3 30 points; five task successes alone 25 points.
- Use candid AI disclosure and actual evidence; no invented testing, users, or results. At project-definition finalization, no coding, repository creation or submission had occurred. FP-06 records the subsequent workspace bootstrap separately.

## 9. Source of project requirements
Course guideline: Panduan_Final_Project-V2.docx, sections 1–6, especially section 3 (case study, kinds of tasks, step/time targets, testing conditions). Live updated official registration form asked only dataset name/source plus identity and AI declaration; audience/questions belong in the report under that actual form. Teaching materials Week 2, 3, 4, 5, 12, 13 and 14 inform design, quality and implementation.

## 10. Decision status
The title, proposed persona, case study and five task wordings are finalized per user instruction at this stage. Verified answer oracle calculated from fixed CSV snapshot. Steps/times, interaction paths, default, code and usability results remain targets/proposals until verified. Any later material changes must be documented before evaluation.
