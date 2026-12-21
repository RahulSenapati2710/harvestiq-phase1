# HarvestIQ Phase 1 — Week 1 foundation

Reproducible agricultural transaction analytics setup. This repository contains code and synthetic tests only; no client data, confidential business documents or personal identifiers are included.

## Setup

Use Python 3.12 (the tested version; meets the Python 3.11+ project requirement), Git and optionally Docker. From the project root:

```bash
python --version
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell alternative: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m pipeline.check_environment
python -m pytest -q
```

DuckDB provides SQL over Parquet; Polars and pandas handle tabular data; Pandera validates schemas; PyArrow supports Parquet; Streamlit supports the dashboard; pytest and GitHub Actions verify the setup. The dependency file is frozen from a clean tested virtual environment. On Windows, if script activation is blocked, invoke `.venv\Scripts\python.exe` directly.

Optional container smoke check: `docker build -t harvestiq-week1 . && docker run --rm harvestiq-week1`. This tests the environment only, not the complete future pipeline.

## Folder layout

- `pipeline/`: ingestion, validation and environment check
- `sql/`: documented warehouse queries
- `metrics/`: single definitions of analytical measures
- `notebooks/`: exploratory analysis (no client data or notebook outputs committed)
- `dashboard/`: Streamlit application
- `tests/`: automated checks using synthetic data
- `data/`: local-only raw, market, clean and quarantine folders

## Workflow and scope

Phase 1: setup; load twelve files and reconcile every input row; validate each column; de-identify farmer identifiers; collect unedited market benchmarks with source metadata; model clean SQL tables; release a dashboard, quality note, findings report and demo. Forecasting is out of scope. Business rules and schemas must be confirmed against the client BRD before implementation; this setup does not claim completion of data ingestion or analysis.

Use one team repository. Create a task branch, make small commits, open a pull request, request teammate review and merge only after approval. Do not commit credentials, client data, extracts, outputs, notebook data or logs. Use synthetic test records. Keep confidential docs and raw data outside Git, even if the repository is private. Review staged changes carefully before every commit.

Week 1 acceptance: Python version >=3.11, dependencies installed and importable, README and locked requirements present, synthetic smoke tests passing. Team repository link and teammate access must be configured separately.
