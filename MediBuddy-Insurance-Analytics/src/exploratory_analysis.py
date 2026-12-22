"""Descriptive EDA, visualizations, and business-facing findings."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "medibuddy_cleaned.csv"
FIGURE_DIR = PROJECT_ROOT / "reports" / "figures"
REPORT_PATH = PROJECT_ROOT / "reports" / "eda_report.md"
SUMMARY_PATH = PROJECT_ROOT / "reports" / "eda_summary.json"
TARGET = "charges_inr"
COLORS = {"navy": "#16324F", "blue": "#2F6690", "teal": "#3A9D9B", "gold": "#E3A018", "coral": "#D95D39"}


def _inr_axis(value: float, _: int) -> str:
    return f"{value:,.0f}"


def _style(ax: plt.Axes) -> None:
    ax.yaxis.set_major_formatter(FuncFormatter(_inr_axis))
    ax.grid(axis="y", alpha=0.22)
    ax.set_axisbelow(True)


def _save(fig: plt.Figure, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / name, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _group_stats(data: pd.DataFrame, column: str) -> pd.DataFrame:
    return (
        data.groupby(column, observed=True)[TARGET]
        .agg(count="size", mean="mean", median="median", minimum="min", maximum="max", std="std")
        .reset_index()
    )


def _fmt(value: float) -> str:
    return f"INR {value:,.2f}"


def _markdown_table(frame: pd.DataFrame, group: str) -> str:
    out = [f"| {group} | n | Mean (INR) | Median (INR) | Min (INR) | Max (INR) |", "|---|---:|---:|---:|---:|---:|"]
    for _, row in frame.iterrows():
        out.append(
            f"| {row[group]} | {int(row['count'])} | {row['mean']:,.2f} | {row['median']:,.2f} | "
            f"{row['minimum']:,.2f} | {row['maximum']:,.2f} |"
        )
    return "\n".join(out)


def _make_figures(data: pd.DataFrame) -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook", palette=[COLORS["blue"], COLORS["teal"], COLORS["gold"], COLORS["coral"]])

    fig, ax = plt.subplots(figsize=(9, 5.5))
    sns.histplot(data=data, x=TARGET, bins=35, kde=True, color=COLORS["blue"], ax=ax)
    ax.set(title="Distribution of Recorded Insurance Charges", xlabel="Charges (INR)", ylabel="Policy count")
    _style(ax)
    _save(fig, "01_charge_distribution.png")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7))
    sns.histplot(data=data, x="age", bins=18, kde=True, color=COLORS["teal"], ax=axes[0])
    axes[0].set(title="Age Distribution", xlabel="Age (years)", ylabel="Policy count")
    sns.histplot(data=data, x="bmi", bins=24, kde=True, color=COLORS["gold"], ax=axes[1])
    axes[1].set(title="BMI Distribution", xlabel="BMI (kg/m²)", ylabel="Policy count")
    _save(fig, "02_age_and_bmi_distributions.png")

    for column, title, filename, order in [
        ("sex", "Recorded Charges by Sex", "03_charges_by_sex.png", ["female", "male"]),
        ("region", "Recorded Charges by Region", "04_charges_by_region.png", ["northeast", "northwest", "southeast", "southwest"]),
        ("children", "Recorded Charges by Number of Children", "05_charges_by_children.png", sorted(data["children"].unique())),
        ("smoker", "Recorded Charges by Smoking Status", "06_charges_by_smoking_status.png", ["no", "yes"]),
        ("bmi_category", "Recorded Charges by BMI Category", "09_charges_by_bmi_category.png", ["<18.5", "18.5-<25", "25-<30", "30+"]),
    ]:
        fig, ax = plt.subplots(figsize=(9, 5.4))
        sns.boxplot(data=data, x=column, y=TARGET, order=order, color=COLORS["teal"], showfliers=True, ax=ax)
        ax.set(title=title, xlabel=column.replace("_", " ").title(), ylabel="Charges (INR)")
        _style(ax)
        _save(fig, filename)

    for field, title, filename, color in [
        ("age", "Age and Recorded Charges", "07_age_vs_charges.png", COLORS["blue"]),
        ("bmi", "BMI and Recorded Charges", "08_bmi_vs_charges.png", COLORS["coral"]),
    ]:
        fig, ax = plt.subplots(figsize=(9, 5.5))
        ax.scatter(data[field], data[TARGET], alpha=0.32, s=20, color=color, label="Policy record")
        if field == "age":
            trend = data.groupby(field, observed=True)[TARGET].median().reset_index()
            trend.columns = [field, "median_charges"]
        else:
            bins = pd.qcut(data[field], q=15, duplicates="drop")
            trend = data.assign(_bin=bins).groupby("_bin", observed=True).agg(
                x_median=(field, "median"), median_charges=(TARGET, "median")
            ).reset_index(drop=True)
            trend = trend.rename(columns={"x_median": field})
        ax.plot(trend[field], trend["median_charges"], color=COLORS["navy"], linewidth=2.4,
                marker="o", markersize=4, label="Binned median")
        ax.legend(frameon=False)
        ax.set(title=title + " (descriptive binned medians)",
               xlabel="Age (years)" if field == "age" else "BMI (kg/m²)", ylabel="Charges (INR)")
        _style(ax)
        _save(fig, filename)

    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    corr = data[["age", "bmi", "children", TARGET]].corr(method="pearson")
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="vlag", center=0, square=True,
                linewidths=0.6, cbar_kws={"label": "Pearson correlation"}, ax=ax)
    ax.set_title("Pearson Correlation of Numeric Fields")
    _save(fig, "10_numeric_correlation_heatmap.png")

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    for ax, column, title in zip(axes.flat, ["sex", "region", "children", "smoker"],
                                 ["Sex", "Region", "Number of Children", "Smoking Status"]):
        stats = _group_stats(data, column)
        sns.barplot(data=stats, x=column, y="mean", color=COLORS["blue"], ax=ax)
        ax.set(title=f"Mean Charges by {title}", xlabel=title, ylabel="Mean charges (INR)")
        _style(ax)
        ax.tick_params(axis="x", rotation=20)
    fig.suptitle("Mean Charge Comparisons Across Customer Characteristics", fontsize=15, y=1.02)
    _save(fig, "11_mean_charge_comparison_overview.png")


def run_eda() -> dict:
    """Create all Phase 3 figures and descriptive findings from the cleaned CSV."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found; complete Phase 2 first: {DATA_PATH}")
    data = pd.read_csv(DATA_PATH)
    required = {"age", "sex", "bmi", "children", "smoker", "region", TARGET, "bmi_category"}
    missing = sorted(required - set(data.columns))
    if missing:
        raise ValueError(f"Cleaned dataset missing required EDA fields: {missing}")
    _make_figures(data)

    overall = data[TARGET].agg(["count", "mean", "median", "min", "max", "std"])
    by_sex = _group_stats(data, "sex")
    by_region = _group_stats(data, "region")
    by_children = _group_stats(data, "children")
    by_smoker = _group_stats(data, "smoker")
    by_bmi = _group_stats(data, "bmi_category")
    pearson = data[["age", "bmi", "children", TARGET]].corr(method="pearson")
    spearman_bmi = float(data[["bmi", TARGET]].corr(method="spearman").iloc[0, 1])
    pearson_bmi = float(pearson.loc["bmi", TARGET])
    pearson_age = float(pearson.loc["age", TARGET])

    summary = {
        "records": int(len(data)),
        "charge_summary_inr": {key: float(overall[key]) for key in ["mean", "median", "min", "max", "std"]},
        "by_sex": by_sex.to_dict(orient="records"),
        "by_region": by_region.to_dict(orient="records"),
        "by_children": by_children.to_dict(orient="records"),
        "by_smoker": by_smoker.to_dict(orient="records"),
        "by_bmi_category": by_bmi.to_dict(orient="records"),
        "correlation": {"pearson_age_charges": pearson_age, "pearson_bmi_charges": pearson_bmi, "spearman_bmi_charges": spearman_bmi},
        "interpretation_scope": "Descriptive EDA only; no statistical significance or causal effect is established.",
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# MediBuddy exploratory data analysis",
        "",
        f"Analysis population: **{len(data):,} records** from the cleaned, one-to-one merged dataset.",
        "The outcome is called **recorded charges** below because the workbook does not establish whether it represents premiums, claims, or another expenditure measure.",
        "This report is descriptive; group differences and correlations do not establish statistical significance or causation.",
        "",
        "## Overall charges",
        "",
        f"- Mean: **{_fmt(float(overall['mean']))}**",
        f"- Median: **{_fmt(float(overall['median']))}**",
        f"- Minimum: **{_fmt(float(overall['min']))}**",
        f"- Maximum: **{_fmt(float(overall['max']))}**",
        f"- Standard deviation: **{_fmt(float(overall['std']))}**",
        "",
        "The mean and median summarize different parts of a right-skewed cost distribution. The mean is sensitive to high-cost records; the median describes the middle policy. These are descriptive planning references, not premium or claims forecasts.",
        "",
        "![Recorded charge distribution](figures/01_charge_distribution.png)",
        "",
        "## Business-question EDA findings",
        "",
        "### 1. Gender and charges",
        "",
        f"{_markdown_table(by_sex, 'sex')}",
        "",
        "The table describes observed charges by recorded sex. It does not establish that sex causes the difference or justifies eligibility restrictions or sex-based pricing. A fairness and regulatory review is required before any use in decisions.",
        "",
        "![Charges by sex](figures/03_charges_by_sex.png)",
        "",
        "### 2. Average, median, minimum, and maximum charges",
        "",
        f"The overall values are reported above. Their spread indicates substantial variation in recorded charges; high values are retained and should be examined rather than discarded automatically.",
        "",
        "### 3. Region and charges",
        "",
        _markdown_table(by_region, "region"),
        "",
        "Regional differences may reflect customer mix, provider access, or other factors. The descriptive comparison alone does not justify regional pricing or separate products.",
        "",
        "![Charges by region](figures/04_charges_by_region.png)",
        "",
        "### 4. Number of children and charges",
        "",
        _markdown_table(by_children, "children"),
        "",
        "The group table shows recorded charges by the supplied children count. It is an association and does not by itself indicate that dependents drive expenditure.",
        "",
        "![Charges by number of children](figures/05_charges_by_children.png)",
        "",
        "### 5. BMI and charges",
        "",
        f"Pearson correlation between BMI and recorded charges is **{pearson_bmi:.3f}**; Spearman rank correlation is **{spearman_bmi:.3f}**. The values summarize linear and monotonic association, respectively; they do not imply causality or a clinically meaningful relationship.",
        "",
        _markdown_table(by_bmi, "bmi_category"),
        "",
        "The BMI groups are descriptive population bands, not diagnoses. A potential relationship should be evaluated with confounder adjustment and fairness/privacy review before use in a wellness programme.",
        "",
        "![BMI and charges](figures/08_bmi_vs_charges.png)",
        "",
        "![Charges by BMI category](figures/09_charges_by_bmi_category.png)",
        "",
        "### 6. Smoking status and charges",
        "",
        _markdown_table(by_smoker, "smoker"),
        "",
        "The observed smoker/non-smoker comparison is descriptive. It does not alone establish causal effect or determine responsible underwriting; significance, confounding, fairness, and applicable rules require separate assessment.",
        "",
        "![Charges by smoking status](figures/06_charges_by_smoking_status.png)",
        "",
        "### 7. Age and charges",
        "",
        f"Pearson correlation between age and recorded charges is **{pearson_age:.3f}**. The scatter and binned-median line show the observed pattern without asserting that age alone explains expenditure.",
        "",
        "![Age and charges](figures/07_age_vs_charges.png)",
        "",
        "### 8. BMI-based wellness discount opportunities",
        "",
        "BMI bands and the continuous BMI relationship can help frame a follow-up analysis, but this EDA does not support introducing a BMI-only discount. BMI is an incomplete health measure, observed differences may be confounded, and the data contain no wellness participation or intervention outcomes. Consider voluntary, privacy-preserving wellness support with incentives tied to participation or access, subject to fairness and regulatory review, rather than penalizing individuals based on BMI.",
        "",
        "## Distribution and correlation views",
        "",
        "![Age and BMI distributions](figures/02_age_and_bmi_distributions.png)",
        "",
        "![Numeric correlation heatmap](figures/10_numeric_correlation_heatmap.png)",
        "",
        "![Mean charge comparison overview](figures/11_mean_charge_comparison_overview.png)",
        "",
        "## Limitations and next step",
        "",
        "The data are observational and contain one cross-sectional record per policy. No provider, utilization, medical history, policy design, or time dimension is supplied. Phase 4 should test selected group differences with appropriate inferential methods and effect sizes, while distinguishing statistical association from business or causal impact.",
    ]
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    results = run_eda()
    print(f"EDA complete for {results['records']:,} rows.")
    print(f"Figures saved in {FIGURE_DIR.relative_to(PROJECT_ROOT)}")
    print(f"Report saved to {REPORT_PATH.relative_to(PROJECT_ROOT)}")
