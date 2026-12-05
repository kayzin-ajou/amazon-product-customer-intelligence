from pathlib import Path
from itertools import islice
from collections import defaultdict
import importlib

iter_records = importlib.import_module(
    "02_inspect_json"
).iter_records

ROOT = Path(__file__).resolve().parents[1]

def inspect(value, depth=0):
    if depth >= 3:
        return type(value).__name__

    if isinstance(value, dict):
        return {
            key: inspect(val, depth + 1)
            for key, val in value.items()
        }

    if isinstance(value, list):
        if not value:
            return "list[empty]"

        return {
            "type": "list",
            "item_structure": inspect(value[0], depth + 1)
        }

    return type(value).__name__


for path in sorted((ROOT / "data/raw").glob("*.json")):
    print("\n" + "=" * 65)
    print("FILE:", path.name)

    fields = defaultdict(set)
    structures = {}

    records = iter_records(path)

    try:
        for record in islice(records, 100):
            for key, value in record.items():
                fields[key].add(type(value).__name__)

                if value is not None and value != [] and value != {}:
                    structures.setdefault(key, inspect(value))
    finally:
        records.close()

    print("\nFIELD NAMES AND TYPES:")

    for field in sorted(fields):
        print(f"{field:35} {', '.join(sorted(fields[field]))}")

    print("\nFIELD STRUCTURES:")

    for field, structure in sorted(structures.items()):
        print(f"{field:35} {structure}")

print("\nSOURCE SCHEMA AUDIT COMPLETE")
