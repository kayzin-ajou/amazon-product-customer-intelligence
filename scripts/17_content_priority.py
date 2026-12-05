from db_utils import ROOT
import pandas as pd
import numpy as np

DATA = ROOT / "reports/private/analytics"

MIN_CLASSIFIED_QUESTIONS = 10

products = pd.read_csv(
    DATA / "product_metrics.csv",
    usecols=[
        "product_key",
        "asin_id",
        "category",
        "brand_normalized",
        "questions",
        "has_description",
        "has_bullet_points"
    ]
)

gaps = pd.read_csv(
    DATA / "product_gap_metrics.csv"
)

data = products.merge(
    gaps,
    on="product_key",
    how="left",
    validate="one_to_one"
)

count_columns = [
    "eligible_questions",
    "classified_questions",
    "gap_candidate_questions",
    "no_metadata_questions"
]

data[count_columns] = (
    data[count_columns]
    .fillna(0)
    .astype("int64")
)

assert (
    data["eligible_questions"]
    <= data["questions"]
).all()

assert (
    data["classified_questions"]
    <= data["eligible_questions"]
).all()

assert (
    data["gap_candidate_questions"]
    + data["no_metadata_questions"]
    <= data["classified_questions"]
).all()

data["gap_candidate_rate_pct"] = (
    100 * data["gap_candidate_questions"]
    / data["classified_questions"].replace(0, np.nan)
)

data["eligible_for_review"] = (
    data["classified_questions"]
    >= MIN_CLASSIFIED_QUESTIONS
) & (
    data["gap_candidate_questions"] > 0
)

queue = data.loc[
    data["eligible_for_review"]
].copy()

queue = queue.sort_values(
    [
        "gap_candidate_questions",
        "gap_candidate_rate_pct",
        "classified_questions",
        "product_key"
    ],
    ascending=[False, False, False, True]
)

queue["review_rank"] = range(
    1, len(queue) + 1
)

queue["category_review_rank"] = (
    queue.groupby("category")
    .cumcount() + 1
)

queue.to_csv(
    DATA / "content_review_queue.csv",
    index=False
)

scenarios = []

for capacity in [50, 100, 250, 500, 1000]:

    selected = queue.head(capacity)

    total_candidates = int(
        queue["gap_candidate_questions"].sum()
    )

    captured = int(
        selected["gap_candidate_questions"].sum()
    )

    scenarios.append({
        "review_capacity": capacity,
        "products_selected": len(selected),
        "candidate_questions_covered": captured,
        "eligible_queue_candidate_questions":
            total_candidates,
        "candidate_coverage_pct":
            round(
                100 * captured / total_candidates, 2
            ) if total_candidates else 0
    })

scenario_data = pd.DataFrame(scenarios)

scenario_data.to_csv(
    DATA / "review_capacity_scenarios.csv",
    index=False
)

print("Total modeled products:", len(products))
print("Eligible review products:", len(queue))

print("\n========== REVIEW CAPACITY SCENARIOS ==========")
print(scenario_data.to_string(index=False))

assert (
    scenario_data["candidate_questions_covered"]
    .diff().dropna() >= 0
).all()

print("\nCONTENT PRIORITY ANALYSIS: PASS")
