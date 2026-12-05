from db_utils import ROOT, connect_db
from topic_rules import (
    RULES,
    normalize_text,
    classify_question,
    metadata_status
)

from collections import Counter, defaultdict
import csv
import json
import random

OUTPUT = ROOT / "reports/private/analytics"
OUTPUT.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 4096
REVIEW_SAMPLE_SIZE = 3

rng = random.Random(42)

category_stats = defaultdict(Counter)
topic_stats = defaultdict(Counter)
product_stats = defaultdict(Counter)

review_counts = Counter()
review_samples = defaultdict(list)

processed = 0


def write_csv(name, rows, columns):

    path = OUTPUT / name

    with path.open(
        "w", newline="", encoding="utf-8"
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(rows)

    print("SAVED |", path.name)


def collect_review(
    category, topic, status,
    question_id, question, metadata
):

    key = (category, topic, status)

    review_counts[key] += 1

    sample = review_samples[key]

    if len(sample) < REVIEW_SAMPLE_SIZE:
        position = len(sample)
    else:
        position = rng.randrange(review_counts[key])

    if position >= REVIEW_SAMPLE_SIZE:
        return

    row = {
        "category": category,
        "topic": topic,
        "screening_status": status,
        "question_id": question_id,
        "question_text": question,
        "metadata_text": metadata,
        "topic_correct": "",
        "metadata_assessment_correct": "",
        "review_notes": ""
    }

    if position == len(sample):
        sample.append(row)
    else:
        sample[position] = row


with connect_db(read_only=True) as con:

    expected = con.execute("""
        SELECT COUNT(*)
        FROM clean.qa_staged
    """).fetchone()[0]

    cursor = con.execute("""
        SELECT
            s.category,
            s.question_id,
            p.product_key,
            s.question_text,
            s.product_description,
            s.bullet_point1,
            s.bullet_point2,
            s.bullet_point3,
            s.bullet_point4,
            s.bullet_point5

        FROM clean.qa_staged s

        JOIN clean.dim_category c
            ON s.category = c.category

        LEFT JOIN clean.dim_product p
            ON c.category_key = p.category_key
           AND s.asin_id = p.asin_id

        ORDER BY s.category, s.source_row
    """)

    while True:

        batch = cursor.fetchmany(BATCH_SIZE)

        if not batch:
            break

        for row in batch:

            (
                category,
                question_id,
                product_key,
                question,
                *metadata_fields
            ) = row

            processed += 1

            cat = category_stats[category]
            cat["total_records"] += 1

            if product_key is not None:
                prod = product_stats[product_key]
            else:
                prod = None

            if not normalize_text(question):

                cat["blank_questions"] += 1
                continue

            cat["eligible_questions"] += 1

            if prod is not None:
                prod["eligible_questions"] += 1

            topics = classify_question(question)

            metadata = " ".join(
                str(value)
                for value in metadata_fields
                if value and normalize_text(value)
            )

            if not topics:

                cat["unclassified_questions"] += 1

                collect_review(
                    category,
                    "Unclassified",
                    "No topic assigned",
                    question_id,
                    question,
                    metadata
                )

                continue

            cat["classified_questions"] += 1

            if prod is not None:
                prod["classified_questions"] += 1

            if len(topics) > 1:
                cat["multi_topic_questions"] += 1

            question_gap = False
            question_no_metadata = False

            for topic in topics:

                stats = topic_stats[(category, topic)]

                stats["question_count"] += 1

                status = metadata_status(
                    topic, metadata
                )

                if status == "No topic keyword match":

                    stats["no_keyword_match"] += 1
                    question_gap = True

                elif status == "No metadata":

                    stats["no_metadata"] += 1
                    question_no_metadata = True

                else:

                    stats["keyword_present"] += 1

                collect_review(
                    category,
                    topic,
                    status,
                    question_id,
                    question,
                    metadata
                )

            if question_gap:

                cat["gap_candidate_questions"] += 1

                if prod is not None:
                    prod["gap_candidate_questions"] += 1

            if question_no_metadata:

                cat["no_metadata_questions"] += 1

                if prod is not None:
                    prod["no_metadata_questions"] += 1

            if processed % 50000 == 0:

                print(
                    f"Processed: {processed:,}/{expected:,}",
                    flush=True
                )

assert processed == expected

category_columns = [
    "category",
    "total_records",
    "blank_questions",
    "eligible_questions",
    "classified_questions",
    "unclassified_questions",
    "multi_topic_questions",
    "gap_candidate_questions",
    "no_metadata_questions",
    "classification_rate_pct"
]

category_rows = []

for category, stats in sorted(category_stats.items()):

    assert (
        stats["eligible_questions"]
        + stats["blank_questions"]
        == stats["total_records"]
    )

    assert (
        stats["classified_questions"]
        + stats["unclassified_questions"]
        == stats["eligible_questions"]
    )

    assert (
        stats["gap_candidate_questions"]
        + stats["no_metadata_questions"]
        <= stats["classified_questions"]
    )

    row = {
        "category": category,
        **{
            key: stats[key]
            for key in category_columns[1:-1]
        }
    }

    row["classification_rate_pct"] = round(
        100 * stats["classified_questions"]
        / max(stats["eligible_questions"], 1),
        4
    )

    category_rows.append(row)


topic_columns = [
    "category",
    "topic",
    "question_count",
    "question_share_pct",
    "keyword_present",
    "no_keyword_match",
    "no_metadata",
    "no_keyword_match_pct"
]

topic_rows = []

for category in sorted(category_stats):

    for topic in RULES:

        stats = topic_stats[(category, topic)]

        total = stats["question_count"]

        assert total == (
            stats["keyword_present"]
            + stats["no_keyword_match"]
            + stats["no_metadata"]
        )

        eligible = category_stats[
            category
        ]["eligible_questions"]

        metadata_available = (
            total - stats["no_metadata"]
        )

        topic_rows.append({
            "category": category,
            "topic": topic,
            "question_count": total,
            "question_share_pct":
                round(100 * total / max(eligible, 1), 4),
            "keyword_present":
                stats["keyword_present"],
            "no_keyword_match":
                stats["no_keyword_match"],
            "no_metadata":
                stats["no_metadata"],
            "no_keyword_match_pct":
                round(
                    100 * stats["no_keyword_match"]
                    / metadata_available, 4
                ) if metadata_available else None
        })


product_columns = [
    "product_key",
    "eligible_questions",
    "classified_questions",
    "gap_candidate_questions",
    "no_metadata_questions"
]

product_rows = [
    {
        "product_key": key,
        **{
            field: stats[field]
            for field in product_columns[1:]
        }
    }
    for key, stats in sorted(product_stats.items())
]

review_rows = [
    row
    for key in sorted(review_samples)
    for row in review_samples[key]
]

write_csv(
    "nlp_category_summary.csv",
    category_rows,
    category_columns
)

write_csv(
    "topic_metrics.csv",
    topic_rows,
    topic_columns
)

write_csv(
    "product_gap_metrics.csv",
    product_rows,
    product_columns
)

write_csv(
    "manual_review_sample.csv",
    review_rows,
    [
        "category",
        "topic",
        "screening_status",
        "question_id",
        "question_text",
        "metadata_text",
        "topic_correct",
        "metadata_assessment_correct",
        "review_notes"
    ]
)

summary = {
    "processed_records": processed,
    "eligible_questions": sum(
        row["eligible_questions"]
        for row in category_rows
    ),
    "classified_questions": sum(
        row["classified_questions"]
        for row in category_rows
    ),
    "unclassified_questions": sum(
        row["unclassified_questions"]
        for row in category_rows
    ),
    "gap_candidate_questions": sum(
        row["gap_candidate_questions"]
        for row in category_rows
    ),
    "no_metadata_questions": sum(
        row["no_metadata_questions"]
        for row in category_rows
    ),
    "manual_review_records": len(review_rows),
    "manual_review_status": "Pending"
}

(OUTPUT / "nlp_summary.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\n========== NLP SUMMARY ==========")

for key, value in summary.items():
    print(f"{key:32}: {value}")

print("\nFULL DATASET NLP: PASS")
