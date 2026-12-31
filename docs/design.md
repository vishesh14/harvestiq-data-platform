# HarvestIQ — Phase 1 Design Document

## Quantity unit and conversion

- Clean quantity unit: **Quintal (Qtl)**, 100 kg, as specified in BRD R5 (page 5).
- Source units in the twelve monthly files: **Qtl** (884 rows) and **Bags** (381 rows).
- Qtl: retain the quantity. Bags: multiply by 0.375 for paddy (37.5 kg per bag) or 0.5 for wheat (50 kg per bag), per BRD section 11. The design confirms the wheat rule.
- Flag unknown units or uncertain crop mappings for review before conversion.
- Clean tables use coded party identifiers. Keep names, phone numbers and addresses in restricted raw files only.
- First-slice conversion sample: March 2026, 31 source rows, 31 converted rows. Codes are assigned within this sample; cross-month identity mapping remains to be established before wider ingestion.

## Bansal and Sons Commission Agents | Data Foundation and Market Analytics

| Item | Detail |
|---|---|
| Client | Bansal and Sons Commission Agents |
| Client contact | Ankit Bansal |
| Project | HarvestIQ |
| Phase | Phase 1 — Data Foundation and Market Analytics |
| Release | v1.0.0 |
| Design version | 1.0 |
| Prepared | 21 December 2026 |
| Status | First slice and January farmer sheet approved by Ankit Bansal; delivery 14 January 2027 |

---

## 1. Purpose and approved first-slice scope

The approved first slice is a controlled, end-to-end validation of **one representative monthly transaction file**. It is intended to prove source preservation, row registration, approved transformations, validation, reconciliation and traceability before any wider build is considered.

The supplied archive covers **1 December 2025 to 30 November 2026** and contains twelve monthly CSV files. The archive inventory and the 48 exact repeated-copy references below document the available source material; they do not authorize processing or delivery beyond the approved first slice.

**Included in the first slice only:**

- Select one representative monthly file for the first-slice walkthrough; retain its original bytes unchanged.
- Register every source row in that file with source filename and original CSV row number.
- Apply the documented validation and row-disposition rules to that file, retaining an audit trail.
- Demonstrate the agreed 50 kg wheat-bag conversion and the HD-3086 / PBW-826 “Common wheat” reporting group where applicable.
- Demonstrate the 2.5% “yes” deduction only after the exact indicator and the `AMOUNT` business meaning are confirmed; do not calculate it while either is unresolved.
- Produce first-slice reconciliation evidence and a traceable sample output.

**Outside the original first slice:** full twelve-month ingestion, market-price integration or publication, MSP comparison, profitability/cost calculations, dashboard/report release, or any other Phase 1 expansion. The January farmer sheet is separately approved under Decision 3. The six deferred items remain excluded. No unverified Khanna price or MSP rate will be displayed or calculated.

Forecasting remains outside Phase 1 and is reserved for Release 2.0.

## 2. Source files and initial inventory

The supplied archive is `BANSAL_paddy_wheat_book_Dec25_Nov26.zip`. It contains the following twelve CSV files.

| Source file | Source rows |
|---|---:|
| `BANSAL_book_2025_12.csv` | 44 |
| `BANSAL_book_2026_01.csv` | 22 |
| `BANSAL_book_2026_02.csv` | 24 |
| `BANSAL_book_2026_03.csv` | 31 |
| `BANSAL_book_2026_04.csv` | 271 |
| `BANSAL_book_2026_05.csv` | 189 |
| `BANSAL_book_2026_06.csv` | 31 |
| `BANSAL_book_2026_07.csv` | 24 |
| `BANSAL_book_2026_08.csv` | 29 |
| `BANSAL_book_2026_09.csv` | 89 |
| `BANSAL_book_2026_10.csv` | 278 |
| `BANSAL_book_2026_11.csv` | 233 |
| **Total** | **1,265** |

All twelve files have the same 18-column header:

`TXN_NO, TXN_DATE, TYPE, PARTY_CODE, PARTY_NAME, MOBILE, VILLAGE, VARIETY, GRADE, QTY, UNIT, RATE, AMOUNT, MARKET, PAY_DATE, REMARKS, MOISTURE, COMMISSION`

