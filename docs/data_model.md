# Analytical Data Model

## Architecture

Raw Amazon-PQA JSON files are parsed in batches and converted
to compressed Parquet files.

DuckDB provides analytical access through raw, clean,
and analytics schemas.

## Dimensions

### dim_category

Grain: One record per product category.

### dim_brand

Grain: One record per normalized brand label.
Brand key zero represents missing brand information.

### dim_product

Grain: One record per category and ASIN combination.

A representative brand is selected using the most frequently
observed normalized brand label, with alphabetical tie-breaking.

Metadata availability indicates whether a field is present
in at least one source record for the category-product pair.

## Facts

### fact_questions

Grain: One record per source question.

Product keys may be null where product identifiers are missing.

### fact_answers

Grain: One record per nested answer object.

Implemented as a view using DuckDB JSON expansion.

## Analytics Views

- category_metrics
- product_metrics
- brand_metrics
- product_concentration
- metadata_analysis

## Integrity Validation

- Unique dimension and question identifiers
- Referential integrity checks
- Source and analytical row reconciliation
- Nested answer count reconciliation
- Category, product, brand and metadata aggregation validation

Integrity checks are implemented programmatically.
The model uses generated surrogate keys that can change
when rebuilt with different source data.

## Design Decisions

Large text fields are retained in the staged data instead
of being duplicated across analytical tables.

Global product counts use distinct ASINs.
Category-level product counts use category-ASIN combinations.

Brand comparisons use a provisional minimum of 20 products.

Question volume is an observed information-need indicator,
not a measure of sales performance or catalog defects.
