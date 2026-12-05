from db_utils import ROOT, connect_db
import json

OUTPUT = ROOT / "reports/private"

expected = json.loads(
    (OUTPUT / "corrected_dataset_summary.json").read_text()
)

with connect_db() as con:

    con.execute("BEGIN TRANSACTION")

    try:

        con.execute(
            (ROOT / "sql/09_dimensional_model.sql").read_text()
        )

        objects = [
            "dim_category",
            "dim_brand",
            "dim_product",
            "fact_questions",
            "fact_answers"
        ]

        counts = {}

        print("========== DATA MODEL ==========")

        for name in objects:

            count = con.execute(
                f"SELECT COUNT(*) FROM clean.{name}"
            ).fetchone()[0]

            counts[name] = count

            print(f"{name:30}: {count:,}")

        assert counts["dim_category"] == expected["categories"]
        assert counts["fact_questions"] == expected["records"]
        assert counts["fact_answers"] == expected["answer_objects"]

        checks = {

            "Unique category keys": """
                SELECT COUNT(*) - COUNT(DISTINCT category_key)
                FROM clean.dim_category
            """,

            "Unique brand keys": """
                SELECT COUNT(*) - COUNT(DISTINCT brand_key)
                FROM clean.dim_brand
            """,

            "Unique product keys": """
                SELECT COUNT(*) - COUNT(DISTINCT product_key)
                FROM clean.dim_product
            """,

            "Unique category-product combinations": """
                SELECT COUNT(*) FROM (
                    SELECT category_key, asin_id
                    FROM clean.dim_product
                    GROUP BY category_key, asin_id
                    HAVING COUNT(*) > 1
                )
            """,

            "Unique question keys": """
                SELECT COUNT(*) - COUNT(DISTINCT question_key)
                FROM clean.fact_questions
            """,

            "Unique source question IDs": """
                SELECT COUNT(*) - COUNT(DISTINCT question_id)
                FROM clean.fact_questions
            """,

            "Invalid product references": """
                SELECT COUNT(*)
                FROM clean.fact_questions q
                LEFT JOIN clean.dim_product p
                    ON q.product_key = p.product_key
                WHERE q.product_key IS NOT NULL
                  AND p.product_key IS NULL
            """,

            "Invalid brand references": """
                SELECT COUNT(*)
                FROM clean.dim_product p
                LEFT JOIN clean.dim_brand b
                    ON p.brand_key = b.brand_key
                WHERE b.brand_key IS NULL
            """,

            "Invalid product category references": """
                SELECT COUNT(*)
                FROM clean.dim_product p
                LEFT JOIN clean.dim_category c
                    ON p.category_key = c.category_key
                WHERE c.category_key IS NULL
            """,

            "Invalid question category references": """
                SELECT COUNT(*)
                FROM clean.fact_questions q
                LEFT JOIN clean.dim_category c
                    ON q.category_key = c.category_key
                WHERE c.category_key IS NULL
            """,

            "Inconsistent product categories": """
                SELECT COUNT(*)
                FROM clean.fact_questions q
                JOIN clean.dim_product p
                    ON q.product_key = p.product_key
                WHERE q.category_key <> p.category_key
            """,

            "Invalid answer references": """
                SELECT COUNT(*)
                FROM clean.fact_answers a
                LEFT JOIN clean.fact_questions q
                    ON a.question_key = q.question_key
                WHERE q.question_key IS NULL
            """,

            "Duplicate answer positions": """
                SELECT COUNT(*) FROM (
                    SELECT question_key, answer_position
                    FROM clean.fact_answers
                    GROUP BY question_key, answer_position
                    HAVING COUNT(*) > 1
                )
            """
        }

        print("\n========== INTEGRITY CHECKS ==========")

        for name, sql in checks.items():

            invalid = con.execute(sql).fetchone()[0]

            if invalid != 0:
                raise ValueError(f"{name}: {invalid}")

            print(f"PASS | {name}")

        unique_products = con.execute("""
            SELECT COUNT(DISTINCT asin_id)
            FROM clean.dim_product
        """).fetchone()[0]

        unlinked_questions = con.execute("""
            SELECT COUNT(*)
            FROM clean.fact_questions
            WHERE product_key IS NULL
        """).fetchone()[0]

        assert unique_products == expected["products"]

        assert unlinked_questions == expected["missing_product_ids"]

        actual = con.execute("""
            SELECT
                SUM(answer_count),
                SUM(valid_answer_count)
            FROM clean.fact_questions
        """).fetchone()

        assert actual[0] == expected["answer_objects"]
        assert actual[1] == expected["valid_answer_entries"]

        counts["global_unique_asins"] = unique_products
        counts["unlinked_questions"] = unlinked_questions

        con.execute("COMMIT")

    except Exception:

        con.execute("ROLLBACK")
        raise

(OUTPUT / "data_model_summary.json").write_text(
    json.dumps(counts, indent=2),
    encoding="utf-8"
)

print("\nGlobal unique ASINs:", f"{unique_products:,}")
print("Unlinked questions:", f"{unlinked_questions:,}")
print("DATA MODEL VALIDATION: PASS")
