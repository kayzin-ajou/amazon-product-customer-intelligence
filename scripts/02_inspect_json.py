from pathlib import Path
import ijson

ROOT = Path(__file__).resolve().parents[1]

def iter_records(path):
    with path.open("rb") as handle:
        first = handle.read(1)

        while first and first.isspace():
            first = handle.read(1)

        handle.seek(0)

        if first == b"[":
            records = ijson.items(
                handle, "item", use_float=True
            )
        elif first == b"{":
            records = ijson.items(
                handle, "", multiple_values=True,
                use_float=True
            )
        else:
            raise ValueError(f"Unsupported JSON format: {path}")

        yield from records

if __name__ == "__main__":
    for path in sorted((ROOT / "data/raw").glob("*.json")):
        print("\n" + "=" * 60)
        print("FILE:", path.name)
        print("SIZE (MiB):", round(path.stat().st_size / 1024**2, 2))

        with path.open("rb") as handle:
            first = handle.read(128).lstrip()[:1]

        print("JSON FORMAT:",
              "Array" if first == b"[" else "Object-based")

        records = iter_records(path)

        try:
            record = next(records)

            if not isinstance(record, dict):
                raise TypeError("Expected a JSON record object")

            if not {"question_id", "question_text"}.intersection(record):
                raise ValueError("Unexpected JSON record structure")

            print("FIELD COUNT:", len(record))

            for field, value in record.items():
                print(f"{field:28} {type(value).__name__}")
        finally:
            records.close()
