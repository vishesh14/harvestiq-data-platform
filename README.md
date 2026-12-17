# HarvestIQ Data Platform

HarvestIQ Phase 1: Data Foundation and Market Analytics

Data foundation and market analytics for HarvestIQ: validated agricultural market data pipelines built on Python, DuckDB and Polars.

---

## Table of Contents

- [About the Project](#about-the-project)
- [Tech Stack](#tech-stack)
- [Repository Layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Verify the Setup](#verify-the-setup)
- [Development Workflow](#development-workflow)
- [Roadmap](#roadmap)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

---

## About the Project

HarvestIQ helps users make better decisions from agricultural market data. Phase 1 builds the data layer everything else depends on: clean, trusted datasets and a repeatable analytics workflow.

### Objectives

- Ingest raw market data (commodity prices, arrivals, regional market records) from source files and APIs.
- Enforce data quality with schema validation so bad records are caught early.
- Store curated data in DuckDB for fast SQL analytics.
- Deliver core market analytics: price trends, moving averages, seasonality, volatility and cross-market comparisons.
- Provide a reproducible development environment with tests, linting and documented setup.

### Scope

| In scope (Phase 1) | Out of scope (later phases) |
|---|---|
| Repository and environment setup | Forecasting models |
| Ingestion pipelines | User-facing apps and APIs |
| Data cleaning and transformation | Real-time streaming |
| Validation rules (pandera) | |
| DuckDB schema and analytics queries | |
| Tests and documentation | |

---

## Tech Stack

| Area | Tool |
|---|---|
| Language | Python 3.11+ |
| Data processing | [Polars](https://pola.rs/) |
| Analytics database | [DuckDB](https://duckdb.org/) |
| Data validation | [pandera](https://pandera.readthedocs.io/) |
| Testing | pytest |
| Linting / formatting | ruff |
| Version control | Git |

---

## Repository Layout

The folders below are already part of the repository, so there is nothing to create after cloning.

```
harvestiq-data-platform/
├── src/
│   └── harvestiq/        # Ingestion, transformation and validation code
├── sql/                  # DuckDB SQL for market analytics
├── notebooks/            # Exploration notebooks
├── data/
│   ├── raw/              # Source files (not committed)
│   └── processed/        # Cleaned outputs (not committed)
├── tests/                # Automated tests
├── docs/                 # Documentation
├── pyproject.toml        # Project metadata and dependencies
├── requirements.lock.txt # Pinned dependency versions
└── README.md
```

---

## Prerequisites

- Python 3.11 or higher ([download](https://www.python.org/downloads/)). On Windows, tick **"Add python.exe to PATH"** during installation.
- Git ([download](https://git-scm.com/downloads))
- VS Code (recommended) with the Python, Pylance and Ruff extensions

Check your versions:

```bash
python --version
git --version
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/vishesh14/harvestiq-data-platform.git
cd harvestiq-data-platform
```

### 2. Create a virtual environment

Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks the script, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Your prompt should now start with `(.venv)`.

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install duckdb polars "pandera[polars]" pyarrow pytest ruff
```

To install the exact versions the project was developed with:

```bash
pip install -r requirements.lock.txt
```

### 4. Select the interpreter in VS Code

1. Press `Ctrl+Shift+P` (`Cmd+Shift+P` on Mac).
2. Run Python: Select Interpreter.
3. Choose the interpreter inside `.venv`.

---

## Verify the Setup

Run the environment smoke tests:

```bash
pytest -v
```

All tests in `tests/test_environment.py` should pass. They confirm that:

- Python is version 3.11 or higher
- DuckDB and Polars work together
- pandera can validate a Polars DataFrame

Quick manual check:

```bash
python -c "import duckdb, polars, pandera; print('Environment OK')"
```

---

## Development Workflow

```bash
# Lint and format
ruff check .
ruff format .

# Run tests
pytest

# Commit
git add .
git commit -m "feat: short description of the change"
git push
```

Commit message prefixes: `feat`, `fix`, `docs`, `test`, `chore`, `refactor`.

Data files: place source files in `data/raw/`. The `data/` folders are git-ignored, so raw and processed data are never committed.

---

## Roadmap

- [x] Repository and Python environment (Python 3.11+, DuckDB, Polars, pandera)
- [ ] Ingestion pipelines for raw market data
- [ ] Cleaning and transformation layer
- [ ] pandera validation schemas
- [ ] DuckDB database schema
- [ ] Market analytics queries (trends, moving averages, volatility, regional comparison)
- [ ] Tests for pipelines and analytics
- [ ] Documentation and usage examples

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Python was not found` (Windows) | Install Python from python.org, then reopen the terminal. Turn off the `python.exe` and `python3.exe` entries under Settings > Apps > Advanced app settings > App execution aliases. |
| `python3.11` not recognised (Windows) | Use `python` or `py -3.11` instead. `python3.11` is a Linux/Mac command. |
| Activation script is blocked | Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`. |
| `git push` rejected (non-fast-forward) | Run `git pull --rebase origin main`, then push again. |
| Imports show errors in VS Code | Select the `.venv` interpreter (see step 4 of Setup). |

---

## Contributing

1. Create a branch: `git checkout -b feat/your-change`
2. Make your changes and add tests
3. Run `ruff check .` and `pytest`
4. Open a pull request into `main`

---

## Author

Vishesh Bilgaiyan | [GitHub](https://github.com/vishesh14)