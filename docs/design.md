# Basmati vs Government MSP — Design Notes

**Client:** Ankit Bansal, Bansal and Sons Commission Agents  
**Status:** Revised draft — pending client approval  
**Document version:** 0.2  
**Prepared:** 19 December 2026

> **Approval control:** This document is for review. Do not build beyond the first data slice until the client has approved this design in writing.

## Requirement status summary

| Client requirement | Current document status |
|---|---|
| Wheat bag = 50 kg | Included — one wheat bag is treated as 50 kg. |
| HD-3086 and PBW-826 = Common wheat | Included — both varieties are grouped as `Common wheat`, with original values retained. |
| Yes deductions = 2.5% | Included — a 2.5% deduction is applied when the normalised flag is `yes`. |
| Missing due date → sale date and lifting delay flag | Included — sale date is used as the reference date and the row is flagged `lifting delay`. |
| Row-by-row accounting | Method documented; actual loaded/corrected/set-aside counts are pending inspection and processing of the 12 monthly files. |
| Checks and risks | Included. |
| Official MSP notification details | No MSP figures are currently included or used. Any future MSP figure must have a verified official notification name, date, number and URL before use. |
| Exact Khanna public market data source | Not yet decided. No Khanna price will be used until the exact public source and price field are agreed. |

**Client summary (one line each):**
- Wheat bag: 50 kg per bag.
- Wheat grouping: HD-3086 and PBW-826 are grouped as `Common wheat`.
- Deduction: rows with a `yes` deduction flag receive a 2.5% deduction.
- Lifting delay: when the agency payment due date is missing, use the sale date as the reference date and flag the row as `lifting delay`.


## 1. Purpose and scope

Compare the financial outcome of selling Basmati in the open market using Khanna mandi market-price data with the applicable government MSP option, using the client's 12 monthly transaction/book files.

The comparison must use comparable periods, quantities, units, crop categories and eligible procurement categories. Do not treat Basmati and another paddy category as the same product. Confirm procurement eligibility before presenting MSP as an available option.

## 2. Data flow

1. Preserve each of the 12 monthly source files unchanged and assign a source-file identifier.
2. Load every source row into a staging table, retaining the source filename and original row number.
3. Standardise column names, dates, numeric formats and units in a documented transformation step.
4. Apply only the agreed corrections listed in Section 5. Retain the original value, corrected value and correction reason.
5. Validate and classify every source row using the row-accounting statuses in Section 6.
6. Load the validated records and public reference data into the output tables.
7. Calculate comparable revenue, costs and net returns, then run the checks in Section 8.
8. Record unresolved issues and assumptions in the decision log (Section 10).

## 3. Tables and how they are built

| Table | How it is built | Key fields |
|---|---|---|
| `source_row_register` | One register entry for every row in every monthly file, created during ingestion before cleaning. | `source_file`, `source_row_number`, `load_status`, `reason`, `correction_applied`, `loaded_transaction_id` |
| `annual_transactions` | Union of the 12 monthly files after standardisation and approved corrections. Preserve a link to the source row. | `transaction_id`, `source_file`, `source_row_number`, transaction/sale date, crop/variety, quantity, unit, income, expense, deduction flag, agency due date, lifting/payment event date where present |
| `khanna_market_prices` | Public Khanna mandi observations imported with their source, publication/observation date and original units retained. | date, mandi, crop/variety, grade, price type, price, unit, source URL/reference, retrieval date |
| `msp_rates` | Official MSP values entered only after matching the relevant agricultural year and eligible crop/category to the official notification. | agricultural year, crop/category, MSP rate, unit, notification title, notification date, notification number, official source URL |
| `profitability_comparison` | Derived from validated transactions and matched public reference prices/rates using consistent units and periods. | option, crop/category, quantity, gross revenue, deductions, allocated costs, net return, period, unit, reference source |

Exact source columns and final data types must be confirmed against the 12 monthly files. The current design notes do not contain those files or their schemas, so the fields above are proposed pending source inspection.

## 4. Public market and MSP data sources

### 4.1 Khanna mandi market prices
**Source status: not yet decided.** The exact public Khanna mandi website/data endpoint has not yet been identified and agreed for this project. Until the source is confirmed, no Khanna mandi price will be imported or used in the profitability comparison.

