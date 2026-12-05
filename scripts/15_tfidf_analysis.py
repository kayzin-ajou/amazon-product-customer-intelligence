from db_utils import ROOT, connect_db
from sklearn.feature_extraction.text import TfidfVectorizer
import pandas as pd
import numpy as np

OUTPUT = ROOT / "reports/private/analytics"

with connect_db(read_only=True) as con:

    sample = con.execute("""
        SELECT
            category,
            question_text
        FROM clean.qa_staged
        WHERE NOT missing_question_text
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY category
            ORDER BY HASH(question_id), question_id
        ) <= 5000
    """).df()

sample = sample.sort_values(
    ["category", "question_text"]
).reset_index(drop=True)

print("Sample records:", len(sample))
print(sample.groupby("category").size())

vectorizer = TfidfVectorizer(
    lowercase=True,
    strip_accents="unicode",
    stop_words="english",
    ngram_range=(1, 2),
    min_df=5,
    max_df=0.90,
    max_features=18000,
    sublinear_tf=True,
    dtype=np.float32
)

matrix = vectorizer.fit_transform(
    sample["question_text"]
)

terms = vectorizer.get_feature_names_out()

results = []

for category, group in sample.groupby("category"):

    category_matrix = matrix[
        group.index.to_numpy()
    ]

    scores = np.asarray(
        category_matrix.mean(axis=0)
    ).ravel()

    order = np.argsort(scores)[::-1]

    top = [
        index for index in order
        if scores[index] > 0
    ][:25]

    for rank, index in enumerate(top, start=1):

        results.append({
            "category": category,
            "rank": rank,
            "keyword": terms[index],
            "mean_tfidf": float(scores[index]),
            "sample_questions": len(group)
        })

result = pd.DataFrame(results)

result.to_csv(
    OUTPUT / "tfidf_keywords.csv",
    index=False
)

print("\n========== TOP KEYWORDS ==========")

for category, group in result.groupby("category"):

    print(f"\n{category}")

    print(
        group[["rank", "keyword", "mean_tfidf"]]
        .head(10)
        .to_string(index=False)
    )

print("\nSparse matrix shape:", matrix.shape)
print("Nonzero values:", matrix.nnz)
print("Vocabulary size:", len(terms))

assert len(sample) <= 25000
assert len(result) > 0
assert matrix.shape[0] == len(sample)

print("\nTF-IDF ANALYSIS: PASS")
