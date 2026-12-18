import csv
import hashlib
from pathlib import Path

import duckdb

# File locations
raw_folder = Path("data/raw")
db_path = Path("data/processed/harvestiq.duckdb")
log_path = Path("data/processed/load_log.csv")

# Find monthly files
files = sorted(raw_folder.glob("BANSAL_book_*.csv"))

expected_files = ["BANSAL_book_2025_12.csv"] + [
    f"BANSAL_book_2026_{month:02d}.csv"
    for month in range(1, 12)
]

if [file.name for file in files] != expected_files:
    raise ValueError("Expected 12 monthly files. Check filenames.")

# Connect to database
conn = duckdb.connect(str(db_path))

# Get expected column names
columns = conn.execute(
    "DESCRIBE raw_transactions"
).fetchall()

expected_header = [col[0] for col in columns[:-2]]

# Create set-aside tracking table
conn.execute("""
    CREATE TABLE IF NOT EXISTS raw_set_aside (
        source_file VARCHAR,
        source_row BIGINT,
        reason VARCHAR
    )
""")

load_log = []

try:
    conn.execute("BEGIN TRANSACTION")

    for file in files:

        # Calculate checksum before loading
        before = hashlib.sha256(file.read_bytes()).hexdigest()

        # Prevent duplicate loading on reruns
        conn.execute(
            "DELETE FROM raw_transactions WHERE source_file = ?",
            [file.name]
        )

        conn.execute(
            "DELETE FROM raw_set_aside WHERE source_file = ?",
            [file.name]
        )

        original_rows = 0

        with file.open(
            "r", encoding="utf-8-sig", newline=""
        ) as csv_file:

            reader = csv.reader(csv_file, strict=True)
            header = next(reader)

            if header != expected_header:
                raise ValueError(f"Header mismatch: {file.name}")

            for row_number, row in enumerate(reader, start=2):

                if not row:
                    continue

                original_rows += 1

                # Set aside structurally invalid rows
                if len(row) != 18:
                    conn.execute(
                        "INSERT INTO raw_set_aside VALUES (?, ?, ?)",
                        [
                            file.name,
                            row_number,
                            f"Expected 18 columns, found {len(row)}"
                        ]
                    )
                    continue

                # Insert original values into DuckDB
                conn.execute(
                    """
                    INSERT INTO raw_transactions
                    VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                    )
                    """,
                    row + [file.name, row_number]
                )

        # Count actual database records
        loaded = conn.execute(
            """
            SELECT COUNT(*) FROM raw_transactions
            WHERE source_file = ?
            """,
            [file.name]
        ).fetchone()[0]

        set_aside = conn.execute(
            """
            SELECT COUNT(*) FROM raw_set_aside
            WHERE source_file = ?
            """,
            [file.name]
        ).fetchone()[0]

        # Reconciliation
        difference = original_rows - (loaded + set_aside)

        # Checksum after loading
        after = hashlib.sha256(file.read_bytes()).hexdigest()

        if difference != 0 or before != after:
            raise ValueError(f"Verification failed: {file.name}")

        load_log.append([
            file.name,
            original_rows,
            loaded,
            set_aside,
            difference,
            before,
            after,
            "MATCH"
        ])

        print(f"\nFile: {file.name}")
        print(f"Original rows: {original_rows}")
        print(f"Loaded rows: {loaded}")
        print(f"Set aside: {set_aside}")
        print(f"Difference: {difference}")
        print("Checksum: MATCH")

    conn.execute("COMMIT")

except Exception:
    conn.execute("ROLLBACK")
    raise

finally:
    conn.close()

# Generate load log
with log_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    writer.writerow([
        "File_Name",
        "Original_Rows",
        "Loaded_Rows",
        "Set_Aside",
        "Difference",
        "Checksum_Before",
        "Checksum_After",
        "Checksum_Status"
    ])

    writer.writerows(load_log)

print("\n===== FINAL SUMMARY =====")
print("Total files:", len(load_log))
print("Total original rows:", sum(r[1] for r in load_log))
print("Total loaded rows:", sum(r[2] for r in load_log))
print("Total set aside:", sum(r[3] for r in load_log))
print("Total difference:", sum(r[4] for r in load_log))
print("Load log generated successfully.")