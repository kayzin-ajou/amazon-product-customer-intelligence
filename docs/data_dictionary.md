# Amazon-PQA Data Dictionary

## Source Dataset

Amazon Product Questions and Answers (Amazon-PQA)

Source:
https://registry.opendata.aws/amazon-pqa/

## Source Data Grain

One source record represents a question associated with
an Amazon product identifier (ASIN).

Multiple answer objects may be nested within a question record.

## Source Fields

| Field | Type | Description |
|---|---|---|
| asin | String | Amazon product identifier |
| question_id | String | Question identifier |
| question_text | String | Customer question |
| brand_name | String | Product brand label |
| item_name | String | Product title |
| product_description | String | Product description |
| bullet_point1 | String | Product feature 1 |
| bullet_point2 | String | Product feature 2 |
| bullet_point3 | String | Product feature 3 |
| bullet_point4 | String | Product feature 4 |
| bullet_point5 | String | Product feature 5 |
| question_type | String | Source question type |
| answer_aggregated | String | Source aggregated answer field |
| answers | Array | Nested answer objects |

## Derived Fields

| Field | Definition |
|---|---|
| category | Category derived from the source filename |
| source_row | Original record position |
| asin_id | Standardized name for source ASIN |
| answers_json | Serialized original answer array |
| answer_text | Combined nonblank answer texts |
| answer_count | Number of answer objects |
| valid_answer_count | Number of nonblank answer texts |
| distinct_answer_count | Number of distinct trimmed answer texts |
| bullet_points | Array of nonblank product features |
| bullet_point_count | Number of nonblank product features |
| brand_normalized | Trimmed lowercase brand label |

## Data Quality Management

The initial ETL used field names from the source documentation.
Schema validation identified differences between those names
and the downloaded JSON files.

The pipeline was revised using the observed 14-field schema.

Original records were retained, and row counts are reconciled
between source JSON, Parquet, and DuckDB.

No missing product identifiers or answers were fabricated.

## Limitations

A nonblank answer does not establish answer accuracy or quality.

Question and answer volumes do not measure purchase conversion,
sales revenue, or customer satisfaction.

The observation period is not established by the publication date.

The meaning of question_type and answer_aggregated values
requires further verification.
