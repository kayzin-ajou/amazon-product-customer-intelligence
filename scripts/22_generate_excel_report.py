from pathlib import Path
import json
import math
import numbers
import zipfile

import pandas as pd
import xlsxwriter
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "reports/private"
DATA = PRIVATE / "analytics"

OUTPUT = ROOT / "reports/amazon_business_report.xlsx"
TEMP = ROOT / "reports/amazon_business_report.tmp.xlsx"

source = json.loads(
    (PRIVATE / "corrected_dataset_summary.json").read_text()
)

model = json.loads(
    (PRIVATE / "data_model_summary.json").read_text()
)

nlp = json.loads(
    (DATA / "nlp_summary.json").read_text()
)

review_path = DATA / "manual_review_results.csv"

review_count = (
    len(pd.read_csv(review_path))
    if review_path.exists()
    else 0
)

def read_csv(path):
    return pd.read_csv(
        path,
        dtype={
            "asin_id": str,
            "brand_normalized": str
        },
        keep_default_na=False,
        na_values=[""]
    )

category = read_csv(DATA / "category_metrics.csv")
topics = read_csv(DATA / "topic_metrics.csv")
queue = read_csv(DATA / "content_review_queue.csv")

assert category["questions"].sum() == source["records"]

assert category["products"].sum() == model["dim_product"]

assert category["valid_answers"].sum() == source[
    "valid_answer_entries"
]

assert nlp["processed_records"] == source["records"]

summary = pd.DataFrame([
    ["Question Records", source["records"],
     "Source question records"],

    ["Unique Questions", source["questions"],
     "Distinct question identifiers"],

    ["Unique Products", source["products"],
     "Distinct ASINs across categories"],

    ["Category-Product Records", model["dim_product"],
     "Distinct category and ASIN combinations"],

    ["Normalized Brand Labels",
     source["normalized_brand_labels"],
     "Distinct normalized source brand labels"],

    ["Categories", source["categories"],
     "Selected electronics categories"],

    ["Answer Objects", source["answer_objects"],
     "Nested answer objects"],

    ["Valid Answer Entries", source["valid_answer_entries"],
     "Nonblank answer entries"],

    ["Answered Questions", source["answered_questions"],
     "Questions containing a nonblank answer"],

    ["Classified Questions", nlp["classified_questions"],
     "At least one assigned topic"],

    ["Unclassified Questions", nlp["unclassified_questions"],
     "Eligible questions without a topic assignment"],

    ["Screening Candidate Questions",
     nlp["gap_candidate_questions"],
     "At least one metadata keyword mismatch"],

    ["Eligible Review Records", len(queue),
     "Category-product records in the review queue"],

    ["Manual Sample Rows Reviewed", review_count,
     "Exploratory human review; not model accuracy"]

], columns=["metric", "value", "definition"])

global_topics = (
    topics.groupby("topic", as_index=False)[[
        "question_count",
        "keyword_present",
        "no_keyword_match",
        "no_metadata"
    ]].sum()
    .sort_values("question_count", ascending=False)
)

global_topics["question_share_pct"] = (
    global_topics["question_count"]
    / nlp["eligible_questions"] * 100
)

methodology = pd.DataFrame([
    ["Project", "Independent portfolio analysis"],

    ["Data Source",
     "https://registry.opendata.aws/amazon-pqa/"],

    ["Documentation",
     "https://amazon-pqa.s3.amazonaws.com/readme.txt"],

    ["Research Paper",
     "https://aclanthology.org/2021.naacl-main.23/"],

    ["Data License",
     "https://cdla.dev/permissive-1-0/"],

    ["Dataset Release", "2021; observation period unverified"],

    ["Scope", "Five selected electronics categories"],

    ["ETL", "Streaming JSON parsing and ZSTD Parquet"],

    ["Database", "DuckDB"],

    ["Product Grain", "Category and ASIN combination"],

    ["Question Grain", "One source question per record"],

    ["Answer Grain", "One nested answer object"],

    ["Brand Mapping", "Most frequent normalized brand label"],

    ["Metadata Availability",
     "Field present in at least one associated source record"],

    ["Statistical Tests",
     "Kruskal-Wallis and Mann-Whitney U"],

    ["Effect Size", "Cliff's delta and epsilon squared"],

    ["Multiple Testing", "Holm correction"],

    ["Confidence Intervals",
     "Unadjusted 95% percentile bootstrap intervals"],

    ["TF-IDF", "Up to 5,000 questions per category"],

    ["Topic Classification", "Seven multi-label keyword rules"],

    ["Topic Share", "Uses eligible questions as denominator"],

    ["Content Screening",
     "Lexical mismatch; not a confirmed catalog defect"],

    ["Review Threshold", "At least 10 classified questions"],

    ["Review Coverage",
     "Historical candidate coverage within the eligible queue"],

    ["Manual Review",
     f"{review_count} sample rows reviewed"],

    ["Limitations",
     "No revenue, conversion, impressions or verified causal effects"],

    ["Distribution",
     "Private local report; public release subject to terms review"]

], columns=["item", "description"])

