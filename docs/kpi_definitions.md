# Business KPI Definitions

## Dataset Scale

| KPI | Definition |
|---|---|
| Total Records | Number of source question-answer records |
| Unique Questions | Distinct validated question keys |
| Unique Products | Distinct valid product identifiers |
| Unique Brand Labels | Distinct normalized brand labels |
| Product Categories | Number of selected product categories |

## Customer Information Needs

| KPI | Definition |
|---|---|
| Questions per Product | Unique question keys divided by unique products |
| Median Questions per Product | Median product-level question count |
| Question Topic Share | Questions assigned to a topic divided by eligible questions |
| Answer Availability | Question keys with at least one valid answer divided by eligible question keys |
| Multiple Answer Rate | Question keys with multiple distinct answers divided by eligible question keys |

## Product Information Quality

| KPI | Definition |
|---|---|
| Brand Completeness | Products with valid brand information divided by eligible products |
| Description Completeness | Products with valid descriptions divided by eligible products |
| Bullet Point Completeness | Products with valid bullet points divided by eligible products |
| Metadata Conflict Rate | Products with conflicting metadata divided by eligible products |

## Decision Support

| KPI | Definition |
|---|---|
| Potential Content Gap Rate | Eligible questions flagged by validated content-gap rules divided by eligible questions |
| Content Improvement Priority | A documented prioritization score based on validated information-need indicators |

## Interpretation

Question volume is not equivalent to sales volume or purchase demand.

Answer availability does not measure customer satisfaction,
response time, or answer correctness.

Normalized brand labels are not necessarily distinct legal companies.

Potential content gaps are analytical indicators that require further
review and do not establish confirmed product catalog defects.

Question keys and product-level aggregation rules must be finalized
after data quality and entity integrity validation.
