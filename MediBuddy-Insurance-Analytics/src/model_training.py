"""Leakage-safe tuning, comparison, test evaluation, and model artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, KFold, RandomizedSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor
try:
    from xgboost import XGBRegressor
    XGBOOST_IMPORT_ERROR = None
except Exception as exc:  # Native DLL may be blocked by host execution policy.
    XGBRegressor = None
    detail = str(exc).strip().splitlines()
    XGBOOST_IMPORT_ERROR = f"{type(exc).__name__}: {detail[-1] if detail else 'unavailable'}"


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "medibuddy_cleaned.csv"
MODEL_DIR = PROJECT_ROOT / "models"
FIGURE_DIR = PROJECT_ROOT / "reports" / "figures"
REPORT_DIR = PROJECT_ROOT / "reports"
TARGET = "charges_inr"
NUMERIC_FEATURES = ["age", "bmi", "children"]
CATEGORICAL_FEATURES = ["sex", "smoker", "region"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
RANDOM_STATE = 42


def _pipeline(model: Any, scale_numeric: bool = False) -> Pipeline:
    numeric_transformer = StandardScaler() if scale_numeric else "passthrough"
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_transformer, NUMERIC_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )
    return Pipeline([("preprocessor", preprocessor), ("model", model)])


def _searches() -> list[tuple[str, Any, dict, bool]]:
    """Return named estimator/search configurations. Tuning is CV-only."""
    linear = _pipeline(LinearRegression(), scale_numeric=True)
    linear_search = GridSearchCV(
        linear,
        {"model__fit_intercept": [True, False]},
        scoring={"mae": "neg_mean_absolute_error", "mse": "neg_mean_squared_error", "r2": "r2"},
        refit="mae",
        cv=KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE),
        n_jobs=1,
        return_train_score=False,
    )
    candidates = [
        ("Linear Regression", linear_search, None, True),
        ("Decision Tree", _pipeline(DecisionTreeRegressor(random_state=RANDOM_STATE)), {
            "model__max_depth": [None, 3, 4, 5, 6, 8, 10, 14],
            "model__min_samples_split": [2, 5, 10, 20],
            "model__min_samples_leaf": [1, 2, 4, 8, 12],
            "model__max_features": [1.0, 0.8, 0.6, None],
            "model__ccp_alpha": [0.0, 0.0001, 0.001, 0.01],
        }, False),
        ("Random Forest", _pipeline(RandomForestRegressor(random_state=RANDOM_STATE, n_jobs=1)), {
            "model__n_estimators": [150, 250, 400],
            "model__max_depth": [None, 4, 6, 8, 12],
            "model__min_samples_leaf": [1, 2, 4, 6],
            "model__max_features": [0.6, 0.8, 1.0],
            "model__max_samples": [0.7, 0.85, 1.0],
        }, False),
        ("Gradient Boosting", _pipeline(GradientBoostingRegressor(random_state=RANDOM_STATE)), {
            "model__n_estimators": [100, 150, 250, 350],
            "model__learning_rate": [0.02, 0.04, 0.06, 0.1],
            "model__max_depth": [1, 2, 3],
            "model__min_samples_leaf": [1, 2, 4, 6],
            "model__loss": ["huber", "squared_error"],
        }, False),
    ]
    if XGBRegressor is not None:
        candidates.append(("XGBoost", _pipeline(XGBRegressor(
            objective="reg:squarederror", random_state=RANDOM_STATE, n_jobs=1,
            tree_method="hist", verbosity=0,
        )), {
            "model__n_estimators": [150, 250, 400],
            "model__learning_rate": [0.02, 0.04, 0.06, 0.1],
            "model__max_depth": [2, 3, 4, 5],
            "model__min_child_weight": [1, 3, 5],
            "model__subsample": [0.7, 0.85, 1.0],
            "model__colsample_bytree": [0.7, 0.85, 1.0],
            "model__reg_lambda": [1, 5, 10],
        }, False))
    configured = []
    for name, estimator, params, is_grid in candidates:
        if is_grid:
            configured.append((name, estimator, {}, True))
        else:
            configured.append((name, estimator, params, False))
    return configured


def _build_random_search(estimator: Pipeline, params: dict, cv: KFold) -> RandomizedSearchCV:
    return RandomizedSearchCV(
        estimator,
        param_distributions=params,
        n_iter=12,
        scoring={"mae": "neg_mean_absolute_error", "mse": "neg_mean_squared_error", "r2": "r2"},
        refit="mae",
        cv=cv,
        random_state=RANDOM_STATE,
        n_jobs=1,
        return_train_score=False,
        error_score="raise",
    )


def _plot_results(comparison: pd.DataFrame, y_test: pd.Series, prediction: np.ndarray, residual: np.ndarray,
                  importance: pd.DataFrame, best_name: str) -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")
    order = comparison.sort_values("cv_mae_inr")
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.bar(order["model"], order["cv_mae_inr"], color="#2F6690", label="5-fold CV MAE")
    ax.scatter(order["model"], order["test_mae_inr"], color="#D95D39", marker="D", s=55, label="Held-out test MAE", zorder=3)
    ax.set(title="Tuned Model Comparison: Training CV and Held-Out Test", ylabel="MAE (INR)", xlabel="Model")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "12_model_comparison.png", dpi=170, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 7))
    ax.scatter(y_test, prediction, alpha=0.6, color="#2F6690", edgecolors="none")
    low, high = float(min(y_test.min(), prediction.min())), float(max(y_test.max(), prediction.max()))
    ax.plot([low, high], [low, high], color="#D95D39", linewidth=2, linestyle="--", label="Perfect prediction")
    ax.set(title=f"Actual vs Predicted Recorded Charges — {best_name}", xlabel="Actual charges (INR)", ylabel="Predicted charges (INR)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "13_actual_vs_predicted.png", dpi=170, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    axes[0].hist(residual, bins=28, color="#3A9D9B", edgecolor="white")
    axes[0].axvline(0, color="#D95D39", linestyle="--", linewidth=1.6)
    axes[0].set(title="Test Residual Distribution", xlabel="Residual: actual − predicted (INR)", ylabel="Test record count")
    axes[1].scatter(prediction, residual, alpha=0.6, color="#2F6690", edgecolors="none")
    axes[1].axhline(0, color="#D95D39", linestyle="--", linewidth=1.6)
    axes[1].set(title="Test Residuals vs Predicted", xlabel="Predicted charges (INR)", ylabel="Residual: actual − predicted (INR)")
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "14_test_residual_diagnostics.png", dpi=170, bbox_inches="tight")
    plt.close(fig)

    top = importance.sort_values("permutation_importance_mean", ascending=True).tail(8)
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.barh(top["feature"], top["permutation_importance_mean"], color="#3A9D9B")
    ax.set(title=f"Held-Out Permutation Importance — {best_name}", xlabel="Increase in test MAE when shuffled (INR)", ylabel="Input feature")
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "15_feature_importance.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def run_modeling() -> dict:
    """Tune all five regressors on train CV, then evaluate on the held-out test."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {DATA_PATH}")
    data = pd.read_csv(DATA_PATH)
    required = set(FEATURES + [TARGET])
    missing = sorted(required - set(data.columns))
    if missing:
        raise ValueError(f"Training data missing required fields: {missing}")
    X = data[FEATURES].copy()
    y = data[TARGET].astype(float).copy()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE,
    )
    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    fitted: dict[str, Any] = {}
    cv_rows: list[dict] = []
    searches = _searches()
    for name, estimator_or_grid, params, is_grid in searches:
        print(f"Tuning {name}...", flush=True)
        search = estimator_or_grid if is_grid else _build_random_search(estimator_or_grid, params, cv)
        search.fit(X_train, y_train)
        fitted[name] = search.best_estimator_
        cv_results = search.cv_results_
        index = int(search.best_index_)
        cv_rows.append({
            "model": name,
            "cv_mae_inr": float(-cv_results["mean_test_mae"][index]),
            "cv_mae_std_inr": float(cv_results["std_test_mae"][index]),
            "cv_mse_inr2": float(-cv_results["mean_test_mse"][index]),
            "cv_rmse_inr": float(np.sqrt(-cv_results["mean_test_mse"][index])),
            "cv_r2": float(cv_results["mean_test_r2"][index]),
            "best_params": search.best_params_,
        })

    # Model selection uses training-only five-fold CV MAE. Test results do not
    # participate in ranking or tuning.
    cv_frame = pd.DataFrame(cv_rows).sort_values("cv_mae_inr").reset_index(drop=True)
    best_name = str(cv_frame.iloc[0]["model"])
    best_pipeline = fitted[best_name]

    test_rows: list[dict] = []
    predictions_by_model: dict[str, np.ndarray] = {}
    for row in cv_frame.to_dict(orient="records"):
        name = row["model"]
        pred = fitted[name].predict(X_test)
        predictions_by_model[name] = pred
        mse = float(mean_squared_error(y_test, pred))
        test_rows.append({
            "model": name,
            "test_mae_inr": float(mean_absolute_error(y_test, pred)),
            "test_mse_inr2": mse,
            "test_rmse_inr": float(np.sqrt(mse)),
            "test_r2": float(r2_score(y_test, pred)),
        })
    comparison = cv_frame.merge(pd.DataFrame(test_rows), on="model", how="left")
    comparison["best_by_cv_mae"] = comparison["model"].eq(best_name)
    comparison.to_csv(REPORT_DIR / "model_comparison.csv", index=False)

    best_prediction = predictions_by_model[best_name]
    residual = y_test.to_numpy(dtype=float) - best_prediction
    perm = permutation_importance(
        best_pipeline, X_test, y_test, n_repeats=10, random_state=RANDOM_STATE,
        scoring="neg_mean_absolute_error", n_jobs=1,
    )
    importance = pd.DataFrame({
        "feature": FEATURES,
        "permutation_importance_mean": perm.importances_mean,
        "permutation_importance_std": perm.importances_std,
    }).sort_values("permutation_importance_mean", ascending=False).reset_index(drop=True)
    importance.to_csv(REPORT_DIR / "feature_importance.csv", index=False)
    _plot_results(comparison, y_test, best_prediction, residual, importance, best_name)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    best_model_path = MODEL_DIR / "best_model.joblib"
    prep_path = MODEL_DIR / "preprocessing_pipeline.joblib"
    joblib.dump(best_pipeline, best_model_path, compress=3)
    joblib.dump(best_pipeline.named_steps["preprocessor"], prep_path, compress=3)

    best_row = comparison.loc[comparison["model"].eq(best_name)].iloc[0]
    error_summary = {
        "mean_residual_inr": float(residual.mean()),
        "median_absolute_error_inr": float(np.median(np.abs(residual))),
        "p90_absolute_error_inr": float(np.quantile(np.abs(residual), 0.90)),
        "residual_sd_inr": float(np.std(residual, ddof=1)),
    }
    metadata = {
        "target": TARGET,
        "features": FEATURES,
        "train_test_split": {"test_size": 0.20, "random_state": RANDOM_STATE,
                             "train_rows": int(len(X_train)), "test_rows": int(len(X_test))},
        "cv": {"method": "5-fold shuffled KFold", "random_state": RANDOM_STATE,
               "selection_metric": "MAE", "selection_used_test": False},
        "best_model": best_name,
        "unavailable_models": ({"XGBoost": XGBOOST_IMPORT_ERROR} if XGBRegressor is None else {}),
        "best_params": json.loads(json.dumps(best_row["best_params"], default=str)),
        "best_test_metrics": {key: float(best_row[key]) for key in ["test_mae_inr", "test_mse_inr2", "test_rmse_inr", "test_r2"]},
        "test_residual_summary": error_summary,
        "model_artifact": str(best_model_path.relative_to(PROJECT_ROOT)),
        "full_preprocessing_pipeline_included_in_model_artifact": True,
        "feature_importance": importance.to_dict(orient="records"),
    }
    (MODEL_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    lines = [
        "# Machine learning model training and evaluation",
        "",
        f"Target: `{TARGET}` (source label: charges in INR; meaning is unspecified).",
        f"Rows: {len(data)}; train rows: {len(X_train)}; held-out test rows: {len(X_test)}. Split: 80:20, random_state={RANDOM_STATE}.",
        "Categorical fields use one-hot encoding and numerical fields are passed through a Scikit-learn ColumnTransformer. All learned preprocessing is inside each CV pipeline, so it is fitted within training folds and never on the test set.",
        "",
        "## Tuning and model selection",
        "",
        "Five-fold shuffled KFold CV runs only on the training partition. Linear Regression uses a small grid for intercept handling; the tree ensembles use randomized hyperparameter search (12 draws each). The final model is selected by lowest mean CV MAE. The test set is not used to select hyperparameters or rank the winner.",
        "The selected configuration's CV metrics are tuning-set estimates and may be optimistic after searching configurations; the independent held-out test results provide the primary generalization check.",
        "",
        "## Model comparison",
        "",
        "CV values summarize the selected configuration's five training folds. Test metrics are computed once after CV selection; comparison metrics are shown for transparency and do not change the selected model.",
        "",
        "| Model | CV MAE | CV MSE | CV RMSE | CV R² | Test MAE | Test MSE | Test RMSE | Test R² |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    if XGBRegressor is None:
        lines.insert(lines.index("## Model comparison"),
                     f"XGBoost was not run because its native library could not load in this environment: `{XGBOOST_IMPORT_ERROR}`. The host blocked the DLL; no XGBoost metrics are available.")
        lines.insert(lines.index("## Model comparison"), "")
    for _, row in comparison.iterrows():
        star = " **(selected)**" if row["model"] == best_name else ""
        lines.append(f"| {row['model']}{star} | {row['cv_mae_inr']:,.2f} | {row['cv_mse_inr2']:,.2f} | {row['cv_rmse_inr']:,.2f} | {row['cv_r2']:.4f} | {row['test_mae_inr']:,.2f} | {row['test_mse_inr2']:,.2f} | {row['test_rmse_inr']:,.2f} | {row['test_r2']:.4f} |")
    lines += [
        "",
        f"Selected model: **{best_name}**, based on training CV MAE of INR {best_row['cv_mae_inr']:,.2f}. Held-out test MAE is INR {best_row['test_mae_inr']:,.2f}, RMSE INR {best_row['test_rmse_inr']:,.2f}, and R² {best_row['test_r2']:.4f}. These are error metrics, not accuracy percentages.",
        "",
        "![Model comparison](figures/12_model_comparison.png)",
        "",
        "## Held-out test residual analysis",
        "",
        f"Residual is defined as actual minus predicted. Mean residual: INR {error_summary['mean_residual_inr']:,.2f}; median absolute error: INR {error_summary['median_absolute_error_inr']:,.2f}; 90th-percentile absolute error: INR {error_summary['p90_absolute_error_inr']:,.2f}.",
        "",
        "![Actual versus predicted](figures/13_actual_vs_predicted.png)",
        "",
        "![Residual diagnostics](figures/14_test_residual_diagnostics.png)",
        "",
        "## Feature importance",
        "",
        "Permutation importance is computed by shuffling each original input feature on the held-out set and measuring the resulting decrease in MAE skill. It describes this fitted model, is sensitive to correlated predictors, and is not a causal effect.",
        "",
        "![Permutation feature importance](figures/15_feature_importance.png)",
        "",
        "## Artifacts and limitations",
        "",
        "The full best pipeline, including preprocessing, is saved as `models/best_model.joblib`; a preprocessing-only artifact and metadata are saved alongside it. Data are a single observational sample, so performance may not transfer to future populations or settings. The target definition is unknown, and no claim/premium distinction can be inferred. Test scores are from one split and should not be interpreted as guaranteed future performance.",
    ]
    (REPORT_DIR / "model_performance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return metadata


if __name__ == "__main__":
    result = run_modeling()
    print(f"Selected: {result['best_model']}")
    print("Test metrics:", result["best_test_metrics"])
    print("Saved model:", result["model_artifact"])
