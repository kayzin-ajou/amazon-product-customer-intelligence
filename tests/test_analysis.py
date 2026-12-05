from pathlib import Path
import json
import pandas as pd

from scripts.topic_rules import (
    classify_question,
    metadata_status
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports/private/analytics"


def test_connectivity_classification():

    assert "Connectivity" in classify_question(
        "Does this keyboard support Bluetooth?"
    )


def test_multiple_topics():

    topics = classify_question(
        "Does the battery support USB charging?"
    )

    assert "Connectivity" in topics
    assert "Power & Battery" in topics


def test_unclassified_question():

    assert classify_question(
        "Is it red?"
    ) == []


def test_metadata_keyword_present():

    assert metadata_status(
        "Connectivity",
        "Bluetooth wireless connection"
    ) == "Topic keyword present"


def test_metadata_keyword_missing():

    assert metadata_status(
        "Connectivity",
        "Compact ergonomic keyboard"
    ) == "No topic keyword match"


def test_empty_metadata():

    assert metadata_status(
        "Connectivity", " "
    ) == "No metadata"


def test_full_dataset_reconciliation():

    summary = json.loads(
        (DATA / "nlp_summary.json").read_text()
    )

    source = json.loads(
        (
            ROOT /
            "reports/private/corrected_dataset_summary.json"
        ).read_text()
    )

    assert summary["processed_records"] == source["records"]

    assert summary["eligible_questions"] == (
        summary["classified_questions"]
        + summary["unclassified_questions"]
    )


def test_topic_reconciliation():

    data = pd.read_csv(
        DATA / "topic_metrics.csv"
    )

    assert len(data) == 35

    assert (
        data["question_count"]
        == data["keyword_present"]
        + data["no_keyword_match"]
        + data["no_metadata"]
    ).all()

    assert data["question_share_pct"].between(
        0, 100
    ).all()


def test_statistical_results():

    data = pd.read_csv(
        DATA / "statistical_tests.csv"
    )

    assert data["p_value"].between(0, 1).all()

    assert data["adjusted_p_value"].between(
        0, 1
    ).all()

    assert (
        data["adjusted_p_value"] + 1e-12
        >= data["p_value"]
    ).all()


def test_review_capacity():

    data = pd.read_csv(
        DATA / "review_capacity_scenarios.csv"
    )

    assert (
        data["products_selected"]
        <= data["review_capacity"]
    ).all()

    assert data["candidate_coverage_pct"].between(
        0, 100
    ).all()

    assert data[
        "candidate_questions_covered"
    ].is_monotonic_increasing