**Interim display rule:** in any report or comparison sheet, show the Khanna market-price field as blank/null (not zero) and display the note `Khanna market price source pending confirmation — no verified price loaded`. Mark the comparison status as `Incomplete — pending source confirmation`. Do not calculate or display a Khanna-based revenue/net-return result until a verified source and price observation are approved. Retain the source name, URL, observation date, retrieval date, price type, variety/grade and unit fields for later traceability.

Before using Khanna prices, confirm the exact public website/data endpoint, URL, fields available, update frequency and the price field selected for the comparison with the client. Do not substitute an unverified price or silently treat minimum, maximum and modal prices as interchangeable.

### 4.2 Government MSP
**MSP figure status: no MSP figures are currently included or used in this design or comparison.** No MSP rate may be added to the analysis unless its official Government of India notification has first been verified. For each future MSP figure used, record all of the following:
- official notification title/name;
- notification date;
- notification number;
- crop/category and agricultural year;
- rate and unit; and
- official government URL or document reference.

**Current treatment:** because the applicable agricultural year/category and official notification references have not yet been verified, the MSP register remains blank and no unreferenced MSP figure will be shown, calculated or compared. Populate this register from the relevant official notification before using any MSP figure.

| Agricultural year | Crop/category | MSP rate and unit | Official notification name | Date | Notification number | Official URL |
|---|---|---:|---|---|---|---|
| No MSP figure currently used | — | — | — | — | — | — |

## 5. Client-specified processing rules

1. **Wheat bag weight:** use 50 kg per bag. Convert quantities to a common unit before comparing or aggregating.
2. **Wheat grouping:** map both `HD-3086` and `PBW-826` to the reporting group `Common wheat`. Preserve the original variety value as well as the reporting group.
3. **Deductions:** where the relevant deduction field is `yes` (case/whitespace normalised), calculate a deduction of 2.5% of the applicable sale amount. Where it is `no`, apply no deduction. Retain the source flag and calculated deduction amount. **The exact source column name for the sale amount has not yet been identified because the 12 monthly transaction files and their schemas have not been inspected in this workspace.** Do not guess a column name or calculate the deduction until the source files are inspected, the exact column is recorded here, and the mapping is confirmed.
4. **Lifting delay:** where an agency payment due date is absent, use the sale date as the reference date and flag the row as `lifting delay`. Retain the missing-due-date indicator and the date used. If a lifting/payment event date exists, use it to calculate the elapsed days from the sale-date reference; if no event date exists, retain the flag but do not invent a delay duration.
5. **MSP references:** use only verified official notifications with the name, date and notification number recorded as specified in Section 4.2.

## 6. Row-by-row accounting and reconciliation

Every row in every one of the 12 monthly source files must appear in `source_row_register` and receive exactly one final status:

| Status | Meaning | Required evidence |
|---|---|---|
| `loaded` | Row loaded without a correction. | Source file and row number, destination transaction ID |
| `loaded with stated correction` | Row loaded after an explicit, traceable correction. | Original value, corrected value, correction rule/reason, destination transaction ID |
| `set aside` | Row not loaded into the analytical transaction table. | Written reason, source file and row number, reviewer/resolution status |

Reconciliation procedure:
- Record the physical/data row count for each source file before processing, excluding only header rows and documenting any other excluded lines.
- Count source rows by file and compare with the sum of the three final statuses.
- Confirm that each source row has exactly one register entry and exactly one final status.
- Confirm that every loaded transaction links back to one source file and source row.
- Report counts for `loaded`, `loaded with stated correction` and `set aside` by month and in total.
- Investigate any count mismatch; do not mark the month reconciled until the difference is explained.
- Keep a separate list of set-aside rows with reasons. Never delete or silently drop a row.

**Reconciliation output:** monthly source row count, loaded count, corrected count, set-aside count, accounted-for total and reconciliation difference. The reconciliation difference must be zero before the relevant file is declared reconciled.

**Current execution status (not yet reconciled):** the row-accounting method is defined, but actual source-row counts have not yet been produced. The 12 monthly source files must be inspected and ingested before loaded, corrected and set-aside counts can be stated. No count is to be estimated or represented as complete.

| Reconciliation measure | Current value |
|---|---:|
| Monthly source files expected | 12 |
| Source rows counted | Pending source-file inspection |
| Loaded | Pending |
| Loaded with stated correction | Pending |
| Set aside | Pending |
| Accounted-for total | Pending |
| Reconciliation difference | Pending — must be 0 before reconciliation is declared complete |

