import sys
import duckdb
import polars as pl
import pandas as pd
import pandera.pandas as pa
import pyarrow
import streamlit

def test_python_version():
    assert sys.version_info >= (3, 11)

def test_synthetic_parquet_query(tmp_path):
    path = tmp_path / "sample.parquet"
    pl.DataFrame({"quantity": [2, 3]}).write_parquet(path)
    with duckdb.connect(":memory:") as conn:
        assert conn.execute("SELECT SUM(quantity) FROM read_parquet(?)", [str(path)]).fetchone() == (5,)

def test_synthetic_validation():
    schema = pa.DataFrameSchema({"quantity": pa.Column(int, pa.Check.gt(0))})
    frame = pd.DataFrame({"quantity": [2, 3]})
    assert len(schema.validate(frame)) == 2

def test_synthetic_reconciliation():
    # Example only: future ingestion must reconcile actual source rows individually.
    received, loaded, corrected, set_aside = 5, 2, 1, 2
    assert received == loaded + corrected + set_aside
