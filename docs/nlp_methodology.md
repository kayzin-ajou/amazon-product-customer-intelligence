# Statistical and Text Analytics Methodology

## Statistical Analysis

The unit of analysis is the product.

Products appearing in multiple selected categories
are excluded from inferential comparisons.

Kruskal-Wallis tests compare question count distributions
across eligible categories.

Mann-Whitney U tests compare products with both metadata
fields present against products missing at least one field.

Cliff's delta measures rank-based effect size.

Percentile bootstrap intervals estimate median differences
using 500 resamples and a fixed random seed.

Bootstrap intervals are individual, unadjusted 95% intervals.

Holm correction is applied across the completed statistical
tests to control multiple comparisons.

The minimum group size is 20 products.

The observational dataset does not establish causality,
representative sampling, or independence of all products.

## Exploratory Keyword Analysis

TF-IDF is applied to a deterministic sample of up to
5,000 questions per category.

The vocabulary is limited to 18,000 features.

Unigrams and bigrams are included.

Sparse matrices are used to reduce memory consumption.

Keyword rankings are exploratory and do not represent
full-dataset keyword frequencies.

## Customer Question Classification

Seven business-oriented topics are defined using
transparent regular expression rules.

The full dataset is processed in sequential batches
of 4,096 records.

The classification method supports multiple topics
per question.

Unclassified questions are retained and reported.

## Product Information Screening

Questions are compared against product descriptions
and five bullet point fields from the associated source record.

A matching topic keyword indicates lexical evidence,
not confirmation that the question is answered.

A missing topic keyword indicates a screening candidate,
not a confirmed catalog information gap.

Records with no metadata are reported separately.

Product titles and original live product pages are
not evaluated by this screening method.

## Content Review Prioritization

Products with at least 10 classified questions and
one or more keyword-mismatch candidates enter the review queue.

Products are ranked by candidate question volume,
candidate share, and classified question volume.

Review capacities of 50, 100, 250, 500 and 1,000
products are evaluated.

Coverage measures historical screening candidates
within the eligible review queue.

Coverage does not estimate sales uplift, future question
reduction, financial return, or causal impact.

## Validation

Automated tests verify classification rule behavior,
record reconciliation, topic counts, statistical outputs,
and review scenario calculations.

A stratified manual review sample is retained privately.

Automated tests do not establish real-world classification
precision or recall.

Manual review remains necessary before treating
screening results as operational recommendations.

## Data Governance

Raw question text, product identifiers, product metadata,
and review samples remain in private local storage.

Public distribution is subject to source data terms.
