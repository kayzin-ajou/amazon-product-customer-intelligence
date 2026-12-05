# Streamlit Analytics Application

## Application

Amazon Product & Customer Intelligence Analytics

## Navigation

- Overview
- Product Intelligence
- Customer Questions
- Content Screening
- Review Planner
- Methodology

## Architecture

The application uses aggregate CSV files generated
by the analytical pipeline.

Raw JSON, Parquet files, DuckDB databases,
individual questions, answers, and product identifiers
are not required at application runtime.

## Local Execution

From the project root:

    source .venv/bin/activate
    python scripts/23_prepare_dashboard_data.py
    python -m streamlit run app/streamlit_app.py

## Runtime Requirements

- Streamlit
- Pandas
- Plotly

Dependency versions are recorded in app/requirements.txt.

## Features

- Category filtering
- Aggregated business KPIs
- Interactive Plotly visualizations
- Customer information topic analysis
- Metadata screening analysis
- Historical review capacity scenarios
- CSV export
- Missing-file error handling

## Testing

    python -m pytest tests/ -q

The test suite validates application behavior,
analytical calculations, navigation, filters,
CSV serialization, and missing-data handling.

## Deployment

Platform: Streamlit Community Cloud

Entry point: app/streamlit_app.py

Python version: 3.12

Deployment remains subject to dataset terms review.

## Data Governance

The application reads category-level and topic-level
statistical outputs rather than source records.

Raw data and private reports remain excluded
from version control.

The source dataset is published through the
AWS Open Data Registry under CDLA Permissive 1.0.

The separate source README contains additional
copyright and usage language.

Public distribution remains pending review.

## Limitations

This application is a historical analytical tool,
not a live Amazon monitoring system.

Screening candidates require human investigation.

Review scenarios do not estimate future sales,
customer satisfaction, or causal business impact.
