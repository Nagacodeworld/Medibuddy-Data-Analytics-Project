"""Inferential and multivariable analysis for the observed insurance dataset.

All results are associational. Welch tests compare two independent groups;
Kruskal-Wallis tests compare skewed multi-group outcomes; OLS uses HC3 robust
standard errors. FDR corrections are applied within clearly defined families.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "medibuddy_cleaned.csv"
REPORT_PATH = PROJECT_ROOT / "reports" / "statistical_analysis_report.md"
SUMMARY_PATH = PROJECT_ROOT / "reports" / "statistical_analysis_summary.json"
TESTS_PATH = PROJECT_ROOT / "reports" / "statistical_tests.csv"
COEFFICIENTS_PATH = PROJECT_ROOT / "reports" / "regression_coefficients.csv"
Y = "charges_inr"


def _bh_adjust(p_values: list[float]) -> list[float]:
    """Benjamini-Hochberg adjusted p-values, in original order."""
    p = np.asarray(p_values, dtype=float)
    m = len(p)
    order = np.argsort(p)
    ranked = p[order] * m / np.arange(1, m + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    adjusted = np.empty(m, dtype=float)
    adjusted[order] = np.minimum(ranked, 1.0)
    return adjusted.tolist()


def _corr_result(x: pd.Series, y: pd.Series, method: str) -> dict:
    if method == "pearson":
        result = stats.pearsonr(x, y)
        r, p = float(result.statistic), float(result.pvalue)
        z = np.arctanh(np.clip(r, -0.999999999, 0.999999999))
        se = 1 / np.sqrt(len(x) - 3)
        ci = [float(np.tanh(z - 1.96 * se)), float(np.tanh(z + 1.96 * se))]
    else:
        result = stats.spearmanr(x, y)
        r, p, ci = float(result.statistic), float(result.pvalue), None
    return {"method": method, "n": int(len(x)), "coefficient": r, "p_value": p, "ci_95": ci}


def _welch(data: pd.DataFrame, column: str, group_a: str, group_b: str) -> dict:
    a = data.loc[data[column].astype(str).eq(group_a), Y].to_numpy(dtype=float)
    b = data.loc[data[column].astype(str).eq(group_b), Y].to_numpy(dtype=float)
    test = stats.ttest_ind(a, b, equal_var=False)
    va, vb = a.var(ddof=1), b.var(ddof=1)
    se2 = va / len(a) + vb / len(b)
    df = se2**2 / ((va / len(a))**2 / (len(a) - 1) + (vb / len(b))**2 / (len(b) - 1))
    difference = float(a.mean() - b.mean())  # A minus B
    se = float(np.sqrt(se2))
    margin = float(stats.t.ppf(0.975, df) * se)
    pooled_sd = float(np.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2)))
    return {
        "test": "Welch independent-samples t-test",
        "variable": column,
        "comparison": f"{group_a} minus {group_b}",
        "group_a": group_a,
        "group_b": group_b,
        "n_a": int(len(a)),
        "n_b": int(len(b)),
        "mean_a": float(a.mean()),
        "mean_b": float(b.mean()),
        "estimate": difference,
        "estimate_label": "mean difference (A minus B), INR",
        "ci_95_low": difference - margin,
        "ci_95_high": difference + margin,
        "statistic": float(test.statistic),
        "df": float(df),
        "p_value": float(test.pvalue),
        "effect_size": difference / pooled_sd if pooled_sd else float("nan"),
        "effect_size_name": "Cohen's d (pooled SD)",
    }


def _kruskal(data: pd.DataFrame, column: str) -> dict:
    groups = [(str(level), frame[Y].to_numpy(dtype=float)) for level, frame in data.groupby(column, observed=True)]
    test = stats.kruskal(*(values for _, values in groups))
    n, k = len(data), len(groups)
    epsilon_sq = max(0.0, float((test.statistic - k + 1) / (n - k)))
    return {
        "test": "Kruskal-Wallis H test",
        "variable": column,
        "comparison": "all observed groups",
        "groups": {name: int(len(values)) for name, values in groups},
        "statistic": float(test.statistic),
        "df": int(k - 1),
        "p_value": float(test.pvalue),
        "effect_size": epsilon_sq,
        "effect_size_name": "epsilon-squared (rank-based omnibus)",
    }


def _robust_ols(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    numeric = data[["age", "bmi", "children"]].astype(float)
    categorical = pd.get_dummies(data[["sex", "smoker", "region"]].astype(str), drop_first=True, dtype=float)
    x_frame = pd.concat([numeric, categorical], axis=1)
    x_names = ["intercept", *x_frame.columns.tolist()]
    x = np.column_stack([np.ones(len(x_frame)), x_frame.to_numpy(dtype=float)])
    y = data[Y].to_numpy(dtype=float)
    n, p = x.shape
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ x.T @ y
    residuals = y - x @ beta
    leverage = np.einsum("ij,jk,ik->i", x, xtx_inv, x)
    adjusted_residuals = residuals / np.maximum(1.0 - leverage, 1e-12)
    meat = x.T @ (x * (adjusted_residuals**2)[:, None])
    covariance = xtx_inv @ meat @ xtx_inv
    se = np.sqrt(np.diag(covariance))
    dof = n - p
    t_values = beta / se
    p_values = 2 * stats.t.sf(np.abs(t_values), df=dof)
    critical = stats.t.ppf(0.975, df=dof)
    q_values = _bh_adjust(p_values[1:].tolist())
    coefficient_table = pd.DataFrame({
        "term": x_names,
        "coefficient_inr": beta,
        "hc3_standard_error": se,
        "t_statistic": t_values,
        "p_value": p_values,
        "ci_95_low": beta - critical * se,
        "ci_95_high": beta + critical * se,
        "p_value_bh": [np.nan, *q_values],
    })
    ss_total = float(np.sum((y - y.mean()) ** 2))
    ss_resid = float(np.sum(residuals**2))
    r2 = 1 - ss_resid / ss_total
    model = {
        "n": int(n),
        "predictor_terms_including_intercept": int(p),
        "r_squared": float(r2),
        "adjusted_r_squared": float(1 - (1 - r2) * (n - 1) / dof),
        "residual_rmse_inr": float(np.sqrt(ss_resid / n)),
        "covariance": "HC3 heteroskedasticity-robust",
        "outcome_scale": "original INR scale",
        "categorical_reference_levels": {"sex": "female", "smoker": "no", "region": "northeast"},
    }
    return coefficient_table, model


def _test_table(results: list[dict]) -> pd.DataFrame:
    for family in ("Welch independent-samples t-test", "Kruskal-Wallis H test"):
        indices = [i for i, row in enumerate(results) if row["test"] == family]
        adjusted = _bh_adjust([results[i]["p_value"] for i in indices])
        for i, q in zip(indices, adjusted):
            results[i]["p_value_bh"] = q
    return pd.DataFrame(results)


def run_statistical_analysis() -> dict:
    """Run descriptive, correlation, group, and robust regression analyses."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {DATA_PATH}")
    data = pd.read_csv(DATA_PATH)
    needed = {"age", "sex", "bmi", "children", "smoker", "region", "age_group", "bmi_category", Y}
    missing = sorted(needed - set(data.columns))
    if missing:
        raise ValueError(f"Missing required statistical-analysis fields: {missing}")

    numeric = data[["age", "bmi", "children", Y]]
    descriptive = numeric.describe(percentiles=[0.25, 0.5, 0.75]).to_dict()
    categorical_counts = {column: {str(k): int(v) for k, v in data[column].value_counts().sort_index().items()}
                          for column in ["sex", "smoker", "region", "children", "age_group", "bmi_category"]}

    correlations = []
    for field in ["age", "bmi", "children"]:
        correlations.append({"predictor": field, "outcome": Y, **_corr_result(data[field], data[Y], "pearson")})
        correlations.append({"predictor": field, "outcome": Y, **_corr_result(data[field], data[Y], "spearman")})
    for method in ("pearson", "spearman"):
        indices = [i for i, result in enumerate(correlations) if result["method"] == method]
        for i, q in zip(indices, _bh_adjust([correlations[i]["p_value"] for i in indices])):
            correlations[i]["p_value_bh"] = q

    tests = [
        _welch(data, "sex", "male", "female"),
        _welch(data, "smoker", "yes", "no"),
        _kruskal(data, "region"),
        _kruskal(data, "children"),
        _kruskal(data, "bmi_category"),
        _kruskal(data, "age_group"),
    ]
    tests_frame = _test_table(tests)
    coefficients, model = _robust_ols(data)

    summary = {
        "records": int(len(data)),
        "descriptive_statistics": descriptive,
        "categorical_counts": categorical_counts,
        "correlations": correlations,
        "group_tests": tests,
        "multivariable_ols_hc3": model,
        "interpretation": "Observational associations only; results do not establish causation.",
        "multiple_testing": "Benjamini-Hochberg false-discovery-rate correction applied within correlation, Welch-test, Kruskal-Wallis, and regression coefficient families.",
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    tests_frame.to_csv(TESTS_PATH, index=False)
    coefficients.to_csv(COEFFICIENTS_PATH, index=False)

    lines = [
        "# Statistical analysis",
        "",
        f"**Records analyzed:** {len(data):,}. The outcome is `charges_inr`, reported as the source calls it: charges in INR. Whether it means premiums, claims, or other expenditure is unspecified.",
        "All results are observational associations. Statistical significance does not establish causation or imply that a variable should determine eligibility or pricing.",
        "",
        "## Descriptive statistics",
        "",
        "| Field | n | Mean | SD | Min | Q1 | Median | Q3 | Max |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for field in numeric.columns:
        s = numeric[field]
        lines.append(f"| {field} | {s.count()} | {s.mean():,.3f} | {s.std():,.3f} | {s.min():,.3f} | {s.quantile(.25):,.3f} | {s.median():,.3f} | {s.quantile(.75):,.3f} | {s.max():,.3f} |")
    lines += ["", "## Pearson and Spearman correlations", "", "Pearson summarizes linear association; Spearman summarizes monotonic rank association. `q` is BH adjusted within each correlation family.", "",
              "| Predictor | Method | Coefficient | p-value | BH q-value | 95% CI (Pearson only) |", "|---|---|---:|---:|---:|---|"]
    for row in correlations:
        ci = "—" if row["ci_95"] is None else f"[{row['ci_95'][0]:.3f}, {row['ci_95'][1]:.3f}]"
        lines.append(f"| {row['predictor']} | {row['method']} | {row['coefficient']:.3f} | {row['p_value']:.3g} | {row['p_value_bh']:.3g} | {ci} |")

    lines += ["", "## Group comparisons", "", "Welch tests compare independent two-group means without assuming equal variances. Kruskal-Wallis tests assess rank distributions across multi-level groups, appropriate for skewed charges. Omnibus tests do not identify which pairs differ. `q` adjusts within each test family.", "",
              "| Test | Group comparison | Estimate / statistic | Effect size | p-value | BH q-value | 95% CI for mean difference |", "|---|---|---:|---:|---:|---:|---|"]
    for row in tests:
        if row["test"].startswith("Welch"):
            estimate = f"{row['estimate']:,.2f} INR"
            effect = f"Cohen's d {row['effect_size']:.3f}"
            ci = f"[{row['ci_95_low']:,.2f}, {row['ci_95_high']:,.2f}]"
        else:
            estimate = f"H={row['statistic']:.3f}, df={row['df']}"
            effect = f"epsilon² {row['effect_size']:.3f}"
            ci = "—"
        lines.append(f"| {row['test']} | {row['variable']}: {row['comparison']} | {estimate} | {effect} | {row['p_value']:.3g} | {row['p_value_bh']:.3g} | {ci} |")
    lines += ["", "### Group-test interpretation", ""]
    for row in tests:
        status = "BH-adjusted q < 0.05" if row["p_value_bh"] < 0.05 else "not below BH-adjusted 0.05"
        if row["test"].startswith("Welch"):
            lines.append(f"- **{row['variable']} ({row['comparison']}):** mean difference {row['estimate']:,.2f} INR, 95% CI [{row['ci_95_low']:,.2f}, {row['ci_95_high']:,.2f}], Cohen's d={row['effect_size']:.3f}; {status}.")
        else:
            lines.append(f"- **{row['variable']}:** omnibus H={row['statistic']:.3f}, epsilon²={row['effect_size']:.3f}; {status}. This does not establish which group pairs differ.")

    lines += ["", "## Multivariable linear regression", "",
              "An additive OLS model estimates conditional associations with charges on the original INR scale. HC3 heteroskedasticity-robust standard errors and confidence intervals are used. Continuous-term coefficients are per one-unit increase; indicator coefficients are relative to female, non-smoker, and northeast reference categories. BH q-values adjust the non-intercept coefficient tests.", "",
              f"- n={model['n']}; R²={model['r_squared']:.3f}; adjusted R²={model['adjusted_r_squared']:.3f}; in-sample residual RMSE={model['residual_rmse_inr']:,.2f} INR.",
              "- These are adjusted associations, not causal effects. In-sample fit is not an independent prediction evaluation.", "",
              "| Term | Coefficient (INR) | HC3 SE | 95% CI | p-value | BH q-value |", "|---|---:|---:|---:|---:|---:|"]
    for _, row in coefficients.iterrows():
        q = "—" if pd.isna(row["p_value_bh"]) else f"{row['p_value_bh']:.3g}"
        lines.append(f"| {row['term']} | {row['coefficient_inr']:,.2f} | {row['hc3_standard_error']:,.2f} | [{row['ci_95_low']:,.2f}, {row['ci_95_high']:,.2f}] | {row['p_value']:.3g} | {q} |")
    coefficient_index = coefficients.set_index("term")
    lines += [
        "",
        "### Interpretation of adjusted associations",
        "",
        f"- The unadjusted sex mean difference is statistically detectable after the specified correction but small in standardized magnitude (Cohen's d={tests[0]['effect_size']:.3f}). In the multivariable model, the male coefficient is {coefficient_index.loc['sex_male', 'coefficient_inr']:,.2f} INR (BH q={coefficient_index.loc['sex_male', 'p_value_bh']:.3g}), so the observed unadjusted difference does not persist as a detectable conditional association in this model.",
        f"- The smoker/non-smoker mean difference is large in this sample, and the adjusted smoker coefficient remains {coefficient_index.loc['smoker_yes', 'coefficient_inr']:,.2f} INR (BH q={coefficient_index.loc['smoker_yes', 'p_value_bh']:.3g}). This is an association; the observational data do not establish a causal effect.",
        f"- Age, BMI, and children have positive adjusted coefficients in the specified model. The age-group omnibus effect is larger than the child-count and BMI-category omnibus effects (epsilon-squared {tests[5]['effect_size']:.3f}, {tests[3]['effect_size']:.3f}, and {tests[4]['effect_size']:.3f}, respectively).",
        f"- The region omnibus test is not below the BH-adjusted 0.05 threshold (q={tests[2]['p_value_bh']:.3g}); the region indicator coefficients also do not meet the BH-adjusted threshold in this model.",
        "- BMI category differences and a positive adjusted BMI coefficient do not establish that BMI-based discounts improve health or expenditure. The analysis has no intervention or wellness participation data and does not support BMI-only incentives.",
    ]
    lines += ["", "## Assumptions and limitations", "",
              "- Records are treated as independent; the supplied data do not identify household or provider clustering.",
              "- Robust standard errors address heteroskedasticity in coefficient uncertainty, not nonlinear functional form, omitted variables, measurement error, or confounding.",
              "- Charges are right-skewed and the original-scale OLS model is a descriptive adjusted-mean model. A log-scale sensitivity analysis and residual diagnostics should be reviewed before interpretation as a model of conditional means.",
              "- Multiple-testing correction is applied within named test families; it does not remove all risks of selective analysis.",
              "- No result establishes that gender, BMI, age, smoking, region, or children cause expenditure. The data do not include medical utilization, policy design, provider access, or longitudinal observations.",
              "- Do not use these results alone to make eligibility or pricing decisions. BMI is not a complete measure of health; any wellness programme should be voluntary, privacy-preserving, and reviewed for fairness."]
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = run_statistical_analysis()
    print(f"Statistical analysis complete for {result['records']:,} records.")
    print(f"Report: {REPORT_PATH.relative_to(PROJECT_ROOT)}")
    print(f"Test table: {TESTS_PATH.relative_to(PROJECT_ROOT)}")
    print(f"HC3 regression coefficients: {COEFFICIENTS_PATH.relative_to(PROJECT_ROOT)}")
