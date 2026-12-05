from pathlib import Path
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "reports/private/analytics"
FIGURES = ROOT / "reports/private/figures"

FIGURES.mkdir(parents=True, exist_ok=True)

PRIMARY = "#E88700"
NAVY = "#232F3E"
GRAY = "#AAB5C0"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "figure.facecolor": "white"
})


def save(filename):

    plt.tight_layout()

    plt.savefig(
        FIGURES / filename,
        dpi=160,
        bbox_inches="tight"
    )

    plt.close()

    print("SAVED |", filename)


category = pd.read_csv(
    DATA / "nlp_category_summary.csv"
)

topics = pd.read_csv(
    DATA / "topic_metrics.csv"
)

scenarios = pd.read_csv(
    DATA / "review_capacity_scenarios.csv"
)

for frame in [category, topics]:

    frame["category_label"] = (
        frame["category"]
        .str.replace("_", " ", regex=False)
        .str.title()
    )


# 09. Classification Coverage

category = category.sort_values(
    "classification_rate_pct"
)

fig, ax = plt.subplots(figsize=(10, 5))

classified = category[
    "classification_rate_pct"
]

ax.barh(
    category["category_label"],
    classified,
    color=PRIMARY,
    label="Classified"
)

ax.barh(
    category["category_label"],
    100 - classified,
    left=classified,
    color=GRAY,
    label="Unclassified"
)

ax.set_xlim(0, 100)
ax.set_xlabel("Eligible Questions (%)")
ax.set_title("Customer Question Classification Coverage", loc="left")
ax.legend(frameon=False)

save("09_classification_coverage.png")


# 10. Customer Question Topic Heatmap

pivot = topics.pivot(
    index="topic",
    columns="category_label",
    values="question_share_pct"
)

fig, ax = plt.subplots(figsize=(11, 7))

image = ax.imshow(
    pivot.values,
    cmap="Oranges",
    aspect="auto"
)

ax.set_xticks(range(len(pivot.columns)))
ax.set_xticklabels(
    pivot.columns,
    rotation=25,
    ha="right"
)

ax.set_yticks(range(len(pivot.index)))
ax.set_yticklabels(pivot.index)

for i in range(len(pivot.index)):

    for j in range(len(pivot.columns)):

        value = pivot.iloc[i, j]

        ax.text(
            j, i,
            f"{value:.1f}%",
            ha="center",
            va="center",
            fontsize=9,
            color="white" if image.norm(value) > 0.65
            else "#232F3E"
        )

fig.colorbar(
    image,
    ax=ax,
    label="Share of Eligible Questions (%)"
)

ax.set_title("Customer Information Needs by Category", loc="left")

save("10_question_topic_heatmap.png")


# 11. Metadata Keyword Screening

summary = topics.groupby(
    "topic", as_index=False
)[[
    "keyword_present",
    "no_keyword_match",
    "no_metadata"
]].sum()

summary["total"] = summary[
    ["keyword_present", "no_keyword_match", "no_metadata"]
].sum(axis=1)

summary = summary.sort_values(
    "no_keyword_match"
)

fig, ax = plt.subplots(figsize=(11, 6))

left = np.zeros(len(summary))

for column, label, color in [
    ("keyword_present", "Keyword present", NAVY),
    ("no_keyword_match", "No keyword match", PRIMARY),
    ("no_metadata", "No metadata", GRAY)
]:

    values = (
        summary[column]
        / summary["total"].replace(0, np.nan)
        * 100
    ).fillna(0)

    ax.barh(
        summary["topic"],
        values,
        left=left,
        label=label,
        color=color
    )

    left += values.to_numpy()

ax.set_xlim(0, 100)
ax.set_xlabel("Question-Topic Matches (%)")
ax.set_title("Product Metadata Topic Screening", loc="left")
ax.legend(frameon=False, fontsize=9)

save("11_metadata_topic_screening.png")


# 12. Review Capacity Scenario

fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(
    scenarios["review_capacity"],
    scenarios["candidate_coverage_pct"],
    marker="o",
    linewidth=2,
    color=PRIMARY
)

for _, row in scenarios.iterrows():

    ax.annotate(
        f"{row['candidate_coverage_pct']:.1f}%",
        (
            row["review_capacity"],
            row["candidate_coverage_pct"]
        ),
        xytext=(0, 8),
        textcoords="offset points",
        ha="center",
        fontsize=9
    )

ax.set_ylim(0, 110)
ax.set_xlabel("Maximum Products Reviewed")
ax.set_ylabel("Eligible Queue Candidate Coverage (%)")
ax.set_title("Content Review Capacity Scenarios", loc="left")
ax.grid(alpha=0.15)

save("12_review_capacity_scenarios.png")

print("\nNLP VISUALIZATION: PASS")