### 2.1 Sale-amount and deduction base

The exact amount column present in every supplied monthly file is **`AMOUNT`**.

For the design, `AMOUNT` is the candidate transaction amount field. The 2.5% deduction rule below is specified against `AMOUNT` for rows where the client's applicable `yes` flag is recorded. Before the deduction is treated as a final financial measure, Ankit must confirm that `AMOUNT` represents the business amount on which the deduction is charged, rather than a different accounting amount. No alternative amount field is present in the supplied headers.

### 2.2 Sensitive fields

The raw files include `PARTY_NAME`, `MOBILE` and `VILLAGE`. These are restricted to controlled raw-data access. Farmer-facing codes / `PARTY_CODE` (or generated surrogate codes where needed) will be used in analytical outputs. Names and mobile numbers must not appear in dashboard outputs, logs, screenshots, demo video or repository artefacts.

## 3. Data flow

1. **Receive and preserve:** retain the twelve CSV files unchanged in the controlled input location; record file name, byte size, checksum and receipt date.
2. **Register source rows:** assign a stable `source_file` and `source_row_number` to every data row.
3. **Validate:** run column-level type, required-field, domain, date, numeric, unit and consistency checks on every build.
4. **Disposition:** mark each source row `loaded`, `loaded_with_correction` or `set_aside`; record the reason and any correction in a row-level audit table.
5. **Normalize:** standardize dates and market labels; retain original values; convert quantities to quintals using an approved bag-weight rule.
6. **Enrich:** match eligible transactions to daily public market price and arrivals data. Public data is stored as received and is never hand-edited.
7. **Model:** create clean fact and reference tables using documented SQL.
8. **Measure and report:** calculate approved measures once, publish the Streamlit dashboard, findings report and data quality note.
9. **Rebuild:** provide one documented command to rebuild the pipeline on a clean machine using Docker.

## 4. Source-row accounting and reconciliation

An initial exact-row comparison was run across the twelve supplied CSVs. The result is:

| Month | Source rows | Exact repeated copies set aside | Remaining rows loaded |
|---|---:|---:|---:|
| Dec 2025 | 44 | 2 | 42 |
| Jan 2026 | 22 | 6 | 16 |
| Feb 2026 | 24 | 6 | 18 |
| Mar 2026 | 31 | 3 | 28 |
| Apr 2026 | 271 | 4 | 267 |
| May 2026 | 189 | 6 | 183 |
| Jun 2026 | 31 | 5 | 26 |
| Jul 2026 | 24 | 6 | 18 |
| Aug 2026 | 29 | 2 | 27 |
| Sep 2026 | 89 | 2 | 87 |
| Oct 2026 | 278 | 2 | 276 |
| Nov 2026 | 233 | 4 | 229 |
| **Total** | **1,265** | **48** | **1,217** |

### 4.1 Initial accounting

| Disposition | Rows | Basis |
|---|---:|---|
| Loaded | 1,217 | Rows remaining after removing one copy of each exact repeated row |
| Loaded with stated correction | 0 | No value correction has been applied in this initial inventory |
| Set aside | 48 | Exact repeated copies, identified by full-row equality within each monthly file |
| **Accounted for** | **1,265** | Loaded + corrected + set aside |
| **Reconciliation difference** | **0** | Source rows − accounted rows |

**Important review note:** repeated `TXN_NO` values that are not identical full rows are not automatically removed. Some repeated transaction numbers have differing values (including quantity), and must be reviewed as possible split entries, source errors or duplicates. They remain in the initial inventory pending that review. The 48 set-aside rows are exact repeated copies only. Their source filenames and original CSV line numbers (header is line 1) are explicitly recorded in section 4.2 below. The earlier inventory counts are archive-level profiling evidence, not authorization to process all twelve files in the first slice.

### 4.2 Row-level register: 48 exact repeated copies set aside

Each listed row is an exact full-row repeat of the earlier retained row in the same monthly file. “Kept row” identifies the first occurrence; “set-aside row” is the later repeated copy. Row numbers are physical CSV line numbers, including the header as line 1. No repeated `TXN_NO` with differing row content is included in this list.

