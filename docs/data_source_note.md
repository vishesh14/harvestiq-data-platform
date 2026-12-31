# Market data source note

Task status: complete for the supplied files. The note and gap audit are recorded. Market-level records for the full BRD period remain unavailable in the supplied files.

## source

- Primary source specified by the project: Government of India AGMARKNET, available through the [AGMARKNET portal](https://agmarknet.gov.in/) and its public data distribution.
- The supplied market-wise report is preserved at data/raw/public/Market_Wise_Price_Arrival_21-12-2026_11-11-48_AM.csv.
- Market-wise report SHA-256 before audit: 6856bcbfbd20f8dcc66e443f04e33c3be73dd471ee05d53c3607ae92a732b1d7.
- Market-wise report SHA-256 after audit: 6856bcbfbd20f8dcc66e443f04e33c3be73dd471ee05d53c3607ae92a732b1d7.
- A second supplied daily snapshot is preserved at data/raw/public/variety_wise_daily_market_prices_2026-12-22.csv. Its source is the [data.gov.in variety-wise daily market price resource](https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity).
- Daily snapshot SHA-256 before audit: 14b84faf98a4c50214835f371cd42cfc95b0b2011b149e2e68bcd548fd4b1176.
- Daily snapshot SHA-256 after audit: 14b84faf98a4c50214835f371cd42cfc95b0b2011b149e2e68bcd548fd4b1176.
- Both checksum pairs match. The audit read and filtered data in memory. It made no hand edits to either public source file.
- Additional source-access check: the CEDA public API returned no rows for the queried Khanna/Ludhiana commodity-period requests in the BRD window. The official e-NAM dashboard's state filter did not populate and its state-list request returned a server error. These failures are recorded as source retrieval issues, not as proof of market closures.


## download date

- Market-wise report: 21 December 2026 at 11:11:48 AM, as recorded in its filename. The report date is 19 December 2026 and its columns cover 17, 18 and 19 December 2026.
- Variety-wise daily snapshot: rows are dated 22 December 2026. The file timestamp is 22 December 2026 at 9:05:57 AM. A browser download timestamp was not separately captured.

## markets and commodity

- Required markets from the BRD: Khanna and Samrala.
- Required commodities: paddy (common and basmati) and wheat.
- Required comparison period: 1 December 2025 through 30 November 2026.
- The market-wise report contains commodity summaries without a market field. It cannot establish data for Khanna or Samrala.
- The variety-wise daily snapshot contains 135 rows dated 22 December 2026, outside the required comparison period. It has zero Khanna or Samrala rows.

## missing days

- The audit list is data/processed/public_market_missing_days.csv. It contains 730 market-date rows: each calendar date from 1 December 2025 through 30 November 2026 for Khanna and for Samrala.
- Status means no observation for that market and date appears in the supplied public files. Market-open status is unknown because the files do not provide a trading calendar.
- No values were estimated, carried forward, or substituted. The supplied files do not contain market-level daily records for the required period.
- Market-level source files are still needed to distinguish closed days from days with unreported data and to complete the full market-data acquisition task.
- Completion status: the source-note and gap-audit work is complete for files received. The full Week 3 market-data download remains blocked because current market-level data for the required range could not be retrieved from the checked public endpoints.

