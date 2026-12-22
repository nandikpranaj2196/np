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


---

### 2. Mutual Fund Analytics (`README.md`)

```markdown
# Mutual Fund Analytics Pipeline

An end-to-end Python analytics pipeline that ingests, models, and evaluates mutual fund data using a star schema to produce risk-adjusted performance metrics, composite scorecards, and visualizations.

## Overview
- **Goal:** Compare and rank mutual funds objectively on both returns and risk to identify consistently strong performers.
- **Architecture:** Star schema (fact and dimension tables) for fast, structured analytical queries.

## Architecture & Flow
```text
[Raw Fund Data] --> [Python ETL] --> [Star Schema (Fact/Dim)] --> [Risk-Adjusted Scoring] --> [Scorecards & Charts]
git clone [https://github.com/nandikpranaj2196/](https://github.com/nandikpranaj2196/)<repo-name>.git
cd <repo-name>
pip install -r requirements.txt
python main.py

---

### 3. Model Rocket Design & Flight Simulation (`README.md`)

```markdown
# Model Rocket Design & Flight Simulation

Designed and built a model rocket with simulated apogee and stability analysis using OpenRocket during my work with Indian Space Lab.

## Overview
- **Goal:** Design a stable model rocket and verify its approximate apogee and flight profile before launch to stay within safe atmospheric limits.
- **Focus:** Core aerodynamics, stability margins, and flight profile simulation.

## Workflow
```text
[Airframe & Fin Design] --> [OpenRocket Simulation] --> [Apogee & Stability Check] --> [Build & Safe Flight Plan]
# File Integrity Monitoring (FIM) Framework for False Alarm Reduction

An intelligent File Integrity Monitoring (FIM) framework that preserves file integrity while accurately distinguishing expected file changes from malicious activity, using SHA-256 hashing and an automated bot for real-time monitoring and instant alerts.

## Overview
- **Goal:** Detect unauthorized file modifications in real time while reducing false alarms caused by benign updates.
- **Core Mechanism:** Cryptographic hashing (`SHA-256`) paired with baseline comparison and automated alerting.

## Workflow
```text
[Monitored Files] --> [SHA-256 Hash] --> [Compare vs Baseline] --> [Benign? Log / Skip] / [Mismatch? Bot Alert]
git clone [https://github.com/nandikpranaj2196/](https://github.com/nandikpranaj2196/)<repo-name>.git
cd <repo-name>
pip install -r requirements.txt
python main.py

