from db_utils import ROOT, connect_db

with connect_db() as con:

    sql = (
        ROOT / "sql/02_clean_staging.sql"
    ).read_text()

    con.execute(sql)

    raw_count = con.execute("""
        SELECT COUNT(*)
        FROM raw.question_answers
    """).fetchone()[0]

    staged_count = con.execute("""
        SELECT COUNT(*)
        FROM clean.qa_staged
    """).fetchone()[0]

    if raw_count != staged_count:
        raise ValueError("Row count reconciliation failed")

    print("Raw records:", f"{raw_count:,}")
    print("Staged records:", f"{staged_count:,}")
    print("Removed records:", raw_count - staged_count)

    print("\n========== SOURCE ROW VALIDATION ==========")

    rows = con.execute("""
        SELECT
            category,
            COUNT(*) AS total_rows,
            COUNT(DISTINCT source_row) AS unique_source_rows,
            MIN(source_row),
            MAX(source_row)
        FROM clean.qa_staged
        GROUP BY category
        ORDER BY category
    """).fetchall()

    for category, total, unique, first, last in rows:

        if not (
            total == unique
            and first == 1
            and last == total
        ):
            raise ValueError(
                f"Source row validation failed: {category}"
            )

        print(f"PASS | {category:25} {total:,}")

    print("\nRow reconciliation: PASS")
    print("Clean staging view: PASS")
