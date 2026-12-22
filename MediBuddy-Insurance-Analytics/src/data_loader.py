"""Read and safely integrate the supplied MediBuddy Excel workbooks.

This module does not modify source files or print policy-level information.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PERSONAL_FILE = RAW_DIR / "Medibuddy_personal_details.xlsx"
PRICE_FILE = RAW_DIR / "Medibuddy_insurance_prices.xlsx"
PERSONAL_SHEET = "Sheet1"
PRICE_SHEET = "Medibuddy Insurance Data Price "
KEY = "Policy no."


def load_source_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the two raw sheets, preserving their original column labels."""
    for path in (PERSONAL_FILE, PRICE_FILE):
        if not path.is_file():
            raise FileNotFoundError(f"Expected source workbook not found: {path}")

    personal = pd.read_excel(PERSONAL_FILE, sheet_name=PERSONAL_SHEET)
    prices = pd.read_excel(PRICE_FILE, sheet_name=PRICE_SHEET)
    return personal, prices


def _column_summary(frame: pd.DataFrame) -> list[dict[str, Any]]:
    """Summarize schema and completeness without exposing cell values."""
    return [
        {
            "column": str(column),
            "dtype": str(frame[column].dtype),
            "non_missing": int(frame[column].notna().sum()),
            "missing": int(frame[column].isna().sum()),
            "unique_non_missing": int(frame[column].nunique(dropna=True)),
        }
        for column in frame.columns
    ]


def inspect_data(
    personal: pd.DataFrame, prices: pd.DataFrame
) -> dict[str, Any]:
    """Return schema, quality counts, and join diagnostics (no key values)."""
    result: dict[str, Any] = {"sheets": {}}
    for name, frame in (("personal_details", personal), ("insurance_prices", prices)):
        result["sheets"][name] = {
            "rows": int(len(frame)),
            "columns": int(len(frame.columns)),
            "column_summary": _column_summary(frame),
            "duplicate_rows": int(frame.duplicated().sum()),
        }

    for name, frame in (("personal_details", personal), ("insurance_prices", prices)):
        if KEY not in frame.columns:
            raise ValueError(f"Required join key {KEY!r} missing from {name}.")

    left = personal[KEY]
    right = prices[KEY]
    result["join"] = {
        "key": KEY,
        "left_key_missing": int(left.isna().sum()),
        "right_key_missing": int(right.isna().sum()),
        "left_key_duplicates": int(left.duplicated().sum()),
        "right_key_duplicates": int(right.duplicated().sum()),
        "matched_keys": int(left.dropna().isin(right.dropna()).sum()),
        "left_only_keys": int((~left.dropna().isin(right.dropna())).sum()),
        "right_only_keys": int((~right.dropna().isin(left.dropna())).sum()),
    }
    return result


def merge_source_data(
    personal: pd.DataFrame, prices: pd.DataFrame
) -> pd.DataFrame:
    """Join by policy number, enforcing one-to-one cardinality."""
    if personal[KEY].isna().any() or prices[KEY].isna().any():
        raise ValueError("Cannot merge: policy number contains missing values.")
    if personal[KEY].duplicated().any() or prices[KEY].duplicated().any():
        raise ValueError("Cannot merge: policy number is not unique in both files.")

    merged = personal.merge(
        prices,
        on=KEY,
        how="outer",
        validate="one_to_one",
        indicator=True,
        suffixes=("_personal", "_price"),
    )
    unmatched = int(merged["_merge"].ne("both").sum())
    if unmatched:
        raise ValueError(f"Join validation failed: {unmatched} unmatched policies.")
    return merged.drop(columns="_merge")


def main() -> None:
    """Print a privacy-safe inspection summary for command-line use."""
    personal, prices = load_source_data()
    report = inspect_data(personal, prices)
    integrated = merge_source_data(personal, prices)
    print("Workbook inspection (policy-level values omitted)")
    for sheet, details in report["sheets"].items():
        print(f"\n{sheet}: {details['rows']} rows x {details['columns']} columns")
        print(pd.DataFrame(details["column_summary"]).to_string(index=False))
        print(f"Duplicate full rows: {details['duplicate_rows']}")
    print(f"\nJoin diagnostics: {report['join']}")
    print(f"Validated merged rows: {len(integrated)}")


if __name__ == "__main__":
    main()
