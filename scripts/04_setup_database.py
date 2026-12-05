from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database/amazon_analytics.duckdb"
TEMP = ROOT / "database/temp"

DB.parent.mkdir(parents=True, exist_ok=True)
TEMP.mkdir(parents=True, exist_ok=True)

files = sorted(
    (ROOT / "data/processed/qa_v2").glob("*.parquet")
)

if len(files) != 5:
    raise ValueError(f"Expected 5 Parquet files, found {len(files)}")

def sql_string(value):
    return "'" + str(value).replace("'", "''") + "'"

paths = "[" + ", ".join(
    sql_string(path) for path in files
) + "]"

with duckdb.connect(str(DB)) as con:
    con.execute("SET memory_limit = '2GB'")
    con.execute("SET threads = 2")
    con.execute("SET preserve_insertion_order = false")
    con.execute(
        f"SET temp_directory = {sql_string(TEMP)}"
    )
    con.execute("SET max_temp_directory_size = '2GB'")

    for schema in ["raw", "clean", "analytics"]:
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")

    con.execute(f"""
        CREATE OR REPLACE VIEW raw.question_answers AS
        SELECT *
        FROM read_parquet({paths})
    """)

    print("Database:", DB)
    print("\nSchemas:")

    for row in con.execute("""
        SELECT schema_name
        FROM information_schema.schemata
        WHERE schema_name IN ('raw', 'clean', 'analytics')
        ORDER BY schema_name
    """).fetchall():
        print(row[0])

    print("\nCategory row counts:")

    for category, count in con.execute("""
        SELECT category, COUNT(*)
        FROM raw.question_answers
        GROUP BY category
        ORDER BY category
    """).fetchall():
        print(f"{category:25} {count:,}")

    print("\nTotal rows:",
          f"{con.execute('SELECT COUNT(*) FROM raw.question_answers').fetchone()[0]:,}")

    print("\nDatabase setup: PASS")
