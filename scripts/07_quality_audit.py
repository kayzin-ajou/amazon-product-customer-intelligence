from db_utils import ROOT, connect_db
import csv

OUTPUT = ROOT / "reports/private"

OUTPUT.mkdir(parents=True, exist_ok=True)

QUERIES = {
    "03_data_quality.sql":
        "data_quality.csv",

    "04_question_grain.sql":
        "question_grain.csv",

    "05_product_metadata_quality.sql":
        "product_metadata_quality.csv",

    "06_entity_integrity.sql":
        "entity_integrity.csv"
}

with connect_db() as con:

    for sql_file, csv_file in QUERIES.items():

        print("\n" + "=" * 70)
        print("ANALYSIS:", sql_file)
        print("=" * 70)

        sql = (
            ROOT / "sql" / sql_file
        ).read_text()

        result = con.execute(sql)

        columns = [
            col[0] for col in result.description
        ]

        rows = result.fetchall()

        with (OUTPUT / csv_file).open(
            "w",
            newline="",
            encoding="utf-8"
        ) as handle:

            writer = csv.writer(handle)
            writer.writerow(columns)
            writer.writerows(rows)

        for row in rows:

            print()

            for name, value in zip(columns, row):

                if isinstance(value, int):
                    value = f"{value:,}"

                print(f"{name:42}: {value}")

        print("\nSaved:", csv_file)
        print("Execution: PASS")

    print("\nALL QUALITY AUDITS COMPLETED")
