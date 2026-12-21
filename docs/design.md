# HarvestIQ — Phase 1 Design Document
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
| Status | Revised for client review; approval required before build proceeds beyond the first data slice |

---

## 1. Purpose and scope

Phase 1 will create one traceable, checked view of the client's twelve months of paddy and wheat transactions and compare eligible transactions with real public market prices and arrivals for the relevant commodity, variety, market and date.

The Phase 1 period represented by the supplied transaction archive is **1 December 2025 to 30 November 2026**.

In scope:

- Ingest all twelve monthly files without overwriting or manually editing the originals.
- Register every source row and record its disposition.
- Validate every column, review duplicate and test-row candidates, and reconcile source counts.
- Normalize quantities to quintals while retaining original quantity and unit.
- Build documented clean tables and define each measure once.
- Bring in daily public market prices and arrivals from Agmarknet or the data.gov.in “Variety-wise Daily Market Prices” dataset, recording source, download date and missing days.
- Calculate client measures only where source fields and business rules support them.
- Deliver a Streamlit dashboard, findings report (maximum six pages), data quality note and release artefacts.

Out of scope for this release: forecasting. Forecasting is reserved for Release 2.0.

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

**Important review note:** repeated `TXN_NO` values that are not identical full rows are not automatically removed. Some repeated transaction numbers have differing values (including quantity), and must be reviewed as possible split entries, source errors or duplicates. They remain in the 1,217-row initial load pending that review. The 48 set-aside rows are exact repeated copies only. The row-level register will list each set-aside file, source row number, transaction number and reason.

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

## 10. Decision log and named owners

| Decision | Current design position | Owner / approver |
|---|---|---|
| Sale-amount column | `AMOUNT` is the exact amount column in all 12 files and is the candidate deduction base. Confirm its business meaning and deduction base. | **Bathina Venkata Sailaja** — inspect and document source; **Ankit Bansal** — confirm accounting meaning. |
| Khanna public market source | Use Agmarknet or data.gov.in “Variety-wise Daily Market Prices”; exact resource and canonical Khanna mapping must be selected and recorded before comparison. | **Bathina Venkata Sailaja** — identify, document and test source; **Ankit Bansal** — approve market identity and source basis. |
| Duplicate review | Set aside 48 exact repeated copies in the initial inventory. Repeated `TXN_NO` rows with differing content remain flagged for review, not automatically deleted. | **Bathina Venkata Sailaja** — maintain row-level duplicate register and review; **Visesh** — support technical review; **Ankit Bansal** — decide disputed business cases. |
| Cost categories | Profitability and net-realisation calculations require an agreed list of cost categories and treatment of commission/deductions. No unapproved categories will be invented. | **Ankit Bansal** — define/approve business cost scope; **Bathina Venkata Sailaja** — map approved categories to source fields and tables. |
| Row counts and reconciliation | Initial source count 1,265; 1,217 loaded; 0 corrected; 48 exact duplicate copies set aside; difference 0. Recompute after full validation. | **Bathina Venkata Sailaja** — row register and reconciliation; **Visesh** — review pipeline/count checks. |
| Lifting event date | Use transaction/sale date as reference where agency payment due date is missing; flag if actual event date is unavailable and do not invent duration. | **Bathina Venkata Sailaja** — inspect available fields; **Ankit Bansal** — confirm business interpretation. |
| MSP applicability | No rate without named, verified official notification and all required metadata. | **Bathina Venkata Sailaja** — verify notification; **Ankit Bansal** — confirm applicable crop/category/season. |
| 50 kg bag and wheat group | Bags convert at 50 kg; HD-3086 and PBW-826 report under “Common wheat”, retaining original variety. | **Bathina Venkata Sailaja** — implement; **Ankit Bansal** — confirm business rule. |
| 2.5% deduction | Apply only to confirmed `yes` rows, using `AMOUNT` as candidate base pending confirmation. | **Bathina Venkata Sailaja** — implement after confirmation; **Ankit Bansal** — confirm indicator and base. |

## 11. Quality checks and acceptance evidence

The pipeline will produce machine-readable run logs and a data quality note covering:

- all twelve expected monthly files received and read;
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

**Approval gate:** This document is submitted for Ankit Bansal's review. The team will not proceed beyond the first data slice until written approval or written permission to proceed is received. Open decisions in section 10 must be resolved or explicitly accepted as limitations before the affected measures are released.

---

**Prepared by:** Bathina Venkata Sailaja  
**Team:** Team 8  
**Client:** Bansal and Sons Commission Agents
