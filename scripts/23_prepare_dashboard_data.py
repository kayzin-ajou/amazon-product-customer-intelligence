from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports/private/analytics"
OUTPUT = ROOT / "dashboard/data"

OUTPUT.mkdir(parents=True, exist_ok=True)

files = {
    "category_metrics.csv": [
        "category",
        "questions",
        "products",
        "valid_answers",
        "answered_questions",
        "linked_questions",
        "questions_per_product",
        "answers_per_question",
        "answer_availability_pct",
        "description_completeness_pct",
        "bullet_point_completeness_pct",
        "brand_completeness_pct",
        "question_share_pct"
    ],

    "product_concentration.csv": [
        "category",
        "products",
        "linked_questions",
        "top_10pct_question_share",
        "top_20pct_question_share",
        "product_share_to_reach_80pct",
        "median_questions_per_product"
    ],

    "metadata_analysis.csv": [
        "category",
        "metadata_group",
        "products",
        "questions",
        "avg_questions_per_product",
        "median_questions_per_product",
        "product_share_pct"
    ],

    "nlp_category_summary.csv": [
        "category",
        "eligible_questions",
        "classified_questions",
        "unclassified_questions",
        "gap_candidate_questions",
        "classification_rate_pct"
    ],

    "topic_metrics.csv": [
        "category",
        "topic",
        "question_count",
        "question_share_pct",
        "keyword_present",
        "no_keyword_match",
        "no_metadata",
        "no_keyword_match_pct"
    ],

    "review_capacity_scenarios.csv": [
        "review_capacity",
        "products_selected",
        "candidate_questions_covered",
        "eligible_queue_candidate_questions",
        "candidate_coverage_pct"
    ]
}

manifest = []

for filename, columns in files.items():

    frame = pd.read_csv(
        DATA / filename,
        usecols=columns
    )[columns]

    if "category" in frame.columns:

        frame["category"] = (
            frame["category"]
            .str.replace("_", " ", regex=False)
            .str.title()
        )

    # Convert percentage points to decimal ratios for Tableau.
    for column in frame.columns:

        if (
            column.endswith("_pct")
            or column in {
                "top_10pct_question_share",
                "top_20pct_question_share"
            }
        ):

            assert frame[column].dropna().between(0, 100).all()

            frame[column] = frame[column] / 100

    target = OUTPUT / filename

    frame.to_csv(target, index=False)

    manifest.append({
        "file": filename,
        "rows": len(frame),
        "bytes": target.stat().st_size,
        "columns": list(frame.columns),
        "distribution_status": "Pending review"
    })

    print(
        f"PASS | {filename:35} "
        f"{len(frame):,} rows"
    )

(OUTPUT / "manifest.json").write_text(
    json.dumps(manifest, indent=2),
    encoding="utf-8"
)

print("\nDashboard data files:", len(files))

print(
    "Total CSV size:",
    round(sum(row["bytes"] for row in manifest) / 1024, 2),
    "KiB"
)

print("DASHBOARD DATA PREPARATION: PASS")