**Owner:** Bathina Venkata Sailaja — inspect each monthly file, populate the row register and produce the per-file and annual counts. Team lead Visesh — support repository coordination/review. Ankit Bansal — review any business-rule exceptions and set-aside reasons requiring client decisions.

## 7. Measures

- **Gross revenue** = quantity sold × realised selling price, after converting quantity and price to compatible units.
- **Deduction amount** = applicable sale amount × 2.5% when the deduction flag is `yes`; otherwise zero.
- **Total cost** = sum of applicable production and selling expenses included in the agreed scope.
- **Net return** = gross revenue − deduction amount − total cost.
- **Profit per quintal** = net return ÷ quantity in quintals, where quantity is positive.
- **Profit per acre** = net return ÷ cultivated acres, only if reliable land-area data is available.

For wheat, 50 kg is one bag; 20 such bags equal 1,000 kg (one metric tonne). Convert all quantities to a common unit before comparison. Confirm the exact sale-amount field used for the 2.5% deduction from the source schema.

## 8. Data checks

1. All 12 expected monthly files are present and readable.
2. Required columns and data types are checked against each file's actual schema.
3. Source row counts are recorded before transformation.
4. Every source row has exactly one row-register entry and one final status.
5. Monthly and annual row-accounting totals reconcile; reconciliation difference is zero.
6. Duplicate candidates are identified using source-appropriate keys and reviewed; no row is removed without a recorded reason.
7. Missing dates, quantities, prices, expense values and due dates are reported.
8. Sale dates, due dates and event dates are valid dates; date order anomalies are flagged for review.
9. Wheat bag quantities use 50 kg per bag and unit conversions are tested.
10. `HD-3086` and `PBW-826` map to `Common wheat`, while original variety values remain available.
11. `yes` deduction rows calculate at 2.5%; `no` rows calculate at zero; sample calculations are independently checked.
12. Rows missing an agency payment due date are flagged `lifting delay` and use sale date as the reference date.
13. Khanna prices match the relevant date, mandi, crop/variety, grade, price type and unit.
14. Each MSP figure is supported by the official notification name, date, notification number, agricultural year, eligible category and unit.
15. Revenue, deductions, costs and net-return calculations are checked using hand-calculated sample rows.
16. Aggregated income and expense totals are reconciled to the source books where possible.
17. All set-aside rows have written reasons; all corrections have before/after values and a reason.

## 9. Risks and mitigations

| Risk | Potential impact | Mitigation / treatment |
|---|---|---|
| MSP figure is not tied to the correct official notification | Incorrect or unauditable comparison | Do not use the figure until notification name, date, number, category and year are verified. |
| Basmati is compared with an ineligible or non-equivalent MSP category | Misleading selling-option comparison | Validate procurement eligibility and show category differences clearly. |
| Khanna market price type or grade is mismatched | Revenue estimate may be overstated or understated | Record price type, grade, date and unit; agree the comparison price basis. |
| Missing or inconsistent source columns | Incorrect mapping or incomplete measures | Inspect all 12 schemas; document mappings and unresolved fields before loading. |
| Rows are dropped or duplicated during consolidation | Incomplete or overstated totals | Use the source row register and zero-difference reconciliation. |
| Incorrect bag weight or unit conversion | Incorrect quantities and financial results | Apply 50 kg per wheat bag and test conversions. |
| Deduction applied to the wrong base amount | Incorrect net return | Confirm the source sale-amount field and test 2.5% calculations. |
| Missing agency due date | Lifting-delay assessment may be incomplete | Use sale date as reference and flag `lifting delay`; do not invent missing event dates or durations. |
| Duplicate or ambiguous transactions | Double counting or wrongful exclusion | Flag candidates for review and retain a written disposition. |
| Missing land-area data or incomplete expense coverage | Profit-per-acre or net-return measure may be unreliable | Calculate only where inputs are available; disclose exclusions and scope. |
| Public data is stale or unavailable for a date/category | Weak or missing market comparison | Record retrieval date and source coverage; flag unmatched observations. |

## 10. Decision log and open items

The following are client instructions, not analyst assumptions:

