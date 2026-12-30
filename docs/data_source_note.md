# Market data source note

## source

- Primary source specified by the project: Government of India AGMARKNET, available through the [AGMARKNET portal](https://agmarknet.gov.in/) and its public data distribution.
- The supplied market-wise report is preserved at `data/raw/public/Market_Wise_Price_Arrival_21-12-2026_11-11-48_AM.csv`.
- Market-wise report SHA-256 before preservation: `6856bcbfbd20f8dcc66e443f04e33c3be73dd471ee05d53c3607ae92a732b1d7`.
- Market-wise report SHA-256 after preservation: `6856bcbfbd20f8dcc66e443f04e33c3be73dd471ee05d53c3607ae92a732b1d7`.
- A second supplied daily snapshot is preserved at `data/raw/public/variety_wise_daily_market_prices_2026-12-22.csv`. Its source is the [data.gov.in variety-wise daily market price resource](https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity).
- Daily snapshot SHA-256 before preservation: `14b84faf98a4c50214835f371cd42cfc95b0b2011b149e2e68bcd548fd4b1176`.
- Daily snapshot SHA-256 after preservation: `14b84faf98a4c50214835f371cd42cfc95b0b2011b149e2e68bcd548fd4b1176`.
- Both checksum pairs match. The original public files were copied unchanged. No hand edits were made. No public-data cleaning step has been run yet.

## download date

- Market-wise report: 21 December 2026 at 11:11:48 AM, as recorded in its filename. Its report date is 19 December 2026 and its columns cover 17, 18 and 19 December 2026.
- Variety-wise daily snapshot: its rows are dated 22 December 2026. A browser download timestamp is not recorded in the supplied filename or file contents.

## markets and commodity

- Required markets from the BRD: Khanna and Samrala.
- Required commodities: paddy (common and basmati) and wheat.
- Required comparison period: 1 December 2025 through 30 November 2026.
- The market-wise report contains commodity summaries without a market field. It cannot establish data for Khanna or Samrala.
- The variety-wise daily snapshot contains 22 December 2026 observations, outside the required comparison period. It contains no Khanna or Samrala records.

## missing days

- Khanna: every date from 1 December 2025 through 30 November 2026 is absent from the supplied public market files.
- Samrala: every date from 1 December 2025 through 30 November 2026 is absent from the supplied public market files.
- These reports do not support a market-day trading calendar. The missing-day statements mean no observations for the required period are present in the files received, not that either market was open on every calendar date.
- Obtain the market-level daily files for the required period before treating the public-data task as complete.
