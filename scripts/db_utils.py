from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database/amazon_analytics.duckdb"
TEMP_PATH = ROOT / "database/temp"


def connect_db(read_only=False):
    TEMP_PATH.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(
        str(DB_PATH),
        read_only=read_only
    )

    con.execute("SET memory_limit = '2GB'")
    con.execute("SET threads = 2")
    con.execute("SET preserve_insertion_order = false")

    temp = str(TEMP_PATH).replace("'", "''")

    con.execute(
        f"SET temp_directory = '{temp}'"
    )

    con.execute(
        "SET max_temp_directory_size = '2GB'"
    )

    return con
