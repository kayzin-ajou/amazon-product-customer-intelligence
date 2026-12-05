# Amazon Product & Customer Intelligence Analytics

An end-to-end data analytics project analyzing customer
information needs, product metadata, answer activity,
and content review priorities using Amazon-PQA.

## Live Dashboards

- [Streamlit Application](https://amazon-kz.streamlit.app)
- [Tableau Dashboard](https://public.tableau.com/app/profile/kay.zin1529/viz/amazon_product_customer_intelligence/CustomerNeedsReviewStrategy)

## Project Overview

- 708,088 customer question records
- 38,841 category-product records
- 1,379,679 valid answer entries
- 5 electronics categories

## Business Objectives

- Identify customer information needs.
- Analyze product-level question concentration.
- Evaluate product metadata availability.
- Investigate statistical relationships between metadata
  availability and question activity.
- Prioritize product content review candidates.

## Technology Stack

| Technology | Purpose |
|---|---|
| AWS S3 | Official data acquisition |
| Python | ETL and analytical processing |
| Parquet | Compressed columnar storage |
| DuckDB | Analytical database |
| SQL | Data modeling and business analytics |
| Pandas | Data analysis |
| SciPy | Statistical hypothesis testing |
| Scikit-learn | TF-IDF keyword analysis |
| Matplotlib | Exploratory visualization |
| Jupyter | Analytical documentation |
| Excel | Business reporting |
| Tableau | Business intelligence dashboards |
| Streamlit | Interactive analytics application |
| Pytest | Automated validation |

## Analytical Workflow

AWS S3 → JSON → ETL → Parquet → DuckDB
→ SQL Analytics → Statistical Analysis → NLP
→ Excel → Tableau → Streamlit

## Analysis

- Data quality and schema validation
- Dimensional data modeling
- Category, product and brand analytics
- Pareto and concentration analysis
- Kruskal-Wallis and Mann-Whitney U tests
- Cliff's delta and bootstrap confidence intervals
- Holm multiple-testing correction
- TF-IDF keyword extraction
- Multi-label rule-based topic classification
- Product metadata screening
- Content review capacity scenarios

## Key Findings

- Traditional Laptops account for 41.2% of question records.
- Routers have the highest average questions per product
  at 33.96.
- Keyboards have the highest average answers per question
  at 2.15.
- The top 10% of routers account for 74.2% of linked
  question records.
- Reviewing up to 1,000 category-product records covers
  approximately 61.2% of historical screening candidates
  within the eligible review queue.

## Tableau Dashboards

1. Product & Customer Overview
2. Product Content Intelligence
3. Customer Needs & Review Strategy

The local workbook contains 14 worksheets and 3 dashboards.

## Streamlit Application

- Overview
- Product Intelligence
- Customer Questions
- Content Screening
- Review Planner
- Methodology

The application uses aggregated analytical outputs
rather than raw customer records.

Live application: https://amazon-kz.streamlit.app

## Project Structure

    app/          Streamlit application
    docs/         Technical documentation
    notebooks/    Jupyter notebooks
    scripts/      ETL and analytics pipeline
    sql/          SQL analysis and data modeling
    tests/        Automated validation
    dashboard/    Local BI deliverables
    reports/      Local business reports

Raw data, databases and generated analytical outputs
are excluded from version control.

## Validation

28 automated tests passed in the local environment,
covering analytical calculations, data reconciliation,
NLP rules and Streamlit application behavior.

## Data Source

Amazon-PQA, accessed on December 5, 2026.

https://registry.opendata.aws/amazon-pqa/

Dataset license listed by AWS: CDLA Permissive 1.0.

https://cdla.dev/permissive-1-0/

Source documentation:

https://amazon-pqa.s3.amazonaws.com/readme.txt

Rozen et al. (2021). Answering Product-Questions by
Utilizing Questions from Other Contextually Similar Products.

https://aclanthology.org/2021.naacl-main.23/

Raw source records are not redistributed.

## Limitations

- Question volume does not measure sales or conversions.
- Metadata availability does not establish catalog defects.
- Rule-based classification coverage is not model accuracy.
- Statistical associations do not establish causality.
- Review scenarios do not predict future business impact.
- The dataset is historical, not live Amazon performance.

Independent portfolio project.
Not affiliated with or endorsed by Amazon.
