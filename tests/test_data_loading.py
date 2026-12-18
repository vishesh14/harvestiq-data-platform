import csv
import hashlib
from pathlib import Path

import duckdb
import pytest

RAW_FOLDER = Path("data/raw")
LOG_FILE = Path("data/processed/load_log.csv")
DB_FILE = Path("data/processed/harvestiq.duckdb")


@pytest.fixture
def load_log():
    if not LOG_FILE.exists():
        pytest.skip("Run data loading first")

    with LOG_FILE.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_monthly_files(load_log):
    expected = {"BANSAL_book_2025_12.csv"}

    expected.update(
        f"BANSAL_book_2026_{month:02d}.csv"
        for month in range(1, 12)
    )

    assert len(load_log) == 12
    assert {row["File_Name"] for row in load_log} == expected


def test_row_reconciliation(load_log):
    for row in load_log:
        original = int(row["Original_Rows"])
        loaded = int(row["Loaded_Rows"])
        aside = int(row["Set_Aside"])

        assert original == loaded + aside
        assert int(row["Difference"]) == 0


def test_checksum_integrity(load_log):
    for row in load_log:
        file = RAW_FOLDER / row["File_Name"]
        checksum = hashlib.sha256(file.read_bytes()).hexdigest()

        assert row["Checksum_Before"] == checksum
        assert row["Checksum_After"] == checksum
        assert row["Checksum_Status"] == "MATCH"


def test_database_row_counts(load_log):
    with duckdb.connect(str(DB_FILE), read_only=True) as conn:
        for row in load_log:
            count = conn.execute(
                """
                SELECT COUNT(*) FROM raw_transactions
                WHERE source_file = ?
                """,
                [row["File_Name"]],
            ).fetchone()[0]

            assert count == int(row["Loaded_Rows"])


def test_original_csv_counts(load_log):
    for row in load_log:
        file = RAW_FOLDER / row["File_Name"]

        with file.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            next(reader)
            count = sum(1 for record in reader if record)

        assert count == int(row["Original_Rows"])
        