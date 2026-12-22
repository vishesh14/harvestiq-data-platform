from pathlib import Path

import duckdb

# Database location
db_path = Path("data/processed/harvestiq.duckdb")

# Connect to DuckDB
conn = duckdb.connect(str(db_path))

# Create raw transaction table
conn.execute("""
    CREATE TABLE IF NOT EXISTS raw_transactions (
        TXN_NO VARCHAR,
        TXN_DATE VARCHAR,
        TYPE VARCHAR,
        PARTY_CODE VARCHAR,
        PARTY_NAME VARCHAR,
        MOBILE VARCHAR,
        VILLAGE VARCHAR,
        VARIETY VARCHAR,
        GRADE VARCHAR,
        QTY VARCHAR,
        UNIT VARCHAR,
        RATE VARCHAR,
        AMOUNT VARCHAR,
        MARKET VARCHAR,
        PAY_DATE VARCHAR,
        REMARKS VARCHAR,
        MOISTURE VARCHAR,
        COMMISSION VARCHAR,
        source_file VARCHAR,
        source_row BIGINT
    )
""")

print("Database connected successfully.")
print("Raw transactions table created successfully.")

# Verify table structure
result = conn.execute(
    "DESCRIBE raw_transactions"
).fetchall()

for column in result:
    print(column[0], column[1])

# Close database
conn.close()