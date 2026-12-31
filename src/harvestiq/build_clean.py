"""Build one reviewed monthly slice from an existing Week 2 DuckDB database."""

import argparse
import re
from datetime import date
from pathlib import Path

import duckdb

if __package__:
    from .quantity_conversion import to_quintals
else:
    from quantity_conversion import to_quintals

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "sql"
SCRIPTS = (
    "00_helpers.sql",
    "01_clean_transactions.sql",
    "02_reference_tables.sql",
    "03_measures.sql",
)
MONTH = date(2026, 3, 1)
DEFAULT_DB = ROOT / "data" / "processed" / "harvestiq.duckdb"


def convert(qty, unit, crop):
    """Keep unconvertible rows visible for review without inventing a quantity."""
    if qty is None or unit is None:
        return None
    try:
        return to_quintals(qty, unit, crop)
    except ValueError:
        return None


def check_definitions():
    # Count output aliases only, not references or explanatory SQL comments.
    paths = sorted(SQL.rglob("*.sql"))
    for measure in ("price_gap", "payment_delay"):
        matches = []
        for path in paths:
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                pattern = rf'\bas\s+"?{measure}\b'
                matches.extend(
                    [f"{path.name}:{n}"]
                    * len(re.findall(pattern, line.partition("--")[0], re.IGNORECASE))
                )
        if len(matches) != 1:
            raise ValueError(
                f"{measure} expected once, found {len(matches)} definitions"
            )
        print(f"{measure} defined once in {matches[0]}")


def build(db=DEFAULT_DB):
    check_definitions()
    if not Path(db).is_file():
        raise FileNotFoundError("Existing Week 2 DuckDB file required. Check --db.")
    with duckdb.connect(str(db)) as con:
        names = con.execute(
            "SELECT DISTINCT source_file FROM main.raw_transactions "
            "WHERE ends_with(source_file, '_2026_03.csv')"
        ).fetchall()
        if len(names) != 1:
            raise ValueError("Expected one March 2026 source file in raw_transactions.")
        con.execute("SET VARIABLE slice_file = ?", [names[0][0]])
        con.execute("SET VARIABLE month_start = ?", [MONTH])
        con.create_function(
            "w3_quantity",
            convert,
            ["DECIMAL(18,4)", "VARCHAR", "VARCHAR"],
            "DECIMAL(24,7)",
            null_handling="special",
        )
        con.execute("BEGIN TRANSACTION")
        try:
            con.execute("CREATE SCHEMA IF NOT EXISTS week3")
            con.execute("CREATE SCHEMA IF NOT EXISTS week3_input")
            for filename in SCRIPTS:
                con.execute((SQL / filename).read_text(encoding="utf-8"))
            overlap = con.execute("""
                SELECT count(*) FROM week3.msp_rates a JOIN week3.msp_rates b
                ON a.crop=b.crop AND a.grade=b.grade
                AND a.start_date < b.start_date AND b.start_date <= a.end_date
            """).fetchone()[0]
            if overlap:
                raise ValueError("Overlapping MSP periods. Check verified inputs.")
            result = con.execute("""
                SELECT
                    (SELECT count(*) FROM main.raw_transactions
                     WHERE source_file=getvariable('slice_file')) AS raw_rows,
                    (SELECT count(DISTINCT source_row) FROM week3.source_row_register)
                        AS registered,
                    (SELECT count(*) FROM week3.source_row_register
                     WHERE set_aside_reason IS NOT NULL) AS held,
                    (SELECT count(*) FROM week3.clean_transactions) AS clean_rows,
                    count(*) AS measure_rows,
                    count(price_gap) AS gaps_available,
                    count(payment_delay) AS delays_available,
                    count(*) FILTER (WHERE early_payment) AS early_dates,
                    count(*) FILTER (WHERE invalid_txn_date OR invalid_pay_date)
                        AS date_errors,
                    count(*) FILTER (WHERE amount_mismatch) AS amounts_to_review,
                    count(*) FILTER (WHERE lifting_review) AS lifting_flags,
                    count(*) FILTER (WHERE market_review) AS market_labels_to_review
                FROM week3.transaction_measures
            """)
            stats = dict(zip([col[0] for col in result.description], result.fetchone()))
            if not (
                stats["raw_rows"]
                == stats["registered"]
                == stats["held"] + stats["clean_rows"]
                and stats["measure_rows"] == stats["clean_rows"]
            ):
                raise ValueError("Source positions or join counts do not reconcile.")
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    for key, value in build(args.db).items():
        print(f"{key}: {value}")