| # | Source filename | Set-aside source row | Matching kept row |
|---:|---|---:|---:|
| 1 | `BANSAL_book_2025_12.csv` | 20 | 4 |
| 2 | `BANSAL_book_2025_12.csv` | 44 | 3 |
| 3 | `BANSAL_book_2026_01.csv` | 10 | 7 |
| 4 | `BANSAL_book_2026_01.csv` | 17 | 5 |
| 5 | `BANSAL_book_2026_01.csv` | 19 | 4 |
| 6 | `BANSAL_book_2026_01.csv` | 20 | 8 |
| 7 | `BANSAL_book_2026_01.csv` | 21 | 3 |
| 8 | `BANSAL_book_2026_01.csv` | 23 | 3 |
| 9 | `BANSAL_book_2026_02.csv` | 9 | 7 |
| 10 | `BANSAL_book_2026_02.csv` | 17 | 14 |
| 11 | `BANSAL_book_2026_02.csv` | 19 | 8 |
| 12 | `BANSAL_book_2026_02.csv` | 21 | 14 |
| 13 | `BANSAL_book_2026_02.csv` | 22 | 6 |
| 14 | `BANSAL_book_2026_02.csv` | 23 | 6 |
| 15 | `BANSAL_book_2026_03.csv` | 7 | 4 |
| 16 | `BANSAL_book_2026_03.csv` | 18 | 14 |
| 17 | `BANSAL_book_2026_03.csv` | 26 | 8 |
| 18 | `BANSAL_book_2026_04.csv` | 153 | 35 |
| 19 | `BANSAL_book_2026_04.csv` | 163 | 141 |
| 20 | `BANSAL_book_2026_04.csv` | 194 | 118 |
| 21 | `BANSAL_book_2026_04.csv` | 197 | 177 |
| 22 | `BANSAL_book_2026_05.csv` | 24 | 13 |
| 23 | `BANSAL_book_2026_05.csv` | 31 | 9 |
| 24 | `BANSAL_book_2026_05.csv` | 85 | 32 |
| 25 | `BANSAL_book_2026_05.csv` | 157 | 32 |
| 26 | `BANSAL_book_2026_05.csv` | 162 | 130 |
| 27 | `BANSAL_book_2026_05.csv` | 170 | 48 |
| 28 | `BANSAL_book_2026_06.csv` | 7 | 4 |
| 29 | `BANSAL_book_2026_06.csv` | 9 | 2 |
| 30 | `BANSAL_book_2026_06.csv` | 21 | 18 |
| 31 | `BANSAL_book_2026_06.csv` | 27 | 8 |
| 32 | `BANSAL_book_2026_06.csv` | 30 | 23 |
| 33 | `BANSAL_book_2026_07.csv` | 4 | 2 |
| 34 | `BANSAL_book_2026_07.csv` | 13 | 2 |
| 35 | `BANSAL_book_2026_07.csv` | 15 | 6 |
| 36 | `BANSAL_book_2026_07.csv` | 19 | 11 |
| 37 | `BANSAL_book_2026_07.csv` | 23 | 6 |
| 38 | `BANSAL_book_2026_07.csv` | 25 | 2 |
| 39 | `BANSAL_book_2026_08.csv` | 26 | 18 |
| 40 | `BANSAL_book_2026_08.csv` | 28 | 18 |
| 41 | `BANSAL_book_2026_09.csv` | 41 | 13 |
| 42 | `BANSAL_book_2026_09.csv` | 49 | 23 |
| 43 | `BANSAL_book_2026_10.csv` | 67 | 15 |
| 44 | `BANSAL_book_2026_10.csv` | 261 | 216 |
| 45 | `BANSAL_book_2026_11.csv` | 56 | 24 |
| 46 | `BANSAL_book_2026_11.csv` | 184 | 42 |
| 47 | `BANSAL_book_2026_11.csv` | 193 | 160 |
| 48 | `BANSAL_book_2026_11.csv` | 215 | 180 |

