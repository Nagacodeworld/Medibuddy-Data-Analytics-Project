"""Prepare an identifier-free CSV and documentation inputs for Power BI."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "medibuddy_cleaned.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "medibuddy_powerbi.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"
METADATA_PATH = PROJECT_ROOT / "models" / "model_metadata.json"
FEATURES = ["age", "sex", "bmi", "children", "smoker", "region"]
TARGET = "charges_inr"


def export_powerbi_data() -> pd.DataFrame:
    """Export clean analytical rows with no policy identifier."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Cleaned data not found: {DATA_PATH}")
    if not MODEL_PATH.is_file() or not METADATA_PATH.is_file():
        raise FileNotFoundError("Run Phase 5 first to create the fitted model and metadata.")
    data = pd.read_csv(DATA_PATH)
    required = set(FEATURES + [TARGET, "age_group", "bmi_category"])
    missing = sorted(required - set(data.columns))
    if missing:
        raise ValueError(f"Cleaned dataset is missing required Power BI fields: {missing}")

    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    if metadata.get("train_test_split", {}).get("random_state") != 42:
        raise ValueError("Saved model metadata does not match expected random_state=42 split.")
    model = joblib.load(MODEL_PATH)
    X = data[FEATURES].copy()
    y = data[TARGET].astype(float).copy()
    _, X_test, _, _ = train_test_split(X, y, test_size=0.20, random_state=42)

    output_columns = ["age", "sex", "bmi", "children", "smoker", "region", TARGET, "age_group", "bmi_category"]
    bi_data = data[output_columns].copy()
    bi_data["is_test_set"] = 0
    bi_data["predicted_charges_inr"] = np.nan
    bi_data.loc[X_test.index, "is_test_set"] = 1
    bi_data.loc[X_test.index, "predicted_charges_inr"] = model.predict(X_test)
    bi_data["residual_inr"] = np.nan
    bi_data["absolute_error_inr"] = np.nan
    test_rows = bi_data["is_test_set"].eq(1)
    bi_data.loc[test_rows, "residual_inr"] = (
        bi_data.loc[test_rows, TARGET] - bi_data.loc[test_rows, "predicted_charges_inr"]
    )
    bi_data.loc[test_rows, "absolute_error_inr"] = bi_data.loc[test_rows, "residual_inr"].abs()
    if "policy_no" in bi_data.columns:
        raise ValueError("Policy identifier must not be included in the Power BI export.")
    if bi_data["predicted_charges_inr"].notna().sum() != len(X_test):
        raise ValueError("Prediction export row count does not match held-out test size.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bi_data.to_csv(OUTPUT_PATH, index=False, float_format="%.8f")
    return bi_data


if __name__ == "__main__":
    exported = export_powerbi_data()
    test_n = int(exported["is_test_set"].sum())
    print(f"Exported {len(exported):,} identifier-free rows to {OUTPUT_PATH.relative_to(PROJECT_ROOT)}")
    print(f"Held-out test prediction rows: {test_n}")
    print(f"Columns: {', '.join(exported.columns)}")
