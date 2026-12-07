"""School performance: 80 learners, 8 subjects.

Usage:
    python Subject_analysis.py
    python Subject_analysis.py marks.csv
"""

import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages


SUBJECTS = [
    "Maths",
    "English",
    "Kiswahili",
    "Chemistry",
    "Biology",
    "Physics",
    "Agriculture",
    "Geography",
]


def load_data(path=None):
    if path is not None:
        if path.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(path)
        else:
            df = pd.read_csv(path)

        missing = [subject for subject in SUBJECTS if subject not in df.columns]
        if missing:
            raise ValueError(f"Missing required subject columns: {', '.join(missing)}")
        return df

    rng = np.random.default_rng(1)
    data = {"Name": [f"Learner{i + 1}" for i in range(80)]}
    for subject in SUBJECTS:
        mean = rng.integers(45, 70)
        data[subject] = np.clip(
            rng.normal(mean, 15, 80),
            0,
            100,
        ).round()
    return pd.DataFrame(data)


def grade(score):
    if score >= 80:
        return "A"
    if score >= 70:
        return "B"
    if score >= 60:
        return "C"
    if score >= 50:
        return "D"
    return "E"


def main():
    df = load_data(sys.argv[1] if len(sys.argv) > 1 else None)

    df["Total"] = df[SUBJECTS].sum(axis=1)
    df["Average"] = df["Total"] / len(SUBJECTS)
    df["Rank"] = df["Total"].rank(ascending=False, method="min").astype(int)
    figs = []

    # 1. Mean score per subject
    fig, ax = plt.subplots(figsize=(10, 6))
    means = df[SUBJECTS].mean().sort_values()
    bars = ax.barh(means.index, means.values, color="#2a7ab0")
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.set_xlim(0, 100)
    ax.set_title("Mean Score per Subject")
    ax.set_xlabel("Mean score (%)")
    figs.append(("1_subject_means", fig))

    # 2. Spread of scores
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.boxplot([df[subject] for subject in SUBJECTS])
    ax.set_xticklabels(SUBJECTS)
    ax.set_title("Score Spread per Subject")
    ax.set_ylabel("Score")
    plt.setp(ax.get_xticklabels(), rotation=30)
    figs.append(("2_score_spread", fig))

    # 3. Grade distribution per subject
    grades = pd.DataFrame(
        {subject: df[subject].apply(grade).value_counts() for subject in SUBJECTS}
    )
    grades = grades.reindex(["A", "B", "C", "D", "E"]).fillna(0)
    fig, ax = plt.subplots(figsize=(10, 6))
    grades.T.plot(kind="bar", stacked=True, ax=ax, colormap="RdYlGn_r")
    ax.set_title("Grade Distribution per Subject")
    ax.set_ylabel("Number of learners")
    plt.setp(ax.get_xticklabels(), rotation=30)
    figs.append(("3_grade_distribution", fig))

    # 4. Histogram for every subject
    fig, axes = plt.subplots(2, 4, figsize=(14, 7), sharey=True)
    for ax, subject in zip(axes.flat, SUBJECTS):
        ax.hist(
            df[subject],
            bins=10,
            range=(0, 100),
            color="#e08a2c",
            edgecolor="white",
        )
        ax.set_title(subject)
    fig.suptitle("Score Distribution by Subject")
    figs.append(("4_histograms", fig))

    # 5. Top 10 learners
    top = df.nlargest(10, "Total").sort_values("Total")
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(top["Name"], top["Average"], color="#3a9d5d")
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.set_xlim(0, 100)
    ax.set_title("Top 10 Learners (Average Score)")
    figs.append(("5_top10", fig))

    # 6. Pass rate per subject
    fig, ax = plt.subplots(figsize=(10, 6))
    pass_rate = (df[SUBJECTS] >= 50).mean() * 100
    bars = ax.bar(pass_rate.index, pass_rate.values, color="#8e5bb5")
    ax.bar_label(bars, fmt="%.0f%%", padding=3)
    ax.set_ylim(0, 110)
    ax.set_title("Pass Rate per Subject (Score >= 50)")
    plt.setp(ax.get_xticklabels(), rotation=30)
    figs.append(("6_pass_rate", fig))

    # 7. Correlation between subjects
    fig, ax = plt.subplots(figsize=(8, 7))
    corr = df[SUBJECTS].corr()
    image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(SUBJECTS)), SUBJECTS, rotation=45, ha="right")
    ax.set_yticks(range(len(SUBJECTS)), SUBJECTS)
    for i in range(len(SUBJECTS)):
        for j in range(len(SUBJECTS)):
            ax.text(
                j,
                i,
                f"{corr.iloc[i, j]:.2f}",
                ha="center",
                va="center",
                fontsize=8,
            )
    fig.colorbar(image)
    ax.set_title("How Subjects Relate (Correlation)")
    figs.append(("7_correlation", fig))

    for _, fig in figs:
        fig.tight_layout()

    with PdfPages("performance_report.pdf") as pdf:
        for name, fig in figs:
            fig.savefig(f"{name}.png", dpi=150)
            pdf.savefig(fig)

    df.sort_values("Rank").to_csv("ranked_results.csv", index=False)
    print("Done: PNG graphs, performance_report.pdf, and ranked_results.csv saved.")
    plt.show()


if __name__ == "__main__":
    main()