**Register check:** 48 entries are listed above; they reconcile to the archive-level set-aside count of 48. The register records source provenance only and does not authorize further ingestion or duplicate-resolution work beyond the approved first slice.

The counts above are the initial inventory disposition, not a claim that all 1,217 loaded rows have passed every business validation. Validation failures discovered later will receive a new recorded disposition and the reconciliation table will be regenerated. No row may disappear silently.

## 5. Validation and correction rules

Validation runs on every column on every rebuild. The original value is retained alongside any standardized or corrected value.

| Column(s) | Validation |
|---|---|
| `TXN_NO` | Required; trim whitespace; flag repeated transaction numbers for review. |
| `TXN_DATE`, `PAY_DATE` | Parse supported date formats; reject impossible dates; retain parse failures for review. `PAY_DATE` may be blank where payment is not recorded. |
| `TYPE` | Required; profile distinct values and map to an approved transaction-type reference without losing the original text. |
| `PARTY_CODE` | Check missing values and format; use coded identity in analytics. |
| `PARTY_NAME`, `MOBILE`, `VILLAGE` | Restricted personal/contact fields; never publish in outputs. Missing values are not fabricated. |
| `VARIETY`, `GRADE` | Required; preserve original variety and grade; apply only documented grouping rules. |
| `QTY`, `RATE`, `AMOUNT` | Parse as numeric; flag blanks, non-numeric values, zero/negative values and arithmetic outliers for review. Do not silently overwrite. |
| `UNIT` | Validate against observed units and approved unit reference. Current files contain `Qtl` and `Bags`. |
| `MARKET` | Preserve raw label; map approved aliases to a canonical market only after confirmation. Blank and `Direct` values are not assumed to be mandi observations. |
| `MOISTURE`, `COMMISSION` | Parse numeric where present; preserve blanks as missing, not zero; validate ranges once business definitions are confirmed. |
| `REMARKS` | Retain in restricted raw data; profile test/void/cancel indicators and record any set-aside reason. |

### 5.1 Duplicate and test-row treatment

- Exact full-row repeated copies within a monthly file: set aside one copy and retain the kept row plus duplicate reference in the audit register.
- Repeated `TXN_NO` with differing row content: flag for human review; do not deduplicate solely on transaction number.
- Test, cancelled or void rows: set aside only when identifiable from source evidence or client confirmation; record the exact reason and source row.
- Cross-month repeated transaction numbers: review with month and source-row context before any removal.
- Every disposition is reproducible and visible in the data quality note.

## 6. Units, crop grouping and business rules

### 6.1 Quantity unit

The common analytical quantity unit is **quintal (qtl)**. The original `QTY` and `UNIT` are retained.

- `Qtl`: quantity is already in quintals.
- `Bags`: convert using **50 kg per bag**, i.e. 0.5 quintal per bag.
- `qty_qtl = QTY` for Qtl rows.
- `qty_qtl = QTY × 0.5` for Bags rows.

The 50 kg bag rule is the design rule for this project and must be applied consistently.

### 6.2 Wheat variety grouping

`HD-3086` and `PBW-826` are grouped under **“Common wheat”** for reporting. The original `VARIETY` value remains available in the detailed table so the grouping does not erase variety-level traceability.

### 6.3 2.5 per cent “yes” deduction

For a transaction whose applicable deduction indicator is recorded as **`yes`**, calculate:

`deduction_amount = AMOUNT × 0.025`

For other values, no 2.5% deduction is applied. Preserve the source indicator and the calculated deduction separately. The source header supplied in the twelve files does not contain a separately named yes/no deduction column; the applicable indicator and its source location must be identified and confirmed with Ankit before this measure is activated. `AMOUNT` is the identified candidate amount base, subject to the business confirmation in section 2.1. Do not infer `yes` from remarks or other fields.

### 6.4 Lifting delay and payment timing

Where an agency payment due date is missing, use the sale/transaction date as the reference date for the lifting-delay check, as agreed in the design discussion. If the event date needed to calculate an actual delay is absent, flag **“lifting delay”** for review and do not invent a duration. Keep payment delay and lifting delay as distinct concepts; `PAY_DATE` alone does not establish the lifting event date.

