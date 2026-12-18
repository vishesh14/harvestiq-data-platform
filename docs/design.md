# Basmati vs Government MSP — Design Notes

**Client:** Ankit Bansal, Bansal and Sons Commission Agents  
**Status:** Draft for client approval  
**Document version:** 0.1  
**Prepared:** 17 December 2026

## Data flow

- **Input files:** The 12 monthly financial/book files in `Client documents`, public Khanna mandi price data, and public government MSP data for the matching agricultural year and eligible paddy category.
- **Cleaning steps:** Inspect each file's schema; standardize column names, dates, numeric formats and units; combine the 12 monthly files; identify missing values and duplicate records; validate quantities, prices and expenses; align mandi prices and MSP rates by date, crop/variety, grade and unit. Record unresolved issues rather than silently assuming values.
- **Output tables:** `annual_transactions` (consolidated client records), `khanna_market_prices` (dated market prices with variety/grade/unit), `msp_rates` (agricultural year, paddy category and rate), and `profitability_comparison` (comparable revenue, costs and net returns for each option).

## Tables and key fields

| Table | Intended contents | Fields to confirm from source |
|---|---|---|
| `annual_transactions` | Consolidated monthly financial records | transaction date, description/category, crop/variety, quantity, unit, income, expense |
| `khanna_market_prices` | Khanna mandi price observations | date, variety/grade, minimum/maximum/modal or actual price, unit |
| `msp_rates` | Applicable government MSP reference rates | agricultural year, eligible paddy category, rate, unit |
| `profitability_comparison` | Comparable financial results | option, quantity, gross revenue, allocated costs, net profit, period, unit |

The exact source columns and table schema must be confirmed after the 12 monthly files and the brief's Description section are reviewed.

## Measures

- **Gross revenue** = quantity sold × realized selling price.
- **Total cost** = sum of applicable production and selling expenses included in the agreed scope.
- **Net profit** = gross revenue − total cost.
- **Profit per quintal** = net profit ÷ quantity in quintals.
- **Profit per acre** = net profit ÷ cultivated acres, if land-area data is available.

Use consistent periods, quantities and units when comparing open-market Basmati with government MSP procurement. Confirm procurement eligibility and the applicable paddy category before treating an MSP rate as an available selling option. Avoid comparing Basmati paddy and a different paddy category as if they were identical products.

## Data checks

1. Required columns and data types are present in each monthly file.
2. Monthly files cover the expected periods; overlapping or missing periods are flagged.
3. Duplicate transactions are identified using source-appropriate keys and reviewed.
4. Missing dates, quantities, prices and expense values are reported.
5. Quantities, prices and financial values use consistent units and valid formats.
6. Market-price records are matched to the correct date, variety/grade and unit.
7. MSP records are matched to the correct agricultural year and eligible paddy category.
8. Aggregated income and expense totals are reconciled to the source books where possible.
9. Profit calculations are checked against hand-calculated sample records.
10. Unavailable fields, assumptions and excluded records are documented.

## First data slice and approval gate

Build and test one representative monthly-file slice end to end: load, preserve raw input, clean, validate, produce the relevant output table(s), and show a preliminary calculation. Review the result and unresolved assumptions before expanding to all 12 monthly files.

**Build control:** Do not proceed beyond the first data slice until client approval is received or written approval to proceed is recorded.

## Client approval record

- **Sent to client:** Not yet sent.
- **Send date:** Pending — record the actual date when the document is sent.
- **Approval received:** Pending.
- **Written approval / conditions:** To be recorded here.
