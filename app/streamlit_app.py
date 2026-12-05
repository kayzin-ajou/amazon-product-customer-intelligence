import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics import (
    DATA_DIR,
    load_data,
    filter_category,
    overview_metrics,
    topic_summary,
    review_scenario,
    csv_bytes,
    ratio
)

PRIMARY = "#E88700"
NAVY = "#232F3E"
GRAY = "#AAB5C0"

st.set_page_config(
    page_title="Amazon Product Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)

PAGES = [
    "Overview",
    "Product Intelligence",
    "Customer Questions",
    "Content Screening",
    "Review Planner",
    "Methodology"
]

st.sidebar.title("Amazon Analytics")

page = st.sidebar.radio(
    "Navigation",
    PAGES,
    key="navigation"
)

category_slot = st.sidebar.empty()

st.sidebar.divider()

st.sidebar.markdown("**Dataset**")
st.sidebar.markdown("Amazon-PQA")

st.sidebar.markdown("**Period**")
st.sidebar.markdown("Released in 2021")
st.sidebar.caption("Observation period unverified")

st.sidebar.divider()

tableau_url = os.getenv("TABLEAU_URL", "https://public.tableau.com/app/profile/kay.zin1529/viz/amazon_product_customer_intelligence/CustomerNeedsReviewStrategy")
github_url = os.getenv("GITHUB_URL", "https://github.com/kayzin-ajou/amazon-product-customer-intelligence")

if tableau_url:
    st.sidebar.markdown(
        f"[Tableau Dashboard]({tableau_url})"
    )
else:
    st.sidebar.caption("Tableau Dashboard — Pending")

if github_url:
    st.sidebar.markdown(
        f"[GitHub Repository]({github_url})"
    )
else:
    st.sidebar.caption("GitHub Repository — Pending")


@st.cache_data(show_spinner=False)
def cached_data(path):
    return load_data(Path(path))


try:
    data = cached_data(
        os.getenv("AMAZON_DATA_DIR", str(DATA_DIR))
    )

except (FileNotFoundError, ValueError) as error:

    st.error(f"Unable to load analytical data: {error}")

    st.info(
        "Run scripts/23_prepare_dashboard_data.py "
        "to regenerate the required aggregate files."
    )

    st.stop()


categories = [
    "All categories",
    *sorted(data["category"]["category"].unique())
]


def select_category():

    return category_slot.selectbox(
        "Category",
        categories,
        key="category_filter"
    )


def chart(fig, percentage=False, height=400):

    fig.update_layout(
        template="plotly_white",
        font=dict(
            family="Arial",
            size=13,
            color=NAVY
        ),
        height=height,
        margin=dict(l=20, r=20, t=55, b=20),
        legend_title_text="",
        hoverlabel=dict(bgcolor="white")
    )

    if percentage:
        fig.update_yaxes(tickformat=".0%")

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def display_table(frame):

    formatted = frame.copy()

    for name in formatted.columns:

        if (
            name.endswith("_pct")
            or name.endswith("_rate")
            or name in {
                "topic_share",
                "top_10pct_question_share",
                "top_20pct_question_share"
            }
        ):

            formatted[name] = formatted[name].map(
                lambda value:
                f"{value:.2%}" if pd.notna(value)
                else "N/A"
            )

    formatted.columns = [
        name.replace("_", " ").title()
        for name in formatted.columns
    ]

    st.dataframe(
        formatted,
        hide_index=True,
        use_container_width=True
    )


def download(frame, filename):

    st.download_button(
        "Download CSV",
        data=csv_bytes(frame),
        file_name=filename,
        mime="text/csv",
        key=f"download_{filename}"
    )


# OVERVIEW

if page == "Overview":

    st.title("Amazon Product & Customer Intelligence")
    st.caption("Product & Customer Overview")

    category = select_category()

    frame = filter_category(
        data["category"], category
    )

    metrics = overview_metrics(frame)

    a, b, c, d = st.columns(4)

    a.metric(
        "Question Records",
        f"{metrics['questions']:,}"
    )

    b.metric(
        "Category-Product Records",
        f"{metrics['products']:,}"
    )

    c.metric(
        "Valid Answer Entries",
        f"{metrics['answers']:,}"
    )

    d.metric(
        "Categories",
        f"{metrics['categories']:,}"
    )

    a, b, c = st.columns(3)

    a.metric(
        "Answer Availability",
        f"{metrics['answer_availability']:.2%}"
    )

    b.metric(
        "Questions per Product",
        f"{metrics['questions_per_product']:.2f}"
    )

    c.metric(
        "Answers per Question",
        f"{metrics['answers_per_question']:.2f}"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            frame.sort_values(
                "questions", ascending=False
            ),
            x="category",
            y="questions",
            title="Question Volume by Category",
            labels={
                "category": "",
                "questions": "Question Records"
            },
            color_discrete_sequence=[PRIMARY]
        )

        chart(fig)

    with right:

        fig = px.bar(
            frame,
            x="category",
            y="questions_per_product",
            title="Questions per Product",
            labels={
                "category": "",
                "questions_per_product":
                    "Average Questions"
            },
            color_discrete_sequence=[NAVY]
        )

        chart(fig)

    st.subheader("Category Metrics")

    display_table(frame)
    download(frame, "category_metrics.csv")

    st.caption(
        "Question counts describe recorded information "
        "needs, not sales or market demand."
    )


# PRODUCT INTELLIGENCE

elif page == "Product Intelligence":

    st.title("Product Intelligence")

    category = select_category()

    frame = filter_category(
        data["category"], category
    )

    concentration = filter_category(
        data["concentration"], category
    )

    metadata = filter_category(
        data["metadata"], category
    )

    fields = {
        "brand_completeness_pct": "Brand",
        "description_completeness_pct": "Description",
        "bullet_point_completeness_pct": "Bullet Points"
    }

    availability = frame.melt(
        id_vars="category",
        value_vars=list(fields),
        var_name="field",
        value_name="availability"
    )

    availability["field"] = (
        availability["field"].map(fields)
    )

    fig = px.bar(
        availability,
        x="category",
        y="availability",
        color="field",
        barmode="group",
        title="Product Metadata Availability",
        labels={
            "category": "",
            "availability": "Product Records",
            "field": "Metadata Field"
        },
        color_discrete_sequence=[
            PRIMARY, NAVY, GRAY
        ]
    )

    chart(fig, percentage=True)

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            concentration,
            x="category",
            y="top_10pct_question_share",
            title="Question Share of Top 10% of Products",
            labels={
                "category": "",
                "top_10pct_question_share":
                    "Share of Linked Questions"
            },
            color_discrete_sequence=[PRIMARY]
        )

        chart(fig, percentage=True)

    with right:

        fig = px.bar(
            metadata,
            x="category",
            y="median_questions_per_product",
            color="metadata_group",
            barmode="group",
            title="Question Volume by Metadata Group",
            labels={
                "category": "",
                "median_questions_per_product":
                    "Median Questions",
                "metadata_group": "Metadata Group"
            },
            color_discrete_sequence=[
                PRIMARY, NAVY, GRAY, "#D6DEE5"
            ]
        )

        chart(fig)

    st.subheader("Product Concentration")

    display_table(concentration)

    download(
        concentration,
        "product_concentration.csv"
    )

    st.caption(
        "Missing fields in the research dataset do not "
        "establish missing information on live product pages."
    )