### 6.5 MSP rule

**No MSP figure may be used unless its official notification is identified and verified.** For every MSP rate included, record the official notification title/name, date, notification number, crop/category, applicable season/year, rate and unit, and official source URL. If any item is unverified, leave the MSP rate unavailable (null), do not substitute a remembered or secondary-source rate, and do not calculate an MSP comparison for that rate.

## 7. Public market data — Agmarknet

The market comparison source will be one of:

- Agmarknet (`agmarknet.gov.in`), or
- the data.gov.in **“Variety-wise Daily Market Prices”** dataset.

The selected source must provide daily prices and arrivals for the client's relevant commodity, variety and markets for the same twelve-month period (1 December 2025–30 November 2026), to the extent published.

For every download, retain:

- dataset/source name and publisher;
- dataset or resource identifier and URL;
- download date/time;
- covered date range, market, commodity and variety;
- original downloaded file unchanged;
- file checksum;
- missing dates / unavailable market-day observations;
- transformation and matching rules.

Public market data must never be manually edited. Corrections to the client's transaction data must not be applied to the public dataset. Market-name aliases and commodity/variety mappings must be documented separately. A transaction is compared only when market, commodity/variety and date can be matched under the approved rules. No market price is invented or carried forward to fill missing days.

**Source selection remains a controlled implementation decision:** confirm the exact Khanna market identity and the preferred public dataset/resource before market comparisons are published. “Khanna”, “KHANNA”, “Khanna mandi” and “Khanna Mandi” are observed raw labels; canonical mapping requires confirmation. “Direct” is not treated as a mandi market.

## 8. Data model

| Table | Grain / purpose | Key fields |
|---|---|---|
| `source_file_register` | One row per received monthly file | `source_file_id`, file name, period, checksum, received date, source row count |
| `source_row_register` | One row per source row, including set-aside rows | `source_file_id`, source row number, `TXN_NO`, disposition, reason, correction record |
| `fact_transactions` | One accepted transaction row | transaction key, date, party code, type, crop/variety, grade, quantity, unit, `qty_qtl`, rate, `AMOUNT`, market, payment date |
| `dim_market` | Approved market names and aliases | canonical market, raw alias, approval reference |
| `dim_commodity_variety` | Crop and variety mapping | commodity, original variety, reporting group |
| `fact_market_daily` | One public market/commodity/variety/date observation | source, market, commodity, variety, date, min/modal/max price, arrivals, unit |
| `msp_rates` | One verified official MSP rate | crop/category, season/year, rate, unit, notification metadata, URL |
| `fact_transaction_market_comparison` | Eligible transaction-to-market-day comparison | transaction key, matched market date, client rate, market reference price, difference |
| `fact_costs` | Approved cost entries at agreed grain | cost category, date, amount, source reference |
| `fact_profitability` | Approved profitability grain | revenue, deductions, costs, net realisation, margin measures |

All clean tables are built from version-controlled SQL. Each measure is defined once in the semantic/measure layer and reused by dashboard and report.

## 9. Measures and definitions

| Measure | Definition / rule |
|---|---|
| Transaction quantity (qtl) | Sum of `qty_qtl` for included transaction types. |
| Client transaction rate | Source `RATE`, with its unit and transaction-type interpretation retained. |
| Client amount | Source `AMOUNT`; candidate base pending confirmation as described in section 2.1. |
| Deduction amount | `AMOUNT × 2.5%` only for confirmed applicable `yes` rows. |
| Market reference price | Published daily price selected from the approved public dataset and matching rule; record whether modal/min/max is used. |
| Price difference | Client transaction rate minus matched market reference price, only for valid matches with comparable units. |
| Price paid / received vs market | Report separately by transaction direction/type; do not mix purchases and sales. |
| Margin / net realisation | Calculate only after the client approves the cost categories and treatment of commission, deductions and other costs. |
| Payment delay | Difference between transaction/sale date and `PAY_DATE`, where both dates are present and business meaning is confirmed. |
| Lifting delay | Flag according to section 6.4; no duration where the required event date is missing. |

