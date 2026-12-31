-- Define price_gap and payment_delay exactly once. Reuse this view in downstream reports.
-- Only exact, approved same-day Khanna variety matches or effective agency MSPs are eligible.
-- Missing comparisons are NULL. Payment time is elapsed calendar days, not days overdue.
CREATE OR REPLACE VIEW week3.transaction_measures AS
WITH matched AS (
    SELECT t.*, b.buyer_type,
        CASE WHEN t.variety_group = 'PUSA 1121' AND t.market_id = 'KHANNA'
                  AND t.party_role IS NOT NULL THEN q.modal_per_qtl
             WHEN b.buyer_type = 'agency' AND t.party_role = 'buyer'
                  AND t.variety_group IN ('Common wheat','Common paddy')
                  THEN m.msp_per_qtl
        END AS reference_rate
    FROM week3.clean_transactions t
    LEFT JOIN week3.dim_buyers b ON t.party_code = b.buyer_code
    LEFT JOIN week3.fact_market_daily q
      ON t.txn_date = q.quote_date AND t.market_id = q.market_id
     AND t.crop = q.crop AND t.variety_group = q.variety_group
    LEFT JOIN week3.msp_rates m ON t.crop = m.crop AND t.grade = m.grade
     AND t.txn_date BETWEEN m.start_date AND m.end_date
), checked AS (
    SELECT *,
        CASE WHEN reference_rate IS NULL THEN 'no_verified_match'
             WHEN unit NOT IN ('qtl','quintal','quintals') OR unit IS NULL THEN 'confirm_rate_unit'
             WHEN rate IS NULL OR rate <= 0 THEN 'invalid_rate'
             ELSE 'matched' END AS comparison_status
    FROM matched
)
SELECT *,
       CASE WHEN comparison_status = 'matched' THEN rate - reference_rate END AS price_gap,
       CASE WHEN txn_date IS NOT NULL AND pay_date IS NOT NULL AND NOT early_payment
                  AND party_role IS NOT NULL
            THEN date_diff('day', txn_date, pay_date) END AS payment_delay
FROM checked;
