"""Synthetic cases only. No client files or existing database are used."""

from datetime import date

import duckdb
import pytest

from src.harvestiq.build_clean import build


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "demo.duckdb"
    columns = [
        "TXN_NO",
        "TXN_DATE",
        "TYPE",
        "PARTY_CODE",
        "PARTY_NAME",
        "MOBILE",
        "VILLAGE",
        "VARIETY",
        "GRADE",
        "QTY",
        "UNIT",
        "RATE",
        "AMOUNT",
        "MARKET",
        "PAY_DATE",
        "REMARKS",
        "MOISTURE",
        "COMMISSION",
        "source_file",
    ]
    with duckdb.connect(str(path)) as c:
        c.execute(
            "CREATE TABLE raw_transactions ("
            + ", ".join(f'"{k}" VARCHAR' for k in columns)
            + ", source_row BIGINT)"
        )
    return path


def add(db, line, **changes):
    fields = {
        "TXN_NO": "EX1",
        "TXN_DATE": "31/03/26",
        "TYPE": "Purchase",
        "PARTY_CODE": "F001",
        "PARTY_NAME": "private",
        "MOBILE": "hidden",
        "VILLAGE": "hidden",
        "VARIETY": "Paddy",
        "GRADE": "Pusa 1121",
        "QTY": "2",
        "UNIT": "Qtl",
        "RATE": "2500",
        "AMOUNT": "4999",
        "MARKET": "Khanna",
        "PAY_DATE": "2-Apr-26",
        "REMARKS": "",
        "MOISTURE": "17%",
        "COMMISSION": "",
        "source_file": "demo_2026_03.csv",
        "source_row": line,
    }
    assert changes.keys() <= fields.keys()
    fields.update(changes)
    with duckdb.connect(str(db)) as c:
        c.execute(
            "INSERT INTO raw_transactions VALUES (" + ",".join(["?"] * 20) + ")",
            list(fields.values()),
        )


def test_scope_and_audit(db):
    add(db, 2)
    add(db, 3)
    add(db, 4, QTY="1")
    add(db, 5, REMARKS="test")
    add(db, 6, source_file="demo_2026_02.csv")
    result = build(db)
    assert result["raw_rows"] == 4 and result["held"] == 2
    assert result["clean_rows"] == result["measure_rows"] == 2
    assert build(db) == result
    with duckdb.connect(str(db), read_only=True) as c:
        assert c.execute("select count(*) from raw_transactions").fetchone() == (5,)
        assert c.execute(
            "select bool_and(repeated_id_review) from week3.clean_transactions"
        ).fetchone()[0]
        assert c.execute(
            "select first_row from week3.source_row_register where source_row=3"
        ).fetchone() == (2,)
        fields = c.execute(
            "select column_name from information_schema.columns where table_schema='week3'"
        ).fetchall()
        assert not {"mobile", "party_name", "village", "remarks"}.intersection(
            k.lower() for (k,) in fields
        )


def test_date_parser_and_elapsed_time(db):
    add(db, 2, REMARKS="lifting delay")
    add(db, 3, TXN_DATE="2026-03-31", PAY_DATE="30-03-2026")
    add(db, 4, PAY_DATE="")
    add(db, 5, PAY_DATE="31/02/26")
    add(db, 6, TXN_DATE="31/03/2026", PAY_DATE="31/03/26")
    build(db)
    with duckdb.connect(str(db)) as c:
        rows = c.execute("""select txn_date,payment_delay,early_payment,invalid_pay_date,lifting_review
            from week3.transaction_measures order by source_row""").fetchall()
        assert all(r[0] == date(2026, 3, 31) for r in rows)
        assert [r[1] for r in rows] == [2, None, None, None, 0]
        assert rows[0][4] and rows[1][2] and rows[3][3] and not rows[2][3]


def test_units_and_recorded_amount(db):
    add(db, 2, UNIT="Bags", VARIETY="Kanak", GRADE="PBW-826")
    add(db, 3, UNIT="Bags", VARIETY="Jhona")
    add(db, 4, UNIT="Bags", VARIETY="unknown")
    add(db, 5, UNIT="Qtl", QTY="invalid")
    build(db)
    with duckdb.connect(str(db)) as c:
        rows = c.execute("""select qty_qtl,variety_group,amount,amount_mismatch,moisture_pct
            from week3.clean_transactions order by source_row""").fetchall()
        assert rows[0] == (1, "Common wheat", 4999, True, 17)
        assert rows[1][0] == 0.75
        assert rows[2][0] is None and rows[3][0] is None


def test_only_verified_exact_modal_is_eligible(db):
    add(db, 2)
    add(db, 3, GRADE="1121")
    add(db, 4, MARKET="Samrala")
    add(db, 5, TXN_DATE="30-03-2026")
    add(db, 6, UNIT="Bags")
    assert build(db)["gaps_available"] == 0
    with duckdb.connect(str(db)) as c:
        c.execute("""insert into week3_input.daily_quotes values
          ('2026-03-31','KHANNA','paddy','PUSA 1121',2600,'https://example.invalid/a',true),
          ('2026-03-30','KHANNA','paddy','PUSA 1121',2500,'https://example.invalid/b',false)""")
    assert build(db)["gaps_available"] == 2
    with duckdb.connect(str(db)) as c:
        assert c.execute(
            "select price_gap from week3.transaction_measures order by source_row"
        ).fetchall() == [(-100,), (None,), (None,), (None,), (-100,)]


def test_effective_msp_and_rollback_on_overlap(db):
    add(db, 2, VARIETY="Wheat", GRADE="Common", TYPE="Agency", PARTY_CODE="G001")
    add(db, 3, VARIETY="Wheat", GRADE="Common", TYPE="Sale", PARTY_CODE="P002")
    build(db)
    with duckdb.connect(str(db)) as c:
        c.execute(
            "insert into week3_input.buyer_map values ('G001','agency'), ('P002','private')"
        )
        c.execute("""insert into week3_input.msp values
           ('wheat','COMMON','test','2026-03-01','2026-03-31',2300,'demo','demo1',
            '2026-02-28','https://example.invalid/msp',true)""")
    assert build(db)["gaps_available"] == 1
    with duckdb.connect(str(db)) as c:
        c.execute("""insert into week3_input.msp values
           ('wheat','COMMON','test','2026-03-31','2026-04-01',2450,'demo','demo2',
            '2026-02-28','https://example.invalid/msp',true)""")
    with pytest.raises(ValueError, match="Overlapping"):
        build(db)
    with duckdb.connect(str(db)) as c:
        assert c.execute(
            "select price_gap from week3.transaction_measures order by source_row"
        ).fetchall() == [(200,), (None,)]


def test_missing_source_and_missing_database(db):
    with pytest.raises(ValueError, match="March"):
        build(db)
    with pytest.raises(FileNotFoundError):
        build(db.with_name("missing.duckdb"))


def test_header_comments_and_single_definition_search(tmp_path, monkeypatch):
    from src.harvestiq import build_clean

    for filename in build_clean.SCRIPTS:
        sql = (build_clean.SQL / filename).read_text(encoding="utf-8")
        assert sql.lstrip().startswith("--")
    build_clean.check_definitions()
    monkeypatch.setattr(build_clean, "SQL", tmp_path)
    (tmp_path / "duplicate.sql").write_text(
        "-- synthetic duplicate\nSELECT 1 AS price_gap, 2 AS price_gap, 3 AS payment_delay",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="price_gap expected once"):
        build_clean.check_definitions()