# CUSTOMER QUESTIONS

elif page == "Customer Questions":

    st.title("Customer Question Intelligence")

    category = select_category()

    nlp = filter_category(
        data["nlp"], category
    )

    topics = filter_category(
        data["topics"], category
    )

    summary = topic_summary(topics, nlp)

    eligible = int(
        nlp["eligible_questions"].sum()
    )

    classified = int(
        nlp["classified_questions"].sum()
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Eligible Questions",
        f"{eligible:,}"
    )

    b.metric(
        "Classified Questions",
        f"{classified:,}"
    )

    c.metric(
        "Unclassified Questions",
        f"{eligible - classified:,}"
    )

    d.metric(
        "Classification Coverage",
        f"{ratio(classified, eligible):.2%}"
    )

    fig = px.bar(
        summary.sort_values("question_count"),
        x="question_count",
        y="topic",
        orientation="h",
        title="Customer Information Needs",
        labels={
            "question_count": "Question-Topic Matches",
            "topic": ""
        },
        color_discrete_sequence=[PRIMARY]
    )

    chart(fig, height=440)

    pivot = topics.pivot(
        index="topic",
        columns="category",
        values="question_share_pct"
    )

    fig = px.imshow(
        pivot,
        color_continuous_scale="Oranges",
        text_auto=".1%",
        aspect="auto",
        title="Question Topics by Category",
        labels={"color": "Topic Share"}
    )

    fig.update_layout(
        coloraxis_colorbar=dict(
            tickformat=".0%"
        )
    )

    chart(fig, height=420)

    st.subheader("Topic Metrics")

    display_table(summary)
    download(summary, "topic_summary.csv")

    st.caption(
        "Multi-label rules allow one question to belong "
        "to multiple topics. Topic shares may exceed 100% "
        "when summed."
    )


# CONTENT SCREENING

