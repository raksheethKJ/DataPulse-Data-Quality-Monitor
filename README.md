
# DataPulse — Automated Data Quality Monitoring System

An automated data quality monitoring platform designed to
identify, validate, and quarantine inconsistent data in
enterprise data pipelines.

## Project Overview

DataPulse helps data engineering teams identify data quality
issues before unreliable records reach downstream analytics
and reporting systems.

The platform combines a configurable Python validation engine,
interactive Streamlit dashboard, automated testing, audit
reporting, and scheduled GitHub Actions workflows.

## Business Problem

Enterprise data pipelines frequently encounter:

- Duplicate records
- Missing values
- Invalid transaction amounts
- Schema inconsistencies
- Invalid categorical values
- Outdated data

DataPulse detects these issues and quarantines affected records
to improve downstream data reliability.

## Key Features

- Configurable data quality validation
- Schema validation
- Duplicate detection
- Missing value detection
- Range validation
- Category validation
- Data freshness monitoring
- Invalid record quarantine
- Interactive Streamlit dashboard
- CSV dataset upload
- Plotly visualizations
- Downloadable validation reports
- JSON and Markdown audit reports
- Automated testing using Pytest
- Scheduled GitHub Actions workflow
- Optional Slack alert integration

## Architecture

```mermaid
flowchart TD
    A[CSV Data Source] --> B[Python Monitoring Engine]
    C[JSON Validation Rules] --> B
    B --> D[Data Quality Checks]
    D --> E[Validation Results]
    D --> F[Quarantined Records]
    E --> G[Audit Reports]
    E --> H[Streamlit Dashboard]
    F --> H
    G --> I[Optional Slack Alerts]
    J[GitHub Actions] --> B
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Monitoring engine |
| Pandas | Data processing |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| JSON | Validation configuration |
| Pytest | Automated testing |
| GitHub Actions | Pipeline automation |
| Slack Webhook | Optional notifications |

## Project Structure

```text
dq-monitor/
├── .github/
│   └── workflows/
├── config/
│   └── rules.json
├── data/
│   └── sample_orders.csv
├── reports/
├── src/
│   └── monitor.py
├── tests/
│   └── test_monitor.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository and navigate to the project directory.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Monitoring Pipeline

```bash
python src/monitor.py --data data/sample_orders.csv --rules config/rules.json --out-dir reports
```

## Launch the Dashboard

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

## Sample Execution Results

| Metric | Result |
|---|---|
| Total quality checks | 9 |
| Passed checks | 4 |
| Failed checks | 5 |
| Check pass rate | 44.44% |
| Quarantined records | 3 |

The sample dataset intentionally contains invalid records
to demonstrate the monitoring engine's detection capabilities.

Freshness results may vary depending on execution time.

## Automated Testing

```bash
python -m pytest -v
```

Verified test results:

- Clean dataset validation: PASSED
- Dirty dataset detection and quarantine: PASSED
- Total tests: 2
- Failed tests: 0

## Industrial Applications

- E-commerce transaction monitoring
- Financial data validation
- ETL pipeline quality assurance
- Supply chain data monitoring
- Data warehouse quality checks
- Business intelligence data reliability

## Future Enhancements

- Database integration
- Historical data quality trends
- Automated data correction
- Data drift detection
- Expanded test coverage
- Cloud deployment

## Conclusion

DataPulse demonstrates practical data engineering concepts
including data validation, pipeline monitoring, configurable
quality rules, automated testing, reporting, and workflow
automation.
