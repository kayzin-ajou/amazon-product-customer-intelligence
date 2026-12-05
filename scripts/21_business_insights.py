from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "reports/private"
DATA = PRIVATE / "analytics"

source = json.loads(
    (PRIVATE / "corrected_dataset_summary.json").read_text()
)

nlp = json.loads(
    (DATA / "nlp_summary.json").read_text()
)

category = pd.read_csv(DATA / "category_metrics.csv")
concentration = pd.read_csv(DATA / "product_concentration.csv")
topics = pd.read_csv(DATA / "topic_metrics.csv")
tests = pd.read_csv(DATA / "statistical_tests.csv")
scenarios = pd.read_csv(DATA / "review_capacity_scenarios.csv")
queue = pd.read_csv(DATA / "content_review_queue.csv")

review_path = DATA / "manual_review_results.csv"

review_count = (
    len(pd.read_csv(review_path))
    if review_path.exists()
    else 0
)

def label(value):
    return str(value).replace("_", " ").title()

def rate(numerator, denominator):
    return 100 * numerator / denominator if denominator else 0

top_category = category.loc[category["questions"].idxmax()]

highest_intensity = category.loc[
    category["questions_per_product"].idxmax()
]

highest_concentration = concentration.loc[
    concentration["top_10pct_question_share"].idxmax()
]

lowest_description = category.loc[
    category["description_completeness_pct"].idxmin()
]

topic_summary = (
    topics.groupby("topic", as_index=False)[[
        "question_count",
        "no_keyword_match",
        "no_metadata"
    ]].sum()
)

top_topic = topic_summary.loc[
    topic_summary["question_count"].idxmax()
]

top_screening = topic_summary.loc[
    topic_summary["no_keyword_match"].idxmax()
]

scenario = scenarios.loc[
    scenarios["review_capacity"] == 100
].iloc[0]

significant = tests.loc[
    tests["adjusted_p_value"] < 0.05
]

report = f"""# Amazon Product & Customer Intelligence Analytics

## Executive Summary

This project analyzes {source['records']:,} question records,
associated with {source['products']:,} unique product identifiers,
across {source['categories']} selected electronics categories.

The dataset contains {source['valid_answer_entries']:,}
nonblank answer entries.

The objective is to identify customer information needs,
evaluate available product metadata, and develop a transparent
content review prioritization framework.

## 1. Category-Level Question Activity

{label(top_category['category'])} contains the largest question
volume, with {int(top_category['questions']):,} questions,
representing {top_category['question_share_pct']:.2f}% of
the selected dataset.

{label(highest_intensity['category'])} has the highest average
question count per category-product record
({highest_intensity['questions_per_product']:.2f}).

These results describe recorded question activity,
not sales performance or market demand.

## 2. Product Question Concentration

In {label(highest_concentration['category'])}, the top 10%
of products, rounded up to a whole product count, account for
{highest_concentration['top_10pct_question_share']:.2f}%
of linked question records.

Concentrated question activity suggests that reviewing a
limited subset of products may cover a substantial share
of recorded information needs.

## 3. Product Metadata Availability

{label(lowest_description['category'])} has the lowest
description availability among the selected categories,
at {lowest_description['description_completeness_pct']:.2f}%.

Missing fields in this research dataset do not establish
that information was missing from the original product page.

## 4. Statistical Analysis

A total of {len(tests)} statistical comparisons were completed.

After Holm correction, {len(significant)} comparisons
met the adjusted significance threshold of 0.05.

The results must be interpreted alongside effect sizes,
confidence intervals, and the limitations of the sample.

"""

for _, row in tests.loc[
    tests["test"] == "Mann-Whitney U"
].iterrows():

    report += (
        f"- {label(row['category'])}: "
        f"median complete = {row['median_complete']:.1f}; "
        f"median incomplete = {row['median_incomplete']:.1f}; "
        f"Cliff's delta = {row['effect_size']:.4f}; "
        f"adjusted p = {row['adjusted_p_value']:.4g}; "
        f"median difference CI = "
        f"[{row['ci_lower']:.2f}, {row['ci_upper']:.2f}].\n"
    )

report += f"""
## 5. Customer Information Needs

The rule-based NLP system assigned at least one topic to
{nlp['classified_questions']:,} of
{nlp['eligible_questions']:,} eligible questions.

Classification coverage was
{rate(nlp['classified_questions'], nlp['eligible_questions']):.2f}%.

The most frequently assigned topic was {top_topic['topic']},
with {int(top_topic['question_count']):,} question-topic matches.

Topic counts can overlap because questions may contain
multiple information needs.

## 6. Product Information Screening

The screening system identified
{nlp['gap_candidate_questions']:,} questions containing
at least one topic without a corresponding metadata
keyword match.

{top_screening['topic']} generated the largest number of
keyword-mismatch matches
({int(top_screening['no_keyword_match']):,}).

These are candidates for human investigation rather than
confirmed information defects.

## 7. Content Review Strategy

The eligible review queue contains {len(queue):,}
category-product records.

Under a review capacity of 100 products,
{int(scenario['products_selected']):,} records are selected.

This covers
{int(scenario['candidate_questions_covered']):,}
historical screening candidate questions, equivalent to
{scenario['candidate_coverage_pct']:.2f}% of candidates
within the eligible queue.

The result does not estimate future question reduction,
sales uplift, or return on investment.

## 8. Business Recommendations

1. Validate high-volume question topics against current
   product pages before making catalog changes.

2. Investigate products with concentrated information needs
   using the prioritized review queue.

3. Review the {top_screening['topic']} information category
   as an initial screening area.

4. Check metadata completeness at the source before
   concluding that product content is missing.

5. Conduct a controlled pilot to evaluate whether verified
   content improvements affect customer experience.

## 9. Validation Status

Manual sample rows reviewed: {review_count}.

Human review is exploratory and does not establish
population-level classification precision or recall.

Automated rule tests and reconciliation checks address
software behavior and data integrity.

## 10. Limitations

- The research dataset covers five selected categories.
- Sales, product impressions, conversion and revenue are unavailable.
- The observation period has not been established.
- Question volume may depend on exposure and product popularity.
- Metadata may differ from historical or current product pages.
- Keyword matching does not measure semantic answer completeness.
- Statistical relationships are observational.
- Results must not be presented as current Amazon performance.

## Data Source

Amazon-PQA:
https://registry.opendata.aws/amazon-pqa/

Research reference:
Rozen et al. (2021), Answering Product-Questions by Utilizing
Questions from Other Contextually Similar Products.
https://aclanthology.org/2021.naacl-main.23/

This is an independent portfolio analysis.
"""

output = PRIVATE / "business_insights.md"

output.write_text(report, encoding="utf-8")

print(report)
print("\nBUSINESS INSIGHTS GENERATED:", output)