sheets = [
    ("Executive Summary", summary),
    ("Data Quality", read_csv(PRIVATE / "data_quality.csv")),
    ("Category Metrics", category),
    ("Answer Analysis", read_csv(PRIVATE / "answer_analysis.csv")),
    ("Question Types", read_csv(PRIVATE / "question_type_analysis.csv")),
    ("Brand Metrics", read_csv(DATA / "brand_metrics.csv")),
    ("Product Metrics", read_csv(DATA / "product_metrics.csv")),
    ("Product Concentration", read_csv(DATA / "product_concentration.csv")),
    ("Metadata Analysis", read_csv(DATA / "metadata_analysis.csv")),
    ("Statistical Tests", read_csv(DATA / "statistical_tests.csv")),
    ("NLP Coverage", read_csv(DATA / "nlp_category_summary.csv")),
    ("Topic Analysis", topics),
    ("Global Topics", global_topics),
    ("TF-IDF Keywords", read_csv(DATA / "tfidf_keywords.csv")),
    ("Content Review Queue", queue),
    ("Review Scenarios", read_csv(DATA / "review_capacity_scenarios.csv")),
    ("Methodology", methodology)
]

workbook = xlsxwriter.Workbook(
    str(TEMP),
    {
        "strings_to_formulas": False,
        "strings_to_urls": False
    }
)

workbook.set_properties({
    "title": "Amazon Product & Customer Intelligence Analytics",
    "subject": "Business Analytics Report",
    "author": "Kay Zin",
    "comments": "Independent portfolio project. Private local report."
})

header = workbook.add_format({
    "font_name": "Calibri",
    "font_size": 11,
    "bold": True,
    "font_color": "#FFFFFF",
    "bg_color": "#17365D",
    "valign": "vcenter"
})

formats = {}

for alternate in [False, True]:

    for kind, number_format in [
        ("text", None),
        ("integer", "#,##0"),
        ("decimal", "#,##0.00"),
        ("percentage", "0.00%"),
        ("scientific", "0.000E+00"),
        ("precise", "0.000000")
    ]:

        properties = {
            "font_name": "Calibri",
            "font_size": 11,
            "font_color": "#263238",
            "bg_color": "#F0F5FA" if alternate else "#FFFFFF",
            "valign": "vcenter"
        }

        if number_format:
            properties["num_format"] = number_format

        formats[(alternate, kind)] = workbook.add_format(
            properties
        )

percent_columns = {
    "top_10pct_question_share",
    "top_20pct_question_share",
    "product_share_to_reach_80pct"
}

worksheets = {}
frames = {}

