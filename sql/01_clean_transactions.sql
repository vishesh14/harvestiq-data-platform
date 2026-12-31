-- Build the March preview register from raw_transactions, preserving one outcome per source row.
-- Exact equality covers the 18 original fields within a file, before any parsing or trimming.
CREATE OR REPLACE TABLE week3.source_row_register AS
WITH ranked AS (
    SELECT source_file, source_row, TXN_NO,
           min(source_row) OVER (
               PARTITION BY source_file, TXN_NO, TXN_DATE, TYPE, PARTY_CODE, PARTY_NAME,
                   MOBILE, VILLAGE, VARIETY, GRADE, QTY, UNIT, RATE, AMOUNT, MARKET,
                   PAY_DATE, REMARKS, MOISTURE, COMMISSION
           ) AS first_row,
           lower(trim(REMARKS)) IN ('test','test row','void','cancelled','canceled') AS marked
    FROM main.raw_transactions
    WHERE source_file = getvariable('slice_file')
)
SELECT source_file, source_row, first_row,
       CASE WHEN source_row <> first_row THEN 'exact_copy'
            WHEN marked THEN 'explicit_test_or_void'
       END AS set_aside_reason
FROM ranked;

-- One input record per retained transaction. No free text from remarks or personal contact fields.
-- Only syntactically coded party IDs leave the raw layer. No name-based identity matching.
CREATE OR REPLACE TABLE week3.clean_transactions AS
WITH retained AS (
    SELECT r.source_file, r.source_row, nullif(trim(r.TXN_NO),'') AS txn_id,
           w3_date(r.TXN_DATE) AS txn_date, w3_date(r.PAY_DATE) AS pay_date,
           nullif(trim(r.PAY_DATE),'') IS NOT NULL AS payment_recorded,
           lower(trim(r.TYPE)) AS txn_type,
           CASE WHEN regexp_full_match(upper(trim(r.PARTY_CODE)), '[FGP][0-9]+')
                THEN upper(trim(r.PARTY_CODE)) END AS party_code,
           upper(trim(r.VARIETY)) AS variety, upper(trim(r.GRADE)) AS grade,
           try_cast(r.QTY AS DECIMAL(18,4)) AS quantity, lower(trim(r.UNIT)) AS unit,
           try_cast(r.RATE AS DECIMAL(18,4)) AS rate,
           try_cast(r.AMOUNT AS DECIMAL(18,2)) AS amount,
           upper(nullif(trim(r.MARKET),'')) AS market_label,
           try_cast(trim(r.MOISTURE, ' %') AS DECIMAL(9,3)) AS moisture_pct,
           CASE WHEN lower(trim(r.COMMISSION)) = 'yes' THEN 2.5
                ELSE try_cast(trim(r.COMMISSION, ' %') AS DECIMAL(9,3)) END AS commission_pct,
           coalesce(contains(lower(r.REMARKS), 'lifting'), false) AS lifting_review
    FROM main.raw_transactions r
    JOIN week3.source_row_register s USING (source_file, source_row)
    WHERE s.set_aside_reason IS NULL
), grouped AS (
    SELECT *,
        CASE WHEN variety IN ('WHEAT','KANAK','HD-3086','PBW-826','HD 3086','PBW 826') THEN 'wheat'
             WHEN variety IN ('PADDY','JHONA','DHAN','BASMATI','PUSA 1121') THEN 'paddy'
        END AS crop,
        CASE WHEN txn_type IN ('j form','j-form','farmer j-form','purchase') THEN 'farmer'
             WHEN txn_type IN ('sale','agency','private sale') THEN 'buyer'
        END AS party_role,
        CASE WHEN market_label IN ('KHANNA','SAMRALA') THEN market_label END AS market_id
    FROM retained
), normalized AS (
    SELECT *,
        CASE WHEN crop = 'wheat' AND grade IN ('COMMON','HD 3086','HD-3086','PBW 826','PBW-826')
                  THEN 'Common wheat'
             WHEN crop = 'paddy' AND grade IN ('PR126','PR-126','PARMAL','COMMON')
                  THEN 'Common paddy'
             WHEN crop = 'paddy' AND grade IN ('PUSA 1121','1121','1509','BASMATI')
                  THEN grade
        END AS variety_group,
        w3_quantity(quantity, unit, crop) AS qty_qtl
    FROM grouped
)
SELECT *,
       count(*) OVER (PARTITION BY txn_id) > 1 AS repeated_id_review,
       txn_date IS NULL AS invalid_txn_date,
       payment_recorded AND pay_date IS NULL AS invalid_pay_date,
       coalesce(pay_date < txn_date, false) AS early_payment,
       party_code IS NULL OR party_role IS NULL OR
           ((left(party_code,1) = 'F') <> (party_role = 'farmer')) AS party_review,
       market_id IS NULL AS market_review,
       coalesce(qty_qtl <= 0 OR rate <= 0 OR amount <= 0, true) AS value_review,
       amount <> qty_qtl * rate AS amount_mismatch
FROM normalized;
