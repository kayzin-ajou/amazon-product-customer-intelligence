from pathlib import Path
import pandas as pd
import argparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports/private/analytics"

parser = argparse.ArgumentParser()
parser.add_argument("--limit", type=int, default=20)
args = parser.parse_args()

sample = pd.read_csv(
    DATA / "manual_review_sample.csv"
).fillna("")

output = DATA / "manual_review_results.csv"

columns = [
    "sample_row",
    "category",
    "topic",
    "screening_status",
    "topic_correct",
    "metadata_assessment_correct",
    "review_notes"
]

if output.exists():
    results = pd.read_csv(output).to_dict("records")
else:
    results = []

completed = {
    int(row["sample_row"])
    for row in results
}

selected = (
    sample.sample(frac=1, random_state=42)
    .drop(index=list(completed), errors="ignore")
    .head(args.limit)
)

def ask(prompt):

    while True:
        value = input(prompt).strip().lower()

        if value in {"y", "n", "u", "q"}:
            return value

for index, row in selected.iterrows():

    print("\n" + "=" * 70)
    print("Category:", row["category"])
    print("Topic:", row["topic"])
    print("Status:", row["screening_status"])

    print("\nQUESTION:")
    print(row["question_text"])

    print("\nPRODUCT METADATA:")
    print(row["metadata_text"])

    print("\ny = yes, n = no, u = uncertain, q = quit")

    topic = ask("Is the topic assessment reasonable? ")

    if topic == "q":
        break

    assessment = ask(
        "Is the metadata assessment reasonable? "
    )

    if assessment == "q":
        break

    notes = input("Review notes (optional): ")

    results.append({
        "sample_row": int(index),
        "category": row["category"],
        "topic": row["topic"],
        "screening_status": row["screening_status"],
        "topic_correct": topic,
        "metadata_assessment_correct": assessment,
        "review_notes": notes
    })

    pd.DataFrame(
        results, columns=columns
    ).to_csv(output, index=False)

print("\nReviewed sample rows:", len(results))
print("Available sample rows:", len(sample))
print("Review results:", output)
