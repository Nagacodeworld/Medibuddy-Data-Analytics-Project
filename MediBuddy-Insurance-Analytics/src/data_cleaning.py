"""Reproducible Phase 2 cleaning and data-quality reporting.

The source workbooks are read only. Exact duplicate source rows are removed
with counts reported; conflicting duplicate policy keys and invalid required
values stop the run rather than being silently imputed or discarded.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

try:
    from .data_loader import PERSONAL_FILE, PRICE_FILE, PERSONAL_SHEET, PRICE_SHEET
except ImportError:  # direct execution: python src/data_cleaning.py
    from data_loader import PERSONAL_FILE, PRICE_FILE, PERSONAL_SHEET, PRICE_SHEET


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_CSV = PROJECT_ROOT / "data" / "processed" / "medibuddy_cleaned.csv"
REPORT_JSON = PROJECT_ROOT / "reports" / "data_quality_report.json"
REPORT_MD = PROJECT_ROOT / "reports" / "data_quality_report.md"
KEY = "policy_no"

EXPECTED_CATEGORIES = {
    "sex": {"female", "male"},
    "smoker": {"yes", "no"},
    "region": {"southwest", "southeast", "northwest", "northeast"},
}
NUMERIC_RANGES = {
    # Broad validity guardrails; not claims of clinical or business eligibility.
    "age": (18, 100),
    "bmi": (0.01, 100),
    "children": (0, 30),
    "charges_inr": (0, None),
}


def standardize_column_name(value: Any) -> str:
    """Map a source header to lowercase snake_case."""
    text = re.sub(r"[^a-zA-Z0-9]+", "_", str(value).strip().lower())
    standardized = re.sub(r"_+", "_", text).strip("_")
    # INR is the currency code, not a separate semantic word in this field.
    return {"charges_in_inr": "charges_inr"}.get(standardized, standardized)


def _standardize_frame(frame: pd.DataFrame, source_name: str) -> tuple[pd.DataFrame, int]:
    cleaned = frame.copy()
    cleaned.columns = [standardize_column_name(column) for column in cleaned.columns]
    if len(set(cleaned.columns)) != len(cleaned.columns):
        raise ValueError(f"Duplicate column names after standardizing {source_name} headers.")
    key = "policy_no"
    if key not in cleaned:
        raise ValueError(f"Required policy_no key missing from {source_name}.")
    if cleaned[key].notna().any():
        cleaned[key] = cleaned[key].astype("string").str.strip()
    before = len(cleaned)
    cleaned = cleaned.drop_duplicates(keep="first").copy()
    return cleaned, before - len(cleaned)


def _validate_required_values(data: pd.DataFrame) -> dict[str, Any]:
    """Validate values; return aggregate numeric and categorical diagnostics."""
    required = ["policy_no", "age", "sex", "bmi", "children", "smoker", "region", "charges_inr"]
    missing_columns = sorted(set(required) - set(data.columns))
    if missing_columns:
        raise ValueError(f"Required columns missing after merge: {missing_columns}")

    missing_by_column = data[required].isna().sum().astype(int).to_dict()
    if any(missing_by_column.values()):
        raise ValueError(f"Required values are missing; no imputation was applied: {missing_by_column}")
    if data[KEY].astype("string").str.strip().eq("").any():
        raise ValueError("Blank policy_no values are not allowed.")

    numeric_columns = list(NUMERIC_RANGES)
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[numeric_columns].isna().any().any():
        raise ValueError("Non-numeric values found in required numeric fields.")
    if not np.isfinite(data[numeric_columns].to_numpy(dtype=float)).all():
        raise ValueError("Infinite numeric values found in required numeric fields.")

    range_report: dict[str, dict[str, Any]] = {}
    invalid_values: dict[str, int] = {}
    for column, (lower, upper) in NUMERIC_RANGES.items():
        invalid = data[column].lt(lower)
        if upper is not None:
            invalid |= data[column].gt(upper)
        invalid_values[column] = int(invalid.sum())
        range_report[column] = {
            "observed_min": float(data[column].min()),
            "observed_max": float(data[column].max()),
            "validation_range": [lower, upper],
            "invalid_count": int(invalid.sum()),
        }
    if any(invalid_values.values()):
        raise ValueError(f"Values outside documented validation ranges: {invalid_values}")
    if not np.allclose(data["children"], np.round(data["children"])):
        raise ValueError("children contains fractional values.")

    categories: dict[str, dict[str, Any]] = {}
    invalid_categories: dict[str, list[str]] = {}
    for column, allowed in EXPECTED_CATEGORIES.items():
        data[column] = data[column].astype("string").str.strip().str.lower()
        values = set(data[column].dropna().unique().tolist())
        invalid = sorted(values - allowed)
        categories[column] = {
            "observed_values": sorted(values),
            "allowed_values": sorted(allowed),
            "invalid_values": invalid,
        }
        if invalid:
            invalid_categories[column] = invalid
    if invalid_categories:
        raise ValueError(f"Unexpected categorical values: {invalid_categories}")

    data["age"] = data["age"].astype("int64")
    data["children"] = data["children"].astype("int64")
    data["sex"] = data["sex"].astype("category")
    data["smoker"] = data["smoker"].astype("category")
    data["region"] = data["region"].astype("category")

    return {
        "missing_by_column": missing_by_column,
        "numeric_validation": range_report,
        "categorical_validation": categories,
    }


def _iqr_outliers(series: pd.Series) -> dict[str, Any]:
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    flagged = series.lt(lower) | series.gt(upper)
    return {
        "method": "1.5 x IQR fences",
        "q1": q1,
        "q3": q3,
        "lower_fence": float(lower),
        "upper_fence": float(upper),
        "flagged_count": int(flagged.sum()),
        "removed_count": 0,
    }


def _write_report(report: dict[str, Any]) -> None:
    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [
        "# MediBuddy data quality report",
        "",
        "Generated by `src/data_cleaning.py`. No policy-level values are included.",
        "",
        "## Integration and completeness",
        "",
        f"- Personal source rows: {report['sources']['personal_rows']}",
        f"- Price source rows: {report['sources']['price_rows']}",
        f"- Merged rows: {report['integration']['merged_rows']}",
        f"- Matched policy keys: {report['integration']['matched_keys']}",
        f"- Unmatched policy keys: {report['integration']['unmatched_keys']}",
        f"- Exact duplicate rows removed: {report['cleaning']['exact_duplicate_rows_removed']}",
        f"- Missing required values: {sum(report['validation']['missing_by_column'].values())}",
        "",
        "## Numeric validation",
        "",
        "| Field | Observed minimum | Observed maximum | Validation range | Invalid count |",
        "|---|---:|---:|---:|---:|",
    ]
    for column, item in report["validation"]["numeric_validation"].items():
        upper = "no upper bound" if item["validation_range"][1] is None else item["validation_range"][1]
        lines.append(
            f"| `{column}` | {item['observed_min']:.4f} | {item['observed_max']:.4f} | "
            f"[{item['validation_range'][0]}, {upper}] | {item['invalid_count']} |"
        )
    lines += ["", "## Categorical validation", ""]
    for column, item in report["validation"]["categorical_validation"].items():
        lines.append(
            f"- `{column}`: observed {', '.join(item['observed_values'])}; "
            f"invalid values: {len(item['invalid_values'])}."
        )
    lines += ["", "## Outlier review", "", "IQR flags are diagnostic only. No flagged observations were removed.", ""]
    for column, item in report["outliers"].items():
        lines.append(f"- `{column}`: {item['flagged_count']} rows flagged; 0 removed.")
    lines += [
        "",
        "## Derived categories and assumptions",
        "",
        "- Age groups: 18–29, 30–39, 40–49, 50–59, and 60+ years.",
        "- BMI categories: <18.5, 18.5–<25, 25–<30, and 30+ kg/m²; descriptive categories only, not diagnoses.",
        "- Age validation range 18–100, BMI (0, 100], and children 0–30 are broad data checks, not underwriting rules.",
        "- Source target `charges in INR` is retained as `charges_inr`; its meaning (premium, claim, or other expenditure) is not defined in the supplied files.",
        "- Missing required values stop processing; no imputation is performed.",
    ]
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def clean_and_export() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load, standardize, validate, categorize, report, and export the data."""
    personal_raw = pd.read_excel(PERSONAL_FILE, sheet_name=PERSONAL_SHEET)
    prices_raw = pd.read_excel(PRICE_FILE, sheet_name=PRICE_SHEET)
    personal, personal_dupes = _standardize_frame(personal_raw, "personal details")
    prices, prices_dupes = _standardize_frame(prices_raw, "insurance prices")

    for label, frame in (("personal details", personal), ("insurance prices", prices)):
        if frame[KEY].isna().any() or frame[KEY].duplicated().any():
            raise ValueError(f"{label}: policy_no must be complete and unique after exact-duplicate removal.")

    merged = personal.merge(
        prices,
        on=KEY,
        how="outer",
        validate="one_to_one",
        indicator=True,
        suffixes=("_personal", "_price"),
    )
    unmatched = int(merged["_merge"].ne("both").sum())
    matched = int(merged["_merge"].eq("both").sum())
    if unmatched:
        raise ValueError(f"One-to-one merge found {unmatched} unmatched policy keys; export stopped.")
    merged = merged.drop(columns="_merge")

    validation = _validate_required_values(merged)
    merged["age_group"] = pd.cut(
        merged["age"],
        bins=[18, 30, 40, 50, 60, np.inf],
        labels=["18-29", "30-39", "40-49", "50-59", "60+"],
        right=False,
        include_lowest=True,
    )
    merged["bmi_category"] = pd.cut(
        merged["bmi"],
        bins=[0, 18.5, 25, 30, np.inf],
        labels=["<18.5", "18.5-<25", "25-<30", "30+"],
        right=False,
        include_lowest=True,
    )
    if merged[["age_group", "bmi_category"]].isna().any().any():
        raise ValueError("Age or BMI values did not map to a derived category.")
    merged["age_group"] = merged["age_group"].astype("category")
    merged["bmi_category"] = merged["bmi_category"].astype("category")

    outliers = {column: _iqr_outliers(merged[column]) for column in ["age", "bmi", "charges_inr"]}
    report: dict[str, Any] = {
        "sources": {"personal_rows": len(personal_raw), "price_rows": len(prices_raw)},
        "integration": {
            "key": KEY,
            "validation": "one_to_one",
            "matched_keys": matched,
            "unmatched_keys": unmatched,
            "merged_rows": len(merged),
        },
        "cleaning": {
            "exact_duplicate_rows_removed": int(personal_dupes + prices_dupes),
            "personal_exact_duplicates_removed": int(personal_dupes),
            "price_exact_duplicates_removed": int(prices_dupes),
            "column_standardization": "lowercase snake_case",
            "categorical_standardization": "trim whitespace and lowercase values",
            "imputation": "none; required missing values raise an error",
            "outlier_removal": "none",
        },
        "validation": validation,
        "outliers": outliers,
        "derived_categories": {
            "age_group_counts": {str(k): int(v) for k, v in merged["age_group"].value_counts().sort_index().items()},
            "bmi_category_counts": {str(k): int(v) for k, v in merged["bmi_category"].value_counts().sort_index().items()},
        },
        "output": str(OUTPUT_CSV.relative_to(PROJECT_ROOT)),
        "target_semantics": "The source label charges in INR does not define premium versus claim versus other expenditure.",
    }

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(OUTPUT_CSV, index=False)
    _write_report(report)
    return merged, report


if __name__ == "__main__":
    cleaned, quality_report = clean_and_export()
    print(f"Saved {len(cleaned)} cleaned rows to {OUTPUT_CSV.relative_to(PROJECT_ROOT)}")
    print(f"Saved quality report to {REPORT_MD.relative_to(PROJECT_ROOT)}")
    print("Outlier flags (none removed):", {k: v["flagged_count"] for k, v in quality_report["outliers"].items()})
