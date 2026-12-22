# HarvestIQ – Raw Data Loading and Reconciliation

**Author:** Aneek Sardar  
**Phase:** Week 2 – Load and Validate Files  
**Task:** Monthly Transaction Data Loading

## 1. Objective

Load all twelve monthly transaction CSV files into DuckDB,
preserve the original source files, and verify row-level
reconciliation and file integrity.

## 2. Technologies Used

- Python
- DuckDB
- CSV
- SHA-256
- Pytest
- Ruff

## 3. Data Source

- Source directory: data/raw/
- File format: CSV
- Number of files: 12
- Period: December 2025 to November 2026
- Original columns: 18

## 4. Implementation

The ingestion process performs the following operations:

1. Identifies the twelve expected monthly files.
2. Calculates SHA-256 checksums before loading.
3. Counts data records excluding headers and empty lines.
4. Loads original field values into DuckDB.
5. Records source filenames and record numbers.
6. Sets aside records with incorrect field counts.
7. Verifies row count reconciliation.
8. Calculates checksums after loading.
9. Generates a monthly load log.

## 5. Database Structure

Database: data/processed/harvestiq.duckdb

Tables:

- raw_transactions
- raw_set_aside

All original transaction columns are stored as VARCHAR
to preserve their source values during ingestion.

Additional tracking columns:

- source_file
- source_row

## 6. Reconciliation Results

| Metric | Result |
|---|---:|
| Total monthly files | 12 |
| Original records | 1265 |
| Loaded records | 1265 |
| Set-aside records | 0 |
| Difference | 0 |
| Checksum verification | Passed |

Reconciliation formula:

Original Records = Loaded Records + Set-Aside Records

1265 = 1265 + 0

## 7. Execution Instructions

Run the following commands from the repository root
with the virtual environment activated.

```bash
python src/harvestiq/load_raw.py
python src/harvestiq/load_duckdb.py
python src/harvestiq/import_transactions.py
```

The twelve original CSV files must be available in
the data/raw/ directory before execution.

## 8. Testing

Run the automated tests:

```bash
python -m pytest -v
```

Run code quality checks:

```bash
python -m ruff check src/harvestiq tests
```

Data loading tests cover:

- Monthly file completeness
- Row count reconciliation
- Source file integrity
- Database record counts
- Original CSV record counts

The data loading tests require locally generated outputs
and skip when the load log is unavailable.

## 9. Generated Outputs

- data/processed/harvestiq.duckdb
- data/processed/load_log.csv

## 10. Assumptions and Limitations

- Empty lines are excluded from record counts.
- Records with incorrect field counts are set aside.
- Business validation is handled separately.
- Repeated execution replaces records for each source file
  to prevent duplicate ingestion.
- Original CSV files are never modified by the loader.

## 11. Data Privacy

Raw transaction files and generated database files
are excluded from version control.

The load log contains file-level reconciliation
information without individual farmer details.

## 12. Conclusion

All twelve monthly transaction files were loaded
successfully with zero reconciliation differences.
Source file integrity was verified using SHA-256 checksums.