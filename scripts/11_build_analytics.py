from db_utils import ROOT, connect_db
import csv
import json

OUTPUT = ROOT / "reports/private/analytics"
OUTPUT.mkdir(parents=True, exist_ok=True)

SQL_FILES = [
    "10_category_metrics.sql",
    "11_product_metrics.sql",
    "12_brand_metrics.sql",
    "13_product_concentration.sql",
    "14_metadata_analysis.sql"
]

EXPORTS = {
    "category_metrics": "category_metrics.csv",
    "product_metrics": "product_metrics.csv",
    "brand_metrics": "brand_metrics.csv",
    "product_concentration": "product_concentration.csv",
    "metadata_analysis": "metadata_analysis.csv"
}

with connect_db() as con:

    con.execute("BEGIN TRANSACTION")

    try:

        for filename in SQL_FILES:

            con.execute(
                (ROOT / "sql" / filename).read_text()
            )

            print(f"PASS | {filename}")

        expected_questions = con.execute("""
            SELECT COUNT(*)
            FROM clean.fact_questions
        """).fetchone()[0]

        expected_products = con.execute("""
            SELECT COUNT(*)
            FROM clean.dim_product
        """).fetchone()[0]

        expected_linked_questions = con.execute("""
            SELECT COUNT(*)
            FROM clean.fact_questions
            WHERE product_key IS NOT NULL
        """).fetchone()[0]

        category_questions = con.execute("""
            SELECT SUM(questions)
            FROM analytics.category_metrics
        """).fetchone()[0]

        category_products = con.execute("""
            SELECT SUM(products)
            FROM analytics.category_metrics
        """).fetchone()[0]

        product_questions = con.execute("""
            SELECT SUM(questions)
            FROM analytics.product_metrics
        """).fetchone()[0]

        product_count = con.execute("""
            SELECT COUNT(*)
            FROM analytics.product_metrics
        """).fetchone()[0]

        brand_totals = con.execute("""
            SELECT SUM(products), SUM(questions)
            FROM analytics.brand_metrics
        """).fetchone()

        metadata_totals = con.execute("""
            SELECT SUM(products), SUM(questions)
            FROM analytics.metadata_analysis
        """).fetchone()

        assert category_questions == expected_questions
        assert category_products == expected_products
        assert product_count == expected_products
        assert product_questions == expected_linked_questions

        assert brand_totals == (
            expected_products,
            expected_linked_questions
        )

        assert metadata_totals == (
            expected_products,
            expected_linked_questions
        )

        print("PASS | Category reconciliation")
        print("PASS | Product reconciliation")
        print("PASS | Brand reconciliation")
        print("PASS | Metadata reconciliation")

        con.execute("COMMIT")

    except Exception:

        con.execute("ROLLBACK")
        raise

    manifest = []

    print("\n========== EXPORTING ANALYTICS ==========")

    for view, filename in EXPORTS.items():

        result = con.execute(
            f"SELECT * FROM analytics.{view}"
        )

        columns = [
            item[0] for item in result.description
        ]

        count = 0

        with (OUTPUT / filename).open(
            "w", newline="", encoding="utf-8"
        ) as handle:

            writer = csv.writer(handle)
            writer.writerow(columns)

            while True:

                batch = result.fetchmany(5000)

                if not batch:
                    break

                writer.writerows(batch)
                count += len(batch)

        manifest.append({
            "view": view,
            "filename": filename,
            "rows": count
        })

        print(f"PASS | {filename:32} {count:,} rows")

    print("\n========== CATEGORY METRICS ==========")

    result = con.execute("""
        SELECT
            category,
            questions,
            products,
            questions_per_product,
            answers_per_question,
            description_completeness_pct,
            bullet_point_completeness_pct
        FROM analytics.category_metrics
        ORDER BY questions DESC
    """)

    columns = [
        item[0] for item in result.description
    ]

    for row in result.fetchall():

        print("\n" + "-" * 55)

        for name, value in zip(columns, row):
            print(f"{name:36}: {value}")

(OUTPUT / "export_manifest.json").write_text(
    json.dumps(manifest, indent=2),
    encoding="utf-8"
)

print("\nBUSINESS ANALYTICS VALIDATION: PASS")