for sheet_name, frame in sheets:

    ws = workbook.add_worksheet(sheet_name)
    worksheets[sheet_name] = ws
    frames[sheet_name] = frame

    ws.hide_gridlines(2)
    ws.freeze_panes(1, 1)
    ws.set_zoom(90)
    ws.set_default_row(18)
    ws.set_row(0, 24)

    for c, name in enumerate(frame.columns):

        title = name.replace("_", " ").title()

        ws.write(0, c, title, header)

        sample = frame[name].head(1000).astype(str)

        width = max(
            len(title) + 3,
            sample.str.len().max() + 3
            if len(sample) else 12
        )

        ws.set_column(c, c, min(max(width, 12), 65))

    for r, row in enumerate(
        frame.itertuples(index=False, name=None),
        start=1
    ):

        alternate = r % 2 == 0

        for c, value in enumerate(row):

            name = frame.columns[c]

            if pd.isna(value):

                ws.write_blank(
                    r, c, None,
                    formats[(alternate, "text")]
                )

                continue

            if isinstance(value, bool):

                ws.write_boolean(
                    r, c, value,
                    formats[(alternate, "text")]
                )

            elif isinstance(value, numbers.Real):

                value = float(value)

                if not math.isfinite(value):
                    raise ValueError(
                        f"Non-finite value: {sheet_name}, {name}"
                    )

                if name.endswith("_pct") or name in percent_columns:
                    value /= 100
                    kind = "percentage"

                elif name in {"p_value", "adjusted_p_value"}:
                    kind = "scientific"

                elif name in {"mean_tfidf", "effect_size"}:
                    kind = "precise"

                elif value.is_integer():
                    kind = "integer"

                else:
                    kind = "decimal"

                ws.write_number(
                    r, c, value,
                    formats[(alternate, kind)]
                )

            else:

                ws.write_string(
                    r, c, str(value),
                    formats[(alternate, "text")]
                )

    ws.autofilter(
        0, 0,
        len(frame),
        len(frame.columns) - 1
    )

    print(f"CREATED | {sheet_name:25} {len(frame):,} rows")


def add_chart(
    sheet_name,
    category_field,
    value_field,
    title,
    chart_type="column",
    percentage=False
):

    frame = frames[sheet_name]
    ws = worksheets[sheet_name]

    if frame.empty:
        return

    chart = workbook.add_chart({
        "type": chart_type
    })

    x = frame.columns.get_loc(category_field)
    y = frame.columns.get_loc(value_field)

    series = {
        "name": title,
        "categories": [sheet_name, 1, x, len(frame), x],
        "values": [sheet_name, 1, y, len(frame), y]
    }

    if chart_type == "line":
        series["line"] = {"color": "#E88700", "width": 2}
        series["marker"] = {"type": "circle"}
    else:
        series["fill"] = {"color": "#E88700"}
        series["border"] = {"none": True}

    chart.add_series(series)

    chart.set_title({"name": title})
    chart.set_legend({"none": True})

    chart.set_chartarea({
        "border": {"color": "#D9E2EC"}
    })

    chart.set_size({
        "width": 680,
        "height": 350
    })

    if percentage:
        chart.set_y_axis({
            "num_format": "0%"
        })

    ws.insert_chart(
        1, len(frame.columns) + 1, chart
    )


add_chart(
    "Category Metrics",
    "category",
    "questions",
    "Question Volume by Category"
)

add_chart(
    "Global Topics",
    "topic",
    "question_count",
    "Customer Information Needs",
    chart_type="bar"
)

add_chart(
    "Review Scenarios",
    "review_capacity",
    "candidate_coverage_pct",
    "Content Review Capacity",
    chart_type="line",
    percentage=True
)

workbook.close()

with zipfile.ZipFile(TEMP) as archive:

    assert archive.testzip() is None

    chart_files = [
        name for name in archive.namelist()
        if name.startswith("xl/charts/chart")
        and name.endswith(".xml")
    ]

    assert len(chart_files) == 3

verification = load_workbook(
    TEMP,
    read_only=True,
    data_only=True
)

try:

    assert len(verification.sheetnames) == len(sheets)

    for name, frame in sheets:

        ws = verification[name]

        assert ws.max_row == len(frame) + 1
        assert ws.max_column == len(frame.columns)

    ws = verification["Executive Summary"]

    actual_summary = {
        row[0]: row[1]
        for row in ws.iter_rows(
            min_row=2,
            values_only=True
        )
    }

    assert actual_summary["Question Records"] == source["records"]

    assert actual_summary["Unique Products"] == source["products"]

    assert actual_summary["Valid Answer Entries"] == source[
        "valid_answer_entries"
    ]

finally:
    verification.close()

TEMP.replace(OUTPUT)

print("\n========== EXCEL REPORT VALIDATION ==========")
print("Worksheets:", len(sheets))
print("Charts:", len(chart_files))
print("Workbook integrity: PASS")
print("Worksheet row counts: PASS")
print("KPI reconciliation: PASS")
print("File size MiB:", round(OUTPUT.stat().st_size / 1024**2, 2))
print("Output:", OUTPUT)
print("\nEXCEL BUSINESS REPORT: PASS")
