from db_utils import ROOT, connect_db
import csv
import json

OUTPUT = ROOT / "reports/private"

with connect_db() as con:

    summary = con.execute("""
        SELECT
            COUNT(*) AS records,
            COUNT(DISTINCT question_id) AS questions,
            COUNT(DISTINCT asin_id) AS products,

            COUNT(DISTINCT brand_normalized)
                AS normalized_brand_labels,

            COUNT(DISTINCT category) AS categories,

            SUM(answer_count) AS answer_objects,

            SUM(valid_answer_count)
                AS valid_answer_entries,

            COUNT(*) FILTER (
                WHERE valid_answer_count > 0
            ) AS answered_questions,

            COUNT(*) FILTER (
                WHERE valid_answer_count > 1
            ) AS multiple_answer_questions,

            COUNT(*) FILTER (
                WHERE missing_product_id
            ) AS missing_product_ids,

            COUNT(*) FILTER (
                WHERE missing_question_text
            ) AS missing_question_texts,

            COUNT(*) FILTER (
                WHERE bullet_point_count > 0
            ) AS records_with_bullet_points

        FROM clean.qa_staged
    """)

    names = [
        col[0] for col in summary.description
    ]

    metrics = dict(zip(names, summary.fetchone()))

    print("========== CORRECTED DATASET SUMMARY ==========")

    for key, value in metrics.items():
        print(f"{key:35}: {value:,}")

    expected = json.loads(
        (OUTPUT / "etl_summary_v2.json").read_text()
    )

    assert metrics["records"] == sum(
        row["raw_rows"] for row in expected
    )

    assert metrics["records"] == 708088
    assert metrics["questions"] == 708088
    assert metrics["products"] > 0
    assert metrics["categories"] == 5
    assert metrics["valid_answer_entries"] > 0

    assert metrics["answer_objects"] == sum(
        row["answer_objects"] for row in expected
    )

    assert metrics["valid_answer_entries"] == sum(
        row["valid_answer_entries"] for row in expected
    )

    assert metrics["answered_questions"] == sum(
        row["questions_with_answers"] for row in expected
    )

    invalid = con.execute("""
        SELECT COUNT(*)
        FROM clean.qa_staged
        WHERE answer_count < 0
           OR valid_answer_count < 0
           OR valid_answer_count > answer_count
           OR distinct_answer_count > valid_answer_count
           OR bullet_point_count NOT BETWEEN 0 AND 5
           OR NOT json_valid(answers_json)
           OR json_array_length(answers_json) <> answer_count
    """).fetchone()[0]

    assert invalid == 0, "Invalid derived values"

    print("\nRow reconciliation: PASS")
    print("Question ID uniqueness: PASS")
    print("Answer count reconciliation: PASS")
    print("Nested JSON validation: PASS")

    queries = {
        "07_answer_analysis.sql":
            "answer_analysis.csv",

        "08_question_type_analysis.sql":
            "question_type_analysis.csv"
    }

    for sql_file, output_file in queries.items():

        result = con.execute(
            (ROOT / "sql" / sql_file).read_text()
        )

        columns = [
            col[0] for col in result.description
        ]

        rows = result.fetchall()

        with (OUTPUT / output_file).open(
            "w", newline="", encoding="utf-8"
        ) as handle:

            writer = csv.writer(handle)
            writer.writerow(columns)
            writer.writerows(rows)

        print(f"\n========== {output_file} ==========")

        for row in rows:
            print(dict(zip(columns, row)))

    print("\n========== ANSWER LABEL PROFILE ==========")

    label_stats = con.execute("""
        SELECT
            COUNT(DISTINCT answer_aggregated),
            COUNT(*) FILTER (
                WHERE answer_aggregated IS NULL
                   OR TRIM(answer_aggregated) = ''
            ),
            MAX(LENGTH(answer_aggregated))
        FROM clean.qa_staged
    """).fetchone()

    print("Distinct aggregated values:", label_stats[0])
    print("Blank aggregated values:", label_stats[1])
    print("Maximum value length:", label_stats[2])

    (OUTPUT / "corrected_dataset_summary.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )

    print("\nCORRECTED DATA VALIDATION: PASS")
