from pathlib import Path
from collections import Counter
import importlib
import json
import pyarrow as pa
import pyarrow.parquet as pq

iter_records = importlib.import_module(
    "02_inspect_json"
).iter_records

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed/qa_v2"
REPORTS = ROOT / "reports/private"

PROCESSED.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 1024

CATEGORIES = [
    "headsets",
    "keyboards",
    "monitors",
    "routers",
    "traditional_laptops"
]

BULLETS = [
    f"bullet_point{i}" for i in range(1, 6)
]

SOURCE_FIELDS = {
    "asin",
    "question_id",
    "question_text",
    "brand_name",
    "item_name",
    "product_description",
    "question_type",
    "answer_aggregated",
    "answers",
    *BULLETS
}

TEXT_FIELDS = [
    "asin_id",
    "question_id",
    "question_text",
    "brand_name",
    "item_name",
    "product_description",
    "question_type",
    "answer_aggregated",
    "answer_text",
    "answers_json",
    "bullet_points",
    *BULLETS,
    "extra_fields_json"
]

SCHEMA = pa.schema([
    ("category", pa.string()),
    ("source_row", pa.int64()),
    *[(name, pa.string()) for name in TEXT_FIELDS],
    ("answer_count", pa.int32()),
    ("valid_answer_count", pa.int32()),
    ("distinct_answer_count", pa.int32()),
    ("bullet_point_count", pa.int32())
])


def json_text(value):
    return json.dumps(value, ensure_ascii=False)


def as_text(value):
    if value is None:
        return None

    if not isinstance(value, str):
        raise TypeError(
            f"Expected string, got {type(value).__name__}"
        )

    return value


def normalize_record(record, category, source_row):

    missing = SOURCE_FIELDS - set(record)

    if missing:
        raise ValueError(
            f"Missing source fields: {sorted(missing)}"
        )

    answers = record["answers"]

    if not isinstance(answers, list):
        raise TypeError("Expected answers to be a list")

    valid_answers = []

    for answer in answers:

        if not isinstance(answer, dict):
            raise TypeError("Invalid answer structure")

        if "answer_text" not in answer:
            raise ValueError("Missing nested answer_text")

        text = as_text(answer["answer_text"])

        if text and text.strip():
            valid_answers.append(text.strip())

    bullet_values = [
        as_text(record[field]) for field in BULLETS
    ]

    valid_bullets = [
        value.strip()
        for value in bullet_values
        if value and value.strip()
    ]

    row = {
        "category": category,
        "source_row": source_row,

        "asin_id": as_text(record["asin"]),
        "question_id": as_text(record["question_id"]),
        "question_text": as_text(record["question_text"]),
        "brand_name": as_text(record["brand_name"]),
        "item_name": as_text(record["item_name"]),
        "product_description":
            as_text(record["product_description"]),

        "question_type":
            as_text(record["question_type"]),

        "answer_aggregated":
            as_text(record["answer_aggregated"]),

        "answer_text":
            "\n".join(valid_answers)
            if valid_answers else None,

        "answers_json": json_text(answers),

        "answer_count": len(answers),
        "valid_answer_count": len(valid_answers),

        "distinct_answer_count":
            len(set(valid_answers)),

        "bullet_points":
            json_text(valid_bullets),

        "bullet_point_count":
            len(valid_bullets)
    }

    for name, value in zip(BULLETS, bullet_values):
        row[name] = value

    extras = {
        key: value
        for key, value in record.items()
        if key not in SOURCE_FIELDS
    }

    row["extra_fields_json"] = (
        json_text(extras) if extras else None
    )

    return row


