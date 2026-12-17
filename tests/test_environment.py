import sys
import duckdb
import polars as pl
import pandera.polars as pa


def test_python_version():
    assert sys.version_info >= (3, 11)


def test_duckdb_and_polars_work_together():
    con = duckdb.connect(":memory:")
    df = pl.DataFrame({"crop": ["wheat", "rice"], "price": [2200.0, 2800.0]})
    result = con.sql("SELECT crop, price FROM df WHERE price > 2500").pl()
    assert result.shape == (1, 2)


def test_pandera_validation():
    schema = pa.DataFrameSchema({
        "crop": pa.Column(str, nullable=False),
        "price": pa.Column(float, pa.Check.gt(0)),
    })
    df = pl.DataFrame({"crop": ["wheat"], "price": [2200.0]})
    schema.validate(df)