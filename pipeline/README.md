# Raw ingestion

Run from the project root with the virtual environment active:
`python -m pipeline.ingest SOURCE_DIR PRIVATE_DB_PATH PRIVATE_LOG_PATH`


Supply exactly 12 CSV files with a common header. Use new, distinct output paths outside the repository; existing outputs are not overwritten.

Fields are loaded as strings; wrong-width rows are set aside. The log reconciles per-file counts and SHA-256 hashes. Keep the source, database and log private.

Test: `python -m pytest tests/test_ingest.py`