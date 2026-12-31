# Week 3 / Clean transactions in DuckDB

This branch implements the March 2026 preview used for quantity conversion in the team design. Use the single approved monthly slice for review. The code does not rebuild the twelve-month archive, publish market comparisons or calculate commissions, margins or the January farmer sheet.

## Run from the project root in Windows PowerShell

Start with the current team main branch, including the quantity conversion module, and the existing Week 2 database. The ZIP is an overlay. Extract the folders into the repository root on a new feature branch. Do not overwrite unreviewed local changes. Only the four SQL files, runner, tests and this document belong in the change.

```powershell
.\.venv\Scripts\python.exe src/harvestiq/build_clean.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_week3.py
.\.venv\Scripts\python.exe -m ruff check src/harvestiq/build_clean.py tests/test_week3.py
Get-ChildItem .\sql -Recurse -Filter *.sql | Select-String -Pattern '\bAS\s+(price_gap|payment_delay)\b'
```

The first command builds the tables. Use --db with a local copy if desired. The default is data/processed/harvestiq.duckdb. If the file is absent or the March file cannot be identified, verify the Week 2 setup. Do not create a blank substitute. An activated virtual environment is optional when using the interpreter path above.

## What to open in the review

1. sql/00_helpers.sql registers the supported day-first and ISO date parser. Two-digit years are parsed before the corresponding four-digit formats.
2. sql/01_clean_transactions.sql reads main.raw_transactions. It keeps an audit record with the source position and a link to the first identical row, then creates week3.clean_transactions. Each copy after the first is held only if all 18 source fields in that file match. An explicit whole-field test or void marker in remarks also sets a row aside. Repeated IDs with differing data remain available for review. Unknown events need review. A raw row count can differ from the count retained for reporting.
3. sql/02_reference_tables.sql builds week3.dim_farmers, dim_buyers, dim_market, dim_calendar, fact_market_daily and msp_rates. The input tables in week3_input survive a rebuild. They start empty. Never enter sample prices in the real database.
4. sql/03_measures.sql declares the two measure aliases in the week3.transaction_measures view. The build searches SQL files for those aliases and prints the file and line of each definition. Use the view downstream. Keep each alias on one line so the search can detect it.
5. src/harvestiq/build_clean.py runs the SQL in a transaction. It checks the source positions, reconciles retained and held rows, rejects overlapping verified MSP periods, and checks that joins do not multiply rows. It replaces the week3 outputs. It does not update main.raw_transactions.
6. tests/test_week3.py creates independent, synthetic temporary databases. Tests cover scope, exact copies, coded output, date formats, missing and early payments, lifting flags, conversion, wrong varieties, unverified prices, signed price gaps, effective MSPs, rollback and duplicate definitions.

## Reading the outputs

- Party codes use F, G or P followed by digits in this preview. A missing code remains unavailable and flagged. Raw names, mobile numbers, village and remarks stay out of the clean tables. Generic Sale and agency/private labels do not prove a specific buyer type.
- Dates are parsed into DATE columns. An early payment keeps both dates and a review flag. The time measure uses elapsed calendar days where both dates are usable. It cannot establish contractual lateness. Lifting mentions receive a separate review flag. No lifting duration is inferred.
- The runner reuses the team's quantity_conversion.to_quintals function. The implementation and the crop-specific rule in the design introduction use 37.5 kg for paddy and 50 kg for wheat. Section 6.1 also mentions a blanket 50 kg rule. Resolve that discrepancy before expanding to paddy. The March preview contains wheat.
- The amount check compares the recorded amount with converted quantity times rate. Differences are review flags. The client confirmed on 31 December 2026 that rates are quoted per quintal. Recorded amounts and discrepancy flags are retained. Additional charges or deductions remain unconfirmed. No amount is overwritten.
- Only literal Khanna and Samrala labels are matched ignoring case and surrounding spaces. Unapproved aliases, Direct and blanks require review. Keep Pusa 1121 separate from 1121. Blank commission remains missing. The parsed percentage is an indicator, not a deduction calculation.
- A positive price gap means the client rate exceeds its comparable benchmark. A missing comparison is NULL. Same-day verified Khanna Pusa 1121 quotes must match exactly. The optional agency comparison requires a reviewed buyer map and verified effective crop/grade MSP with supporting metadata. Transactions recorded in bags are eligible for price comparison after valid quantity conversion, subject to verified reference prices.The input verified flag is a human verification requirement. SQL cannot authenticate an official notice.
- The supplied market sources have no usable market-date coverage for the requested period. No prices were estimated or copied from another day. See docs/data_source_note.md. The synthetic test cases do not provide evidence of actual prices.
- No raw data, DB files or customer-level extracts should be added to Git. For code review show only aggregate results.

## Evidence queries

Run the builder before opening a DuckDB session. Three quick checks follow.

```sql
SELECT coalesce(set_aside_reason, 'retained') AS outcome, count(*) AS rows
FROM week3.source_row_register GROUP BY 1 ORDER BY 1;

SELECT count(*) AS retained, count(price_gap) AS matched_prices,
       count(payment_delay) AS elapsed_times, countif(amount_mismatch) AS amount_reviews
FROM week3.transaction_measures;

SELECT comparison_status, count(*) AS observations
FROM week3.transaction_measures GROUP BY 1 ORDER BY 1;
```

## Preview verification

The March source matched its Week 2 log checksum. A local reconstruction used the merged raw table schema and the March file. Two consecutive builds retained 28 of 31 records. Three later exact copies were held. Elapsed time was available on 27 records. There were no matched price references. Six records mentioned lifting. The recorded amount differed from the quantity-rate check on all 28 retained records. This is an open question for the team before any amount-based reporting.

These results describe the local review run. The database on each team member's machine must be built separately.
