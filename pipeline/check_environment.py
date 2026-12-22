"""Verify core dependencies without reading any client records."""
import sys
from importlib.metadata import version

def main():
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11 or later required")
    import duckdb
    import polars
    import pandas
    import pandera.pandas
    import pyarrow
    import streamlit
    print("Python", sys.version.split()[0])
    for package in ("duckdb", "polars", "pandas", "pandera", "pyarrow", "streamlit", "pytest"):
        print(f"{package}: {version(package)}")
    with duckdb.connect(":memory:") as conn:
        assert conn.execute("SELECT 1").fetchone() == (1,)
    print("Environment check passed")

if __name__ == "__main__":
    main()