The exact transaction-type mapping for “paid” versus “received” and the market price statistic (modal, minimum, maximum or another approved measure) must be confirmed before final measures are published.

## 9.1 Farmer's Own Lot Calculation — January Release

The proposed January release will include a farmer-level
lot calculation after moisture adjustment.

### Required fields

| Field | Description |
|---|---|
| Farmer Code | Unique farmer reference |
| Crop Variety | Pusa 1121 |
| Gross Lot Quantity | Original quantity in quintals |
| Measured Moisture | Recorded moisture percentage |
| Moisture Deduction | Deduction calculated using the client-approved rule |
| Net Lot Quantity | Quantity after moisture deduction |
| Market Price | Verified Khanna Pusa 1121 modal price |
| Estimated Lot Value | Net quantity multiplied by applicable price |

### Calculation

Net Lot Quantity = Gross Lot Quantity - Moisture Deduction

Estimated Lot Value = Net Lot Quantity × Verified Market Price

Ankit has accepted the 14% standard and the following rule. Above 14%, net quantity = gross quantity × (100 − measured moisture %) / 86. At or below 14%, net quantity equals gross quantity. Moisture deduction = gross quantity − net quantity.

If the exact Pusa 1121 market price is unavailable for a date,
the estimated lot value will display "Not available".
The system must not use another variety's price.

### Validation

- Validate moisture percentage and quantity.
- Verify the deduction calculation.
- Verify the net quantity.
- Verify the market price and its reporting date.
- Test missing-price scenarios.
- Retain calculation traceability.

### Scope

This addition is approved for the January release.
It is not part of the previously approved first slice.
Written client approval has been received for this addition.

## 10. Decision log — four open decisions and named owners

| Open decision | Current treatment | Named owner(s) | Next action |
|---|---|---|---|
| Exact sale-amount column / deduction base | `AMOUNT` is the exact amount column in all twelve source headers and is the candidate base. Its business meaning and the source location of the applicable `yes` indicator remain to be confirmed. Do not activate the deduction until both are confirmed. | **Bathina Venkata Sailaja** — inspect and document source fields; **Ankit Bansal** — confirm accounting meaning and deduction basis. | Record the exact source indicator field (if present) and obtain Ankit's confirmation that `AMOUNT` is the amount on which the 2.5% deduction is charged. |
| Khanna market-price source and price basis | Show only verified Khanna Pusa 1121 modal prices; otherwise display Price not reported. See Decisions 1 and 3. | **Bathina Venkata Sailaja** — identify and document candidate source; **Ankit Bansal** — approve market identity, source and price basis. | Identify the exact public resource, URL, update frequency and suitable price statistic; written approval for the January sheet is recorded in Decision 3; verify the source record before publication. |
| Duplicate review | The 48 exact repeated copies are itemized in section 4.2. Repeated `TXN_NO` values with differing content remain flagged, not automatically removed. | **Bathina Venkata Sailaja** — maintain the row-level register and review; **Visesh** — technical support; **Ankit Bansal** — decide disputed business cases. | Review non-identical repeated transaction numbers and record a disposition for each; do not silently delete records. |
| Cost categories | No profitability or net-realisation calculation will be produced until cost categories and treatment of commission/deductions are agreed. | **Ankit Bansal** — define and approve business cost scope; **Bathina Venkata Sailaja** — map approved categories to source fields. | Ankit to confirm the categories; Sailaja to document source mappings only after approval. |

### Agreed controls (not open decisions)

- Wheat bags are **50 kg**; `Bags` convert at 0.5 quintal per bag.
- `HD-3086` and `PBW-826` are grouped as **“Common wheat”**, while retaining original variety.
- The **2.5% “yes” deduction** rule is retained, but activation is blocked by the open deduction-base/indicator confirmation above.
- Where the agency payment due date is missing, use the sale date as the reference date and flag **“lifting delay”**; do not invent a duration without the relevant event date.
- No MSP figure may be used without the matching verified official notification and its required metadata.
- Archive-level row counts are 1,265 source rows, 1,217 remaining after exact-repeat set-asides, 0 corrected in the initial inventory, 48 set aside, and reconciliation difference 0. These are inventory counts, not evidence that all twelve files have been built or business-validated.

