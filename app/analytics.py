from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "dashboard/data"

FILES = {
    "category": "category_metrics.csv",
    "concentration": "product_concentration.csv",
    "metadata": "metadata_analysis.csv",
    "nlp": "nlp_category_summary.csv",
    "topics": "topic_metrics.csv",
    "scenarios": "review_capacity_scenarios.csv"
}

COLUMNS = {
    "category": {
        "category", "questions", "products",
        "valid_answers", "answered_questions",
        "linked_questions", "questions_per_product",
        "answers_per_question",
        "answer_availability_pct",
        "description_completeness_pct",
        "bullet_point_completeness_pct",
        "brand_completeness_pct",
        "question_share_pct"
    },
    "concentration": {
        "category", "products", "linked_questions",
        "top_10pct_question_share",
        "top_20pct_question_share",
        "product_share_to_reach_80pct",
        "median_questions_per_product"
    },
    "metadata": {
        "category", "metadata_group", "products",
        "questions", "avg_questions_per_product",
        "median_questions_per_product", "product_share_pct"
    },
    "nlp": {
        "category", "eligible_questions",
        "classified_questions", "unclassified_questions",
        "gap_candidate_questions", "classification_rate_pct"
    },
    "topics": {
        "category", "topic", "question_count",
        "question_share_pct", "keyword_present",
        "no_keyword_match", "no_metadata",
        "no_keyword_match_pct"
    },
    "scenarios": {
        "review_capacity", "products_selected",
        "candidate_questions_covered",
        "eligible_queue_candidate_questions",
        "candidate_coverage_pct"
    }
}


def ratio(numerator, denominator):
    return float(numerator / denominator) if denominator else 0.0


def load_data(data_dir=DATA_DIR):

    data_dir = Path(data_dir)

    data = {}

    for key, filename in FILES.items():

        path = data_dir / filename

        if not path.is_file():
            raise FileNotFoundError(filename)

        frame = pd.read_csv(path)

        if frame.empty:
            raise ValueError(f"Empty data: {filename}")

        if set(frame.columns) != COLUMNS[key]:
            raise ValueError(f"Unexpected schema: {filename}")

        percentage_columns = [
            col for col in frame.columns
            if col.endswith("_pct")
            or col in {
                "top_10pct_question_share",
                "top_20pct_question_share"
            }
        ]

        for column in percentage_columns:

            if not frame[column].dropna().between(0, 1).all():
                raise ValueError(
                    f"Invalid percentage: {column}"
                )

        data[key] = frame

    categories = set(data["category"]["category"])

    for key in ["category", "concentration", "nlp"]:

        if data[key]["category"].duplicated().any():
            raise ValueError(f"Duplicate category: {key}")

    for key in ["concentration", "metadata", "nlp", "topics"]:

        if set(data[key]["category"]) != categories:
            raise ValueError(f"Category mismatch: {key}")

    if not (
        data["nlp"]["eligible_questions"]
        == data["nlp"]["classified_questions"]
        + data["nlp"]["unclassified_questions"]
    ).all():
        raise ValueError("NLP reconciliation failed")

    if not (
        data["topics"]["question_count"]
        == data["topics"]["keyword_present"]
        + data["topics"]["no_keyword_match"]
        + data["topics"]["no_metadata"]
    ).all():
        raise ValueError("Topic reconciliation failed")

    return data


def filter_category(frame, category):

    if category == "All categories":
        return frame.copy()

    return frame.loc[
        frame["category"] == category
    ].copy()


def overview_metrics(frame):

    questions = int(frame["questions"].sum())
    products = int(frame["products"].sum())
    answers = int(frame["valid_answers"].sum())
    answered = int(frame["answered_questions"].sum())
    linked = int(frame["linked_questions"].sum())

    return {
        "questions": questions,
        "products": products,
        "answers": answers,
        "categories": frame["category"].nunique(),
        "answer_availability": ratio(answered, questions),
        "answers_per_question": ratio(answers, questions),
        "questions_per_product": ratio(linked, products)
    }


def topic_summary(topics, nlp):

    result = topics.groupby(
        "topic", as_index=False
    )[[
        "question_count",
        "keyword_present",
        "no_keyword_match",
        "no_metadata"
    ]].sum()

    eligible = int(nlp["eligible_questions"].sum())

    result["topic_share"] = (
        result["question_count"] / eligible
        if eligible else 0
    )

    denominator = (
        result["question_count"] - result["no_metadata"]
    )

    result["mismatch_rate"] = (
        result["no_keyword_match"]
        .div(denominator.where(denominator > 0))
    )

    return result.sort_values(
        "question_count", ascending=False
    ).reset_index(drop=True)


def review_scenario(frame, capacity):

    selected = frame.loc[
        frame["review_capacity"] == capacity
    ]

    if len(selected) != 1:
        raise ValueError("Unsupported review capacity")

    row = selected.iloc[0].to_dict()

    row["candidate_coverage_pct"] = ratio(
        row["candidate_questions_covered"],
        row["eligible_queue_candidate_questions"]
    )

    return row


def csv_bytes(frame):
    return frame.to_csv(index=False).encode("utf-8")
