from db_utils import ROOT, connect_db
from scipy.stats import kruskal, mannwhitneyu
import pandas as pd
import numpy as np

OUTPUT = ROOT / "reports/private/analytics"
OUTPUT.mkdir(parents=True, exist_ok=True)

RNG = np.random.default_rng(42)
BOOTSTRAP_ITERATIONS = 500
MIN_GROUP_SIZE = 20

with connect_db(read_only=True) as con:

    data = con.execute("""
        SELECT
            category,
            asin_id,
            questions,
            missing_content_fields
        FROM analytics.product_metrics
        WHERE asin_id IN (
            SELECT asin_id
            FROM clean.dim_product
            GROUP BY asin_id
            HAVING COUNT(*) = 1
        )
    """).df()

    total_products = con.execute("""
        SELECT COUNT(*)
        FROM analytics.product_metrics
    """).fetchone()[0]

print("Total category-product records:", total_products)
print("Statistical sample:", len(data))
print("Excluded overlapping product records:",
      total_products - len(data))

results = []

groups = [
    group["questions"].to_numpy()
    for _, group in data.groupby("category")
    if len(group) >= MIN_GROUP_SIZE
]

if len(groups) >= 2 and data["questions"].nunique() > 1:

    statistic, p_value = kruskal(*groups)

    n = sum(len(group) for group in groups)
    k = len(groups)

    epsilon_squared = max(
        0.0,
        (statistic - k + 1) / (n - k)
    )

    results.append({
        "test": "Kruskal-Wallis",
        "category": "All eligible categories",
        "n_complete": None,
        "n_incomplete": None,
        "statistic": statistic,
        "p_value": p_value,
        "effect_size": epsilon_squared,
        "effect_type": "Epsilon squared",
        "median_complete": None,
        "median_incomplete": None,
        "median_difference": None,
        "ci_lower": None,
        "ci_upper": None
    })


def bootstrap_median_difference(a, b):

    differences = []

    for _ in range(BOOTSTRAP_ITERATIONS):

        a_sample = RNG.choice(
            a, size=len(a), replace=True
        )

        b_sample = RNG.choice(
            b, size=len(b), replace=True
        )

        differences.append(
            np.median(b_sample) - np.median(a_sample)
        )

    return np.percentile(differences, [2.5, 97.5])


for category, group in data.groupby("category"):

    complete = group.loc[
        group["missing_content_fields"] == 0,
        "questions"
    ].to_numpy()

    incomplete = group.loc[
        group["missing_content_fields"] > 0,
        "questions"
    ].to_numpy()

    if min(len(complete), len(incomplete)) < MIN_GROUP_SIZE:

        print(
            f"SKIP | {category}: insufficient group size "
            f"({len(complete)}, {len(incomplete)})"
        )

        continue

    statistic, p_value = mannwhitneyu(
        incomplete,
        complete,
        alternative="two-sided",
        method="asymptotic"
    )

    cliff_delta = (
        2 * statistic /
        (len(incomplete) * len(complete))
        - 1
    )

    lower, upper = bootstrap_median_difference(
        complete, incomplete
    )

    results.append({
        "test": "Mann-Whitney U",
        "category": category,
        "n_complete": len(complete),
        "n_incomplete": len(incomplete),
        "statistic": statistic,
        "p_value": p_value,
        "effect_size": cliff_delta,
        "effect_type": "Cliff's delta",
        "median_complete": np.median(complete),
        "median_incomplete": np.median(incomplete),
        "median_difference":
            np.median(incomplete) - np.median(complete),
        "ci_lower": lower,
        "ci_upper": upper
    })

if not results:
    raise RuntimeError("No eligible statistical comparisons")

result = pd.DataFrame(results)

p_values = result["p_value"].to_numpy()

order = np.argsort(p_values)

ranked = p_values[order]

adjusted_ranked = np.maximum.accumulate(
    ranked * (len(ranked) - np.arange(len(ranked)))
)

adjusted = np.empty(len(ranked))
adjusted[order] = np.minimum(adjusted_ranked, 1.0)

result["adjusted_p_value"] = adjusted
result["significant_at_005"] = adjusted < 0.05

result.to_csv(
    OUTPUT / "statistical_tests.csv",
    index=False
)

print("\n========== STATISTICAL RESULTS ==========")

print(result.round(5).to_string(index=False))

print("\nTests completed:", len(result))
print("Multiple testing correction: Holm")
print("Bootstrap iterations:", BOOTSTRAP_ITERATIONS)

assert result["adjusted_p_value"].between(0, 1).all()

assert result.loc[
    result["effect_type"] == "Cliff's delta",
    "effect_size"
].between(-1, 1).all()

print("\nSTATISTICAL ANALYSIS: PASS")
