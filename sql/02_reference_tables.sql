-- Build code-only dimensions, the preview calendar, and explicitly verified reference tables.
-- Input contracts are intentionally empty on first run. Managed rows survive a rebuild.
CREATE TABLE IF NOT EXISTS week3_input.daily_quotes (
    quote_date DATE NOT NULL, market_id VARCHAR NOT NULL, crop VARCHAR NOT NULL,
    variety_group VARCHAR NOT NULL, modal_per_qtl DECIMAL(18,4) NOT NULL,
    source_url VARCHAR NOT NULL, verified BOOLEAN DEFAULT false,
    PRIMARY KEY (quote_date, market_id, crop, variety_group)
);
CREATE TABLE IF NOT EXISTS week3_input.msp (
    crop VARCHAR NOT NULL, grade VARCHAR NOT NULL, season VARCHAR NOT NULL,
    start_date DATE NOT NULL, end_date DATE NOT NULL, msp_per_qtl DECIMAL(18,4) NOT NULL,
    notice_title VARCHAR NOT NULL, notice_number VARCHAR NOT NULL, notice_date DATE NOT NULL,
    source_url VARCHAR NOT NULL, verified BOOLEAN DEFAULT false,
    PRIMARY KEY (crop, grade, start_date), CHECK (start_date <= end_date)
);
-- A reviewed mapping is required. Do not infer government sales from an ambiguous TYPE.
CREATE TABLE IF NOT EXISTS week3_input.buyer_map (
    code VARCHAR PRIMARY KEY, buyer_type VARCHAR CHECK (buyer_type IN ('agency', 'private'))
);

CREATE OR REPLACE TABLE week3.dim_farmers AS
SELECT DISTINCT party_code AS farmer_code FROM week3.clean_transactions
WHERE party_role = 'farmer' AND NOT party_review;

CREATE OR REPLACE TABLE week3.dim_buyers AS
SELECT DISTINCT party_code AS buyer_code, m.buyer_type
FROM week3.clean_transactions t
LEFT JOIN week3_input.buyer_map m ON t.party_code = m.code
WHERE party_role = 'buyer' AND NOT party_review;

CREATE OR REPLACE TABLE week3.dim_market AS
SELECT * FROM (VALUES ('KHANNA'), ('SAMRALA')) AS markets(market_id);

CREATE OR REPLACE TABLE week3.dim_calendar AS
SELECT d::DATE AS calendar_date, date_trunc('week',d)::DATE AS week_start,
       strftime(d,'%Y-%m') AS calendar_month
FROM generate_series(getvariable('month_start'),
    getvariable('month_start') + INTERVAL 1 MONTH - INTERVAL 1 DAY, INTERVAL 1 DAY) AS days(d);

CREATE OR REPLACE TABLE week3.fact_market_daily AS
SELECT q.* FROM week3_input.daily_quotes q
JOIN week3.dim_calendar c ON q.quote_date = c.calendar_date
JOIN week3.dim_market USING (market_id)
WHERE q.verified AND q.modal_per_qtl > 0 AND trim(q.source_url) <> '';

CREATE OR REPLACE TABLE week3.msp_rates AS
SELECT * FROM week3_input.msp
WHERE verified AND msp_per_qtl > 0 AND trim(source_url) <> '' AND trim(season) <> ''
      AND trim(notice_title) <> '' AND trim(notice_number) <> '' AND trim(grade) <> '';