def main():

    old_summary = json.loads(
        (REPORTS / "schema_v1/etl_summary.json").read_text()
    )

    expected_counts = {
        row["category"]: row["raw_rows"]
        for row in old_summary
    }

    summary = []

    for category in CATEGORIES:

        path = RAW / f"amazon_pqa_{category}.json"

        target = PROCESSED / f"{category}.parquet"
        temporary = PROCESSED / f"{category}.parquet.tmp"

        rows = 0
        batch = []
        stats = Counter()
        source_types = Counter()
        observed_fields = set()

        print(
            f"\nPROCESSING: {category}",
            flush=True
        )

        try:

            with pq.ParquetWriter(
                temporary,
                SCHEMA,
                compression="zstd"
            ) as writer:

                for record in iter_records(path):

                    rows += 1

                    row = normalize_record(
                        record, category, rows
                    )

                    observed_fields.update(record)

                    source_types.update(
                        f"{key}:{type(value).__name__}"
                        for key, value in record.items()
                    )

                    stats["answer_objects"] += row["answer_count"]

                    stats["valid_answer_entries"] += (
                        row["valid_answer_count"]
                    )

                    stats["questions_with_answers"] += int(
                        row["valid_answer_count"] > 0
                    )

                    stats["questions_with_multiple_answers"] += int(
                        row["valid_answer_count"] > 1
                    )

                    stats["questions_with_bullet_points"] += int(
                        row["bullet_point_count"] > 0
                    )

                    stats["records_with_product_id"] += int(
                        bool((row["asin_id"] or "").strip())
                    )

                    batch.append(row)

                    if len(batch) >= BATCH_SIZE:

                        writer.write_table(
                            pa.Table.from_pylist(
                                batch,
                                schema=SCHEMA
                            )
                        )

                        batch.clear()

                    if rows % 50000 == 0:
                        print(
                            f"  Processed: {rows:,}",
                            flush=True
                        )

                if batch:

                    writer.write_table(
                        pa.Table.from_pylist(
                            batch,
                            schema=SCHEMA
                        )
                    )

            parquet_rows = pq.ParquetFile(
                temporary
            ).metadata.num_rows

            if not (
                rows
                == parquet_rows
                == expected_counts[category]
            ):
                raise ValueError(
                    f"Row reconciliation failed: {category}"
                )

            for metric in [
                "records_with_product_id",
                "questions_with_answers",
                "questions_with_bullet_points"
            ]:

                if stats[metric] == 0:
                    raise ValueError(
                        f"Critical field validation failed: {metric}"
                    )

            temporary.replace(target)

        except Exception:
            temporary.unlink(missing_ok=True)
            raise

        raw_bytes = path.stat().st_size
        parquet_bytes = target.stat().st_size

        summary.append({
            "category": category,
            "raw_rows": rows,
            "parquet_rows": parquet_rows,
            "raw_bytes": raw_bytes,
            "parquet_bytes": parquet_bytes,
            "storage_reduction_pct": round(
                100 * (1 - parquet_bytes / raw_bytes), 2
            ),
            "observed_fields": sorted(observed_fields),
            "source_types": dict(source_types),
            **dict(stats),
            "validation": "PASS"
        })

        print(f"PASS | Questions: {rows:,}")

        for key, value in stats.items():
            print(f"{key:38}: {value:,}")

        print(
            f"Parquet size: {parquet_bytes / 1024**2:.2f} MiB"
        )

    total_rows = sum(
        row["raw_rows"] for row in summary
    )

    if total_rows != sum(expected_counts.values()):
        raise ValueError("Global reconciliation failed")

    (REPORTS / "etl_summary_v2.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print("\n========== CORRECTED ETL SUMMARY ==========")
    print("Categories:", len(summary))
    print("Total questions:", f"{total_rows:,}")

    for key in [
        "answer_objects",
        "valid_answer_entries",
        "questions_with_answers",
        "questions_with_multiple_answers",
        "questions_with_bullet_points",
        "records_with_product_id"
    ]:

        total = sum(
            row.get(key, 0) for row in summary
        )

        print(f"{key:38}: {total:,}")

    print("\nETL v2 validation: PASS")


if __name__ == "__main__":
    main()
