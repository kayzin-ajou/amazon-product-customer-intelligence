from pathlib import Path
import duckdb
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database/amazon_analytics.duckdb"
OUTPUT = ROOT / "reports/private"

OUTPUT.mkdir(parents=True, exist_ok=True)

with duckdb.connect(str(DB)) as con:
    con.execute("SET memory_limit = '2GB'")
    con.execute("SET threads = 2")
    con.execute("SET max_temp_directory_size = '2GB'")
    con.execute("SET preserve_insertion_order = false")

    sql = (
        ROOT / "sql/01_data_profiling.sql"
    ).read_text()

    result = con.execute(sql)

    columns = [
        column[0] for column in result.description
    ]

    rows = result.fetchall()

    with (OUTPUT / "data_profiling.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(rows)

    for row in rows:
        record = dict(zip(columns, row))

        print("\n" + "=" * 60)

        for field, value in record.items():
            if isinstance(value, int):
                print(f"{field:28}: {value:,}")
            else:
                print(f"{field:28}: {value}")

    print("\n" + "=" * 60)
    print("GLOBAL SUMMARY")

    result = con.execute("""
        SELECT
            COUNT(*) AS records,
            COUNT(DISTINCT NULLIF(TRIM(question_id), ''))
                AS questions,
            COUNT(DISTINCT NULLIF(TRIM(asin_id), ''))
                AS products,
            COUNT(DISTINCT NULLIF(TRIM(brand_name), ''))
                AS brand_labels,
            COUNT(DISTINCT category) AS categories
        FROM raw.question_answers
    """)

    summary = dict(zip(
        [column[0] for column in result.description],
        result.fetchone()
    ))

    for field, value in summary.items():
        print(f"{field:20}: {value:,}")

    etl_summary = json.loads(
        (OUTPUT / "etl_summary_v2.json").read_text()
    )

    expected = {
        row["category"]: row["parquet_rows"]
        for row in etl_summary
    }

    actual = {
        row[0]: row[1] for row in con.execute("""
            SELECT category, COUNT(*)
            FROM raw.question_answers
            GROUP BY category
        """).fetchall()
    }

    if actual != expected:
        raise ValueError("Database and ETL row counts do not match")

    (OUTPUT / "dataset_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print("\nRow reconciliation: PASS")
    print("Data profiling: PASS")