| Item | Agreed rule | Basis |
|---|---|---|
| Wheat bag weight | 50 kg | Client instruction, 19 December 2026 |
| Wheat variety grouping | HD-3086 and PBW-826 → `Common wheat` | Client instruction, 19 December 2026 |
| `yes` deduction | 2.5% | Client instruction, 19 December 2026 |
| Missing agency payment due date | Use sale date as reference and flag `lifting delay` | Client instruction, 19 December 2026 |

Assumptions / decisions requiring confirmation:

| Item | Current treatment / assumption | Why it needs confirmation |
|---|---|---|
| Deduction base | Apply 2.5% to the source column that represents the actual sale amount; exact column name remains pending source-schema inspection. No alternative or inferred column will be substituted. | The 12 monthly transaction files and their schemas are not available in the materials inspected for this revision. **Owner: Bathina Venkata Sailaja** to inspect and document the exact column; **Ankit Bansal** to confirm that it represents the intended sale amount. |
| Lifting-delay duration | Calculate elapsed days from sale date only where a relevant lifting/payment event date exists; otherwise flag without inventing a duration. | Confirm which event date represents completion of lifting/payment, if present. |
| Khanna public market source and price basis | Source not yet decided. No Khanna price will be used until the exact public source, URL, available fields, update frequency and price basis are agreed. | The exact source and suitable price field have not yet been confirmed. |
| MSP use | No MSP figure is included or used until the applicable official notification is verified and its title, date and number are recorded. | The applicable agricultural year/category and official notification references have not yet been confirmed. |
| Duplicate handling | Flag and review; do not automatically delete. | A reliable duplicate key and disposition rule must be agreed from source fields. |
| Cost scope | Include only agreed production and selling expenses available in the books. | Confirm which expense categories belong in the comparison. |
| MSP applicability | Use only the official notification for the matching year and eligible category. | Actual year/category and notification references remain to be verified. |

## 11. First data slice and approval gate

After design approval, build and test one representative monthly-file slice end to end: preserve raw input, register every source row, apply the approved transformations, validate, produce the relevant output table(s), and show a preliminary calculation with traceability to source rows.

Do not expand beyond the approved first slice until the client gives written approval. Do not proceed with implementation beyond the first data slice before the design itself is approved.

## 12. Client approval record

- **Sent to client:** Pending.
- **Send date:** Record the actual date sent.
- **Approval received:** Pending.
- **Written approval / conditions:** Record the client's response and any conditions here.


Assumptions / decisions requiring confirmation (with named owners):

| Item | Current treatment / assumption | Owner | Next action / confirmation required |
|---|---|---|---|
| Deduction base column | No column name has been assumed. The 2.5% calculation is held until the exact sale-amount column is identified from the source files. | Bathina Venkata Sailaja; Ankit Bansal to confirm business meaning | Sailaja to inspect all monthly schemas and record the exact column name; Ankit to confirm it represents the intended sale amount. |
| Khanna source and interim display | Source not yet decided. Show a blank/null price, never zero, with `Khanna market price source pending confirmation — no verified price loaded`; mark comparison incomplete. | Bathina Venkata Sailaja; Ankit Bansal to approve source/price basis | Identify candidate public source and fields; obtain client confirmation before importing prices. |
| Row counts and reconciliation | Counts are pending; do not claim every row has been reconciled until the 12 files are ingested and the three statuses total to each source-file row count. | Bathina Venkata Sailaja; Visesh for team/repository support | Produce per-file and total counts for loaded, loaded with stated correction and set aside; explain all differences. |
| Lifting-delay duration | Calculate elapsed days from sale date only where a relevant lifting/payment event date exists; otherwise retain the flag without inventing a duration. | Bathina Venkata Sailaja; Ankit Bansal to confirm event-date meaning | Confirm which source event date represents completion of lifting/payment, if present. |
| Duplicate handling | Flag and review; do not automatically delete. | Bathina Venkata Sailaja; Ankit Bansal for disputed business cases | Agree a duplicate key and record a disposition for each candidate. |
| Cost scope | Include only agreed production and selling expenses available in the books. | Ankit Bansal (business scope); Bathina Venkata Sailaja (mapping) | Client to confirm expense categories; Sailaja to map the confirmed categories to source columns. |
| MSP applicability | No MSP figure is used until the matching official notification is verified and recorded. | Bathina Venkata Sailaja; Ankit Bansal to confirm relevant crop/category/year | Verify notification title, date, number, agricultural year, eligible category, rate, unit and official URL before use. |
