# NIF100 — NIFTY 100 Financial Analytics Database

Sprint 1 Data Foundation

## Overview

This project builds a validated SQLite database (`nifty100.db`) from 12 source Excel datasets covering 92 NIFTY 100 companies with historical financial data from 2012–2024.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run full ETL load
make load

# Run data quality checks
make validate

# Run unit tests
make test
```

## Project Structure

```
nif100/
├── data/source/          # Symlink target for raw source files
├── db/schema.sql         # SQLite schema (11 tables)
├── src/etl/
│   ├── normaliser.py     # Data normalisation functions
│   ├── loader.py         # ETL loader (source -> SQLite)
│   └── validator.py      # DQ-01 through DQ-16 checks
├── tests/etl/
│   └── test_normaliser.py  # 64 unit tests
├── output/
│   ├── source_inventory.csv    # Dataset inventory
│   ├── source_mapping.csv      # Source-to-table mapping
│   ├── schema_decision.md      # Schema design rationale
│   ├── load_audit.csv          # ETL load audit
│   ├── validation_failures.csv # DQ check results
│   ├── dq_assumptions.md       # DQ rule assumptions
│   ├── manual_review.md        # 5-company manual review
│   └── sprint1_report.md       # Sprint 1 completion report
├── notebooks/
│   └── exploratory_queries.sql # 12 SQL queries
├── nifty100.db           # Final SQLite database
├── Makefile              # Build targets
├── requirements.txt      # Python dependencies
└── README.md
```

## Database Summary

| Table | Rows | Description |
|-------|------|-------------|
| companies | 92 | Master company reference |
| sectors | 92 | Sector classifications |
| peer_groups | 56 | Peer group memberships |
| profitandloss | 1,164 | Annual P&L statements |
| balancesheet | 1,058 | Annual balance sheets |
| cashflow | 1,056 | Annual cash flows |
| financial_ratios | 1,041 | Derived ratios + market data |
| stock_prices | 5,520 | Monthly OHLCV prices |
| documents | 1,456 | Annual report URLs |
| analysis | 16 | Growth metrics |
| prosandcons | 14 | Analyst notes |

## Data Quality

- 16 DQ rules implemented (DQ-01 to DQ-16)
- 0 CRITICAL failures after Sprint 1
- All FK checks pass (PRAGMA foreign_key_check = 0 rows)
- 64 unit tests, 0 failures

## Source Data

12 Excel files covering:
- 92 NIFTY 100 companies
- Financial data: 2012–2024
- Stock prices: Jan 2020–Dec 2024 (monthly)
- Annual reports: 2007–2024

Raw source files are NEVER modified by the ETL pipeline.