## 11. Quality checks and acceptance evidence

The pipeline will produce machine-readable run logs and a data quality note covering:

- for the approved first slice, the selected representative file is received and read;
- file checksums and source row counts;
- column presence, types, required values and allowed domains;
- date parsing and date-range checks;
- numeric checks for quantity, rate, amount, moisture and commission;
- unit validity and 50 kg bag conversion;
- exact duplicate copies, repeated transaction numbers and test/cancelled row review;
- row-level dispositions and reconciliation difference (must be zero);
- original-to-canonical market mapping and unmatched market records;
- public-data source, download date, missing days and match coverage;
- MSP notification evidence for every rate used;
- measure-level checks, including deduction calculation and price-unit comparability;
- privacy scan of dashboard, logs, report, demo and repository outputs.

A failed check must be surfaced with a reason. No silent dropping, manual alteration of public data or fabricated values is permitted.

## 12. Technology and repository approach

- Python 3.11+
- DuckDB over Parquet for reproducible analytical storage and SQL transformations
- Polars or pandas for ingestion and profiling
- Pandera or Great Expectations for schema and data-quality validation
- Streamlit for the client dashboard
- Docker for a consistent clean-machine rebuild
- GitHub Actions for automated checks and build validation
- GitHub for version-controlled source, SQL, tests, documentation and release tags

The raw monthly transaction files and any personal data remain outside public repository outputs. Secrets are supplied through environment variables and are never committed.

## 13. Deliverables for v1.0.0

1. Tagged source release `v1.0.0`.
2. Streamlit dashboard address.
3. Run logs for all twelve monthly files.
4. Data quality note with row accounting, exceptions and market-data coverage.
5. Approved design document.
6. Findings report of no more than six pages.
7. Release note.
8. Demo video of no more than eight minutes.
9. One-command clean-machine rebuild instructions.

## 14. Working agreement, milestones and approval gate

- Consolidate client questions into one list.
- Obtain design approval before the build proceeds beyond the first data slice.
- Send Friday status notes.
- Respond to one Week 2 change request within two working days, stating scope, effort, risk and what moves out if accepted.
- Present acceptance findings on **5 January**.
- Conduct the client walkthrough in the last week.
- Forecasting remains Release 2.0 and is not included in Phase 1.

**Approval gate:** Ankit approved the first slice and January daily farmer sheet change request. Only market-price and MSP work needed for the sheet is authorized. The six deferred items remain outside January scope. Other open decisions retain their named owners and controls.

### January Change Request — Proposed Effort

| Activity | Estimated effort |
|---|---:|
| Agmarknet record verification | 0.5 day |
| Decision log and source documentation | 0.5 day |
| Farmer lot calculation implementation | 1 day |
| Testing and validation | 1 day |
| Total | 3 working days |

Approved delivery: 14 January 2027, before the client release on 15 January 2027. Plan three working days on 12–14 January, including testing, with required inputs available by 11 January.

Assumptions:
- Client confirms the moisture deduction formula.
- Required source records are accessible.
- Client approves the proposed change request.
- Delivery date is subject to receiving the required confirmations
  and access by 23 December 2026.

The January change request does not authorize the deferred
profitability, cost-category or forecasting work.

---

**Prepared by:** Bathina Venkata Sailaja  
**Team:** Team 8  
**Client:** Bansal and Sons Commission Agents


### Decision 1: Pusa 1121 Market Price

