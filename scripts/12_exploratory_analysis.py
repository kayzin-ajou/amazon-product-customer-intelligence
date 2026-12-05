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
SECONDARY = "#232F3E"

category = pd.read_csv(DATA / "category_metrics.csv")
product = pd.read_csv(DATA / "product_metrics.csv")
concentration = pd.read_csv(DATA / "product_concentration.csv")
metadata = pd.read_csv(DATA / "metadata_analysis.csv")

for frame in [category, product, concentration, metadata]:

    frame["category_label"] = (
        frame["category"]
        .str.replace("_", " ", regex=False)
        .str.title()
    )

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "figure.facecolor": "white",
    "axes.facecolor": "white"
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


def horizontal_bar(
    frame, column, title, xlabel, filename, percentage=False
):

    data = frame.sort_values(column)

    fig, ax = plt.subplots(figsize=(10, 5))

    bars = ax.barh(
        data["category_label"],
        data[column],
        color=PRIMARY
    )

    labels = [
        f"{value:.2f}%"
        if percentage
        else f"{value:,.2f}".rstrip("0").rstrip(".")
        for value in data[column]
    ]

    ax.bar_label(bars, labels=labels, padding=4)

    ax.set_title(title, loc="left")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("")
    ax.margins(x=0.20)
    ax.grid(axis="x", alpha=0.15)
    ax.set_axisbelow(True)

    save(filename)


horizontal_bar(
    category,
    "questions",
    "Customer Question Volume by Category",
    "Question Records",
    "01_question_volume.png"
)

horizontal_bar(
    category,
    "questions_per_product",
    "Questions per Product by Category",
    "Average Questions per Product",
    "02_questions_per_product.png"
)

horizontal_bar(
    category,
    "answers_per_question",
    "Answers per Question by Category",
    "Average Valid Answer Entries",
    "03_answers_per_question.png"
)


# 04. Product Metadata Completeness

fields = [
    "brand_completeness_pct",
    "description_completeness_pct",
    "bullet_point_completeness_pct"
]

labels = [
    "Brand",
    "Description",
    "Bullet Points"
]

colors = [
    PRIMARY,
    SECONDARY,
    "#8496A8"
]

fig, ax = plt.subplots(figsize=(11, 6))

x = np.arange(len(category))
width = 0.24

for i, (field, label, color) in enumerate(
    zip(fields, labels, colors)
):

    ax.bar(
        x + (i - 1) * width,
        category[field],
        width,
        label=label,
        color=color
    )

ax.set_xticks(x)
ax.set_xticklabels(
    category["category_label"],
    rotation=15
)

ax.set_ylim(0, 110)
ax.set_ylabel("Products with Field (%)")
ax.set_title("Product Metadata Completeness", loc="left")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.15)
ax.set_axisbelow(True)

save("04_metadata_completeness.png")


# 05. Product Concentration

horizontal_bar(
    concentration,
    "top_10pct_question_share",
    "Question Share of the Top 10% of Products",
    "Share of Linked Questions (%)",
    "05_product_concentration.png",
    percentage=True
)


# 06. Product Question Distribution

fig, ax = plt.subplots(figsize=(10, 6))

values = product["questions"].dropna()

bins = np.geomspace(
    1,
    max(2, values.max() + 1),
    35
)

ax.hist(
    values,
    bins=bins,
    color=PRIMARY,
    edgecolor="white"
)

ax.set_xscale("log")
ax.set_xlabel("Questions per Product (Log Scale)")
ax.set_ylabel("Number of Category-Product Records")
ax.set_title("Distribution of Product Question Volume", loc="left")
ax.grid(axis="y", alpha=0.15)
ax.set_axisbelow(True)

save("06_question_distribution.png")


# 07. Pareto Analysis

fig, ax = plt.subplots(figsize=(10, 6))

for name, group in product.groupby("category_label"):

    ordered = group.sort_values("category_position")

    x = np.arange(1, len(ordered) + 1) / len(ordered) * 100

    y = (
        ordered["questions"].cumsum()
        / ordered["questions"].sum()
        * 100
    )

    ax.plot(x, y, linewidth=2, label=name)

ax.plot(
    [0, 100], [0, 100],
    linestyle="--",
    color="gray",
    linewidth=1,
    label="Equal Distribution"
)

ax.axhline(80, color="gray", linestyle=":", alpha=0.6)

ax.set_xlim(0, 100)
ax.set_ylim(0, 105)
ax.set_xlabel("Cumulative Product Share (%)")
ax.set_ylabel("Cumulative Question Share (%)")
ax.set_title("Product Question Concentration: Pareto Analysis", loc="left")
ax.legend(frameon=False, fontsize=9)
ax.grid(alpha=0.12)

save("07_pareto_analysis.png")


# 08. Metadata Group Comparison

pivot = metadata.pivot(
    index="category_label",
    columns="metadata_group",
    values="median_questions_per_product"
)

ax = pivot.plot(
    kind="bar",
    figsize=(12, 6),
    color=[PRIMARY, SECONDARY, "#8496A8", "#C7CED6"][
        :len(pivot.columns)
    ]
)

ax.set_title(
    "Median Questions per Product by Metadata Availability",
    loc="left"
)

ax.set_xlabel("")
ax.set_ylabel("Median Questions per Product")
ax.tick_params(axis="x", rotation=15)
ax.legend(title="", frameon=False, fontsize=9)
ax.grid(axis="y", alpha=0.15)
ax.set_axisbelow(True)

save("08_metadata_group_comparison.png")

print("\n========== EDA VALIDATION ==========")

expected = [
    "01_question_volume.png",
    "02_questions_per_product.png",
    "03_answers_per_question.png",
    "04_metadata_completeness.png",
    "05_product_concentration.png",
    "06_question_distribution.png",
    "07_pareto_analysis.png",
    "08_metadata_group_comparison.png"
]

for filename in expected:

    path = FIGURES / filename

    assert path.exists() and path.stat().st_size > 0

    print("PASS |", filename)

print("\nFigures generated:", len(expected))
print("EXPLORATORY ANALYSIS: PASS")
