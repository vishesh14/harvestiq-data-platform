import csv
import hashlib
from pathlib import Path

# Locate the raw data folder
raw_folder = Path("data/raw")

# Find all monthly CSV files
files = sorted(raw_folder.glob("BANSAL_book_*.csv"))

print(f"Total files found: {len(files)}")

total_rows = 0

for file in files:

    # Calculate SHA-256 checksum
    checksum = hashlib.sha256(file.read_bytes()).hexdigest()

    # Count data rows excluding the header
    with file.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        next(reader)
        row_count = sum(1 for row in reader if row)

    total_rows += row_count

    print(f"\nFile: {file.name}")
    print(f"Rows: {row_count}")
    print(f"Checksum: {checksum}")

print(f"\nTotal data rows: {total_rows}")   