# Immutable source snapshot

- Dataset: **Resale flat prices based on registration date from Jan-2017 onwards**
- Publisher: Housing & Development Board (HDB), Singapore
- Source: https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view
- Licence: Singapore Open Data Licence, https://data.gov.sg/open-data-licence
- Retrieved: 1 January 2027 (WIB); coverage January 2017–December 2026 as published at retrieval.
- Attribution: Contains information from HDB via data.gov.sg, made available under the Singapore Open Data Licence. This student project is independent and not endorsed by HDB.

The gzip archive is a lossless copy of the downloaded CSV; it is **not** an updated live feed or cleaned dataset. Decompressed size: 24,540,324 bytes. Raw SHA-256: `2f1ba7f991c19d5df9724ba260b17eb26d1ba6826a98c8fd1f9007eadeabf391`. 248,021 observed records and 11 columns. Use `python -m src.snapshot` to check decompression, checksum, header, and record count. Do not replace the frozen source silently.

December 2026 values reflect the snapshot and may be revised by the publisher. Identical observed rows are retained (no unique transaction ID). Full EDA and semantic validation are FP-07.
