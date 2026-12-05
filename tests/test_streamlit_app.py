from pathlib import Path
from io import BytesIO

import pandas as pd
import pytest

from streamlit.testing.v1 import AppTest

from app.analytics import (
    load_data,
    filter_category,
    overview_metrics,
    topic_summary,
    review_scenario,
    csv_bytes
)

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app/streamlit_app.py"


@pytest.fixture(scope="module")
def data():
    return load_data()


def run_app():
    return AppTest.from_file(
        str(APP),
        default_timeout=30
    ).run()


def test_data_loading(data):

    assert len(data) == 6
    assert len(data["category"]) == 5
    assert len(data["topics"]) == 35


def test_overview_kpi(data):

    metrics = overview_metrics(
        data["category"]
    )

    assert metrics["questions"] == 708088

    assert metrics["categories"] == 5

    assert metrics["products"] > 0

    assert 0 <= metrics["answer_availability"] <= 1


def test_category_filter(data):

    frame = filter_category(
        data["category"], "Keyboards"
    )

    assert len(frame) == 1

    metrics = overview_metrics(frame)

    assert metrics["questions"] == 67477

    assert metrics["categories"] == 1


def test_topic_metrics(data):

    frame = topic_summary(
        data["topics"],
        data["nlp"]
    )

    assert len(frame) == 7

    assert frame["topic_share"].between(
        0, 1
    ).all()

    assert frame[
        "mismatch_rate"
    ].dropna().between(0, 1).all()


def test_scenario_calculation(data):

    result = review_scenario(
        data["scenarios"], 100
    )

    denominator = result[
        "eligible_queue_candidate_questions"
    ]

    expected = (
        result["candidate_questions_covered"]
        / denominator
        if denominator else 0
    )

    assert result["products_selected"] <= 100

    assert result[
        "candidate_coverage_pct"
    ] == pytest.approx(expected)


def test_invalid_scenario(data):

    with pytest.raises(ValueError):

        review_scenario(
            data["scenarios"], 999999
        )


def test_csv_export(data):

    exported = csv_bytes(
        data["category"]
    )

    actual = pd.read_csv(
        BytesIO(exported)
    )

    pd.testing.assert_frame_equal(
        actual,
        data["category"]
    )


def test_application_loading():

    at = run_app()

    assert not at.exception

    assert at.title[0].value == (
        "Amazon Product & Customer Intelligence"
    )

    assert at.metric[0].value == "708,088"


@pytest.mark.parametrize(
    "page,title",
    [
        (
            "Overview",
            "Amazon Product & Customer Intelligence"
        ),
        (
            "Product Intelligence",
            "Product Intelligence"
        ),
        (
            "Customer Questions",
            "Customer Question Intelligence"
        ),
        (
            "Content Screening",
            "Product Content Screening"
        ),
        (
            "Review Planner",
            "Content Review Planner"
        ),
        (
            "Methodology",
            "Methodology"
        )
    ]
)
def test_navigation(page, title):

    at = run_app()

    at.sidebar.radio[0].set_value(
        page
    ).run()

    assert not at.exception

    assert at.title[0].value == title


def test_application_category_filter():

    at = run_app()

    at.selectbox[0].set_value(
        "Keyboards"
    ).run()

    assert not at.exception

    assert at.metric[0].value == "67,477"


def test_application_review_planner(data):

    at = run_app()

    at.sidebar.radio[0].set_value(
        "Review Planner"
    ).run()

    at.select_slider[0].set_value(
        250
    ).run()

    assert not at.exception

    expected = review_scenario(
        data["scenarios"], 250
    )

    metrics = {
        metric.label: metric.value
        for metric in at.metric
    }

    assert metrics["Products Selected"] == (
        f"{int(expected['products_selected']):,}"
    )

    assert metrics["Candidate Coverage"] == (
        f"{expected['candidate_coverage_pct']:.2%}"
    )


def test_missing_file_loader(tmp_path):

    with pytest.raises(FileNotFoundError):

        load_data(tmp_path)


def test_missing_file_application(
    tmp_path, monkeypatch
):

    monkeypatch.setenv(
        "AMAZON_DATA_DIR",
        str(tmp_path)
    )

    at = run_app()

    assert not at.exception

    assert len(at.error) == 1

    assert "Unable to load analytical data" in (
        at.error[0].value
    )