elif page == "Content Screening":

    st.title("Product Content Screening")

    category = select_category()

    topics = filter_category(
        data["topics"], category
    )

    nlp = filter_category(
        data["nlp"], category
    )

    summary = topic_summary(topics, nlp)

    a, b, c = st.columns(3)

    a.metric(
        "Screening Candidate Questions",
        f"{int(nlp['gap_candidate_questions'].sum()):,}"
    )

    b.metric(
        "Keyword-Mismatch Matches",
        f"{int(summary['no_keyword_match'].sum()):,}"
    )

    c.metric(
        "No-Metadata Matches",
        f"{int(summary['no_metadata'].sum()):,}"
    )

    status_fields = {
        "keyword_present": "Keyword Present",
        "no_keyword_match": "No Keyword Match",
        "no_metadata": "No Metadata"
    }

    long = summary.melt(
        id_vars="topic",
        value_vars=list(status_fields),
        var_name="status",
        value_name="matches"
    )

    long["status"] = long["status"].map(
        status_fields
    )

    fig = px.bar(
        long,
        x="matches",
        y="topic",
        color="status",
        orientation="h",
        barmode="stack",
        title="Metadata Topic Screening",
        labels={
            "matches": "Question-Topic Matches",
            "topic": "",
            "status": ""
        },
        color_discrete_map={
            "Keyword Present": NAVY,
            "No Keyword Match": PRIMARY,
            "No Metadata": GRAY
        }
    )

    chart(fig, height=440)

    st.subheader("Screening Results")

    display_table(summary)

    download(
        summary,
        "content_screening.csv"
    )

    st.info(
        "A keyword mismatch is a review indicator, "
        "not a confirmed product information defect. "
        "Human assessment is required."
    )


# REVIEW PLANNER

elif page == "Review Planner":

    st.title("Content Review Planner")

    st.caption(
        "Review capacity scenarios across all five "
        "selected categories."
    )

    scenarios = data["scenarios"].sort_values(
        "review_capacity"
    ).copy()

    scenarios["candidate_coverage_pct"] = (
        scenarios["candidate_questions_covered"]
        .div(
            scenarios[
                "eligible_queue_candidate_questions"
            ].replace(0, float("nan"))
        )
        .fillna(0)
    )

    capacities = (
        scenarios["review_capacity"]
        .astype(int)
        .tolist()
    )

    capacity = st.select_slider(
        "Maximum Products to Review",
        options=capacities,
        value=100 if 100 in capacities else capacities[0],
        key="review_capacity"
    )

    result = review_scenario(
        scenarios, capacity
    )

    a, b, c = st.columns(3)

    a.metric(
        "Products Selected",
        f"{int(result['products_selected']):,}"
    )

    b.metric(
        "Candidate Questions Covered",
        f"{int(result['candidate_questions_covered']):,}"
    )

    c.metric(
        "Candidate Coverage",
        f"{result['candidate_coverage_pct']:.2%}"
    )

    fig = px.line(
        scenarios,
        x="review_capacity",
        y="candidate_coverage_pct",
        markers=True,
        title="Coverage by Review Capacity",
        labels={
            "review_capacity": "Maximum Products Reviewed",
            "candidate_coverage_pct": "Candidate Coverage"
        },
        color_discrete_sequence=[PRIMARY]
    )

    fig.add_vline(
        x=capacity,
        line_dash="dash",
        line_color=NAVY
    )

    fig.update_yaxes(
        range=[0, 1.05]
    )

    chart(fig, percentage=True)

    st.subheader("Review Scenarios")

    display_table(scenarios)

    download(
        scenarios,
        "review_capacity_scenarios.csv"
    )

    st.caption(
        "Coverage uses historical screening candidates "
        "within the eligible queue as its denominator. "
        "The planner does not estimate future sales, "
        "question reduction or financial return."
    )


# METHODOLOGY

elif page == "Methodology":

    st.title("Methodology")

    st.markdown("""
### Dataset

Amazon Product Questions and Answers (Amazon-PQA).

Five selected electronics categories: Headsets, Keyboards,
Monitors, Routers and Traditional Laptops.

The dataset was released in 2021.
The observation period has not been established.

### Analytical Workflow

1. Streaming JSON extraction and validation
2. Compressed Parquet storage
3. DuckDB dimensional data modeling
4. Advanced SQL and business KPI analysis
5. Python exploratory and statistical analysis
6. TF-IDF keyword extraction
7. Multi-label rule-based topic classification
8. Product metadata screening
9. Content review prioritization

### Statistical Analysis

Kruskal-Wallis and Mann-Whitney U tests,
Cliff's delta, bootstrap confidence intervals,
and Holm multiple-testing correction.

Statistical associations do not establish causality.

### Data Definitions

- Category-product records represent distinct
  category and ASIN combinations.
- Valid answer entries contain nonblank text.
- Topic coverage measures assignment by rules,
  not classification accuracy.
- Screening candidates represent lexical mismatches,
  not verified catalog defects.

### Limitations

- No sales, revenue, impressions or conversion data.
- Selected categories do not represent the full catalog.
- Historical research data is not current performance data.
- Answer presence does not establish answer correctness.
- Human review is required for screening decisions.
- Review coverage does not establish future business impact.

### Data Source and References

[Amazon-PQA — AWS Open Data Registry]
(https://registry.opendata.aws/amazon-pqa/)

[Source Documentation]
(https://amazon-pqa.s3.amazonaws.com/readme.txt)

[CDLA Permissive 1.0]
(https://cdla.dev/permissive-1-0/)

[Rozen et al. (2021) — Research Paper]
(https://aclanthology.org/2021.naacl-main.23/)

Independent portfolio analysis.
Not affiliated with or endorsed by Amazon.
""")


st.divider()

st.caption(
    "Amazon Product & Customer Intelligence Analytics | "
    "Independent Portfolio Project"
)
