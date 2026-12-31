-- Register a shared date parser. Quantity uses the project converter via the Python runner.
CREATE OR REPLACE TEMP MACRO w3_date(s) AS
    try_strptime(trim(s), ['%Y-%m-%d','%d-%m-%y','%d-%m-%Y','%d/%m/%y','%d/%m/%Y',
                           '%d-%b-%y','%d-%b-%Y'])::DATE;
