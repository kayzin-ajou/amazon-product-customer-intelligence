from pathlib import Path
from datetime import datetime, timezone
import hashlib
import subprocess
import json

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
OUTPUT = ROOT / "reports/private"

OUTPUT.mkdir(parents=True, exist_ok=True)

CATEGORIES = [
    "headsets",
    "keyboards",
    "monitors",
    "routers",
    "traditional_laptops",
]

manifest = []

for category in CATEGORIES:
    name = f"amazon_pqa_{category}.json"
    path = RAW / name

    if not path.is_file():
        raise FileNotFoundError(path)

    remote_size = int(subprocess.check_output([
        "aws", "s3api", "head-object",
        "--bucket", "amazon-pqa",
        "--key", name,
        "--no-sign-request",
        "--region", "us-east-1",
        "--query", "ContentLength",
        "--output", "text"
    ], text=True).strip())

    local_size = path.stat().st_size

    if local_size != remote_size:
        raise ValueError(f"File size mismatch: {name}")

    checksum = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            checksum.update(chunk)

    manifest.append({
        "category": category,
        "filename": name,
        "source": f"s3://amazon-pqa/{name}",
        "size_bytes": local_size,
        "sha256": checksum.hexdigest(),
        "validated_at": datetime.now(timezone.utc).isoformat(),
        "size_validation": "PASS"
    })

    print(f"PASS | {category} | {local_size / 1024**2:.2f} MiB")

output = OUTPUT / "source_manifest.json"

output.write_text(
    json.dumps(manifest, indent=2),
    encoding="utf-8"
)

print("\nTotal files:", len(manifest))
print("Total bytes:", sum(row["size_bytes"] for row in manifest))
print("Source file size validation: PASS")
print("Manifest:", output)