- Date: 21 December 2026
- Client confirmation: Pusa 1121 is the basmati variety traded by Bansal and Sons.
- Required market: Khanna APMC, Punjab.
- Required source: Official Agmarknet.
- Required price: Pusa 1121 modal price in ₹/quintal.
- Verification status: No exact Khanna Pusa 1121 record appears in the supplied CSVs. The latest supplied commodity report has no market or variety fields. An exact historical or current official record has not been established; verify against the official source before publication.
- Previous reference: Khanna Paddy (Basmati), 1121 Grade Range-1, reportedly 8 January 2026 at ₹2,850/quintal, is an unverified candidate only. It identifies a specific 1121 grade but is not confirmed as Pusa 1121. Never substitute it.
- Reporting rule: The sheet price must represent Pusa 1121.
- Missing-price rule: If no exact Pusa 1121 price is reported for a date, display "Price not reported" and leave the price and estimated lot value unavailable.
- No substitution: A different variety must never be displayed as the Pusa 1121 price.
- Reference rule: A nearest available record may be shown separately, clearly labelled with its actual variety, market, date and price.
- Responsible: Bathina Venkata Sailaja.
- Release condition: Verify the actual record and document the result before publishing the price.
### Decision 2: Moisture and delivery

- Client accepted 14% standard moisture and three working days including testing.
- Above 14%, net quantity = gross quantity × (100 − measured moisture %) / 86. At or below 14%, net quantity equals gross quantity. Deduction = gross minus net quantity. Lot value = net quintals × verified Pusa 1121 price per quintal.
- Ankit approved the change request in writing. Delivery is 14 January 2027 ahead of the 15 January release.


### Decision 3: January change approval

- Ankit Bansal approved the daily farmer sheet with Khanna Pusa 1121 price, verified MSP and farmer lot value after the 14% moisture rule.
- Effort is three working days including testing. Delivery is 14 January 2027 for the 15 January release.
- Only show a verified exact Khanna Pusa 1121 Agmarknet price. On days with no verified reported price, show "Price not reported" and leave the price-based lot value unavailable.
- MSP requires the official notification and metadata in section 6.5.
- Deferred items remain full twelve-month ingestion, historical Khanna price integration and comparison, full MSP comparison and analysis, profitability and net-realisation calculations, cost-category mapping and detailed expense analysis, and broader historical dashboard and report release.


### Decision 4: Public market data gaps (Week 3)

- Status: Complete for the public files received. The source note and gap list are recorded, source checksums are unchanged, and no estimates or substitutions were made.
- Separate dependency: market-level daily records for Khanna and Samrala over the BRD period are not present in the files received.

- Client direction: use the public market data available, do not fill gaps with estimates, and record missing market days.
- Required markets: Khanna and Samrala. Required period: 1 December 2025 through 30 November 2026.
- The supplied market-wise price and arrival report has columns for 17, 18 and 19 December 2026 but no market field. Those observations cannot be assigned to Khanna or Samrala.
- The supplied variety-wise daily snapshot contains observations dated 22 December 2026 and no Khanna or Samrala records. Record 22 December 2026 as missing for both markets in that snapshot.
- For the required period, the available files contain no market-level observations for Khanna or Samrala. Record the missing-data ranges as 1 December 2025 through 30 November 2026 for each market. Actual market closures versus unreported data cannot be distinguished from these files.
- Do not estimate, carry forward, or substitute values. Keep missing prices and arrivals null.
- Source files remain unchanged. Source and preserved-copy SHA-256 values match, as recorded in docs/data_source_note.md.


- Week 3 audit result: 135 rows in the supplied daily snapshot, zero matching Khanna or Samrala rows, and 730 absent calendar-date/market combinations across the BRD period. The machine-readable list is data/processed/public_market_missing_days.csv. Market-open status is unknown. Source SHA-256 checksums match before and after the read/filter audit; source files were not edited.


- Source retrieval follow-up: CEDA returned no rows for the queried Khanna/Ludhiana requests in the BRD period. The e-NAM dashboard state list did not load and its state-list request returned a server error. Do not treat either outcome as a confirmed market closure. Full-period market-data acquisition remains blocked; continue to keep gaps unfilled.
### Decision 5: Transaction Amount and Rate Clarification

Date: 31 December 2026
Source: Client clarification from Ankit Bansal

- The original transaction amount will be retained.
- Differences between recorded and calculated amounts
  will be flagged for review.
- Additional charges or deductions remain unconfirmed.
- Rates are quoted per quintal.
- Quantities recorded in bags will be converted into
  quintals using the respective crop weight before
  calculating the amount.
- One wheat bag is equivalent to 50 kg (0.5 quintal).