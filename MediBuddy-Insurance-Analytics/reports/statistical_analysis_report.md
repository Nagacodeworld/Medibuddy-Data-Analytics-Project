# Statistical analysis

**Records analyzed:** 1,338. The outcome is `charges_inr`, reported as the source calls it: charges in INR. Whether it means premiums, claims, or other expenditure is unspecified.
All results are observational associations. Statistical significance does not establish causation or imply that a variable should determine eligibility or pricing.

## Descriptive statistics

| Field | n | Mean | SD | Min | Q1 | Median | Q3 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| age | 1338 | 39.207 | 14.050 | 18.000 | 27.000 | 39.000 | 51.000 | 64.000 |
| bmi | 1338 | 30.663 | 6.098 | 15.960 | 26.296 | 30.400 | 34.694 | 53.130 |
| children | 1338 | 1.095 | 1.205 | 0.000 | 0.000 | 1.000 | 2.000 | 5.000 |
| charges_inr | 1338 | 13,270.422 | 12,110.011 | 1,121.874 | 4,740.287 | 9,382.033 | 16,639.913 | 63,770.428 |

## Pearson and Spearman correlations

Pearson summarizes linear association; Spearman summarizes monotonic rank association. `q` is BH adjusted within each correlation family.

| Predictor | Method | Coefficient | p-value | BH q-value | 95% CI (Pearson only) |
|---|---|---:|---:|---:|---|
| age | pearson | 0.299 | 4.89e-29 | 1.47e-28 | [0.249, 0.347] |
| age | spearman | 0.534 | 1.13e-99 | 3.39e-99 | — |
| bmi | pearson | 0.198 | 2.46e-13 | 3.69e-13 | [0.146, 0.249] |
| bmi | spearman | 0.119 | 1.19e-05 | 1.19e-05 | — |
| children | pearson | 0.068 | 0.0129 | 0.0129 | [0.014, 0.121] |
| children | spearman | 0.133 | 9.85e-07 | 1.48e-06 | — |

## Group comparisons

Welch tests compare independent two-group means without assuming equal variances. Kruskal-Wallis tests assess rank distributions across multi-level groups, appropriate for skewed charges. Omnibus tests do not identify which pairs differ. `q` adjusts within each test family.

| Test | Group comparison | Estimate / statistic | Effect size | p-value | BH q-value | 95% CI for mean difference |
|---|---|---:|---:|---:|---:|---|
| Welch independent-samples t-test | sex: male minus female | 1,387.17 INR | Cohen's d 0.115 | 0.0358 | 0.0358 | [91.86, 2,682.49] |
| Welch independent-samples t-test | smoker: yes minus no | 23,615.96 INR | Cohen's d 3.161 | 5.89e-103 | 1.18e-102 | [22,197.21, 25,034.71] |
| Kruskal-Wallis H test | region: all observed groups | H=4.734, df=3 | epsilon² 0.001 | 0.192 | 0.192 | — |
| Kruskal-Wallis H test | children: all observed groups | H=29.487, df=5 | epsilon² 0.018 | 1.86e-05 | 3.72e-05 | — |
| Kruskal-Wallis H test | bmi_category: all observed groups | H=16.683, df=3 | epsilon² 0.010 | 0.000821 | 0.00109 | — |
| Kruskal-Wallis H test | age_group: all observed groups | H=365.218, df=4 | epsilon² 0.271 | 9.07e-78 | 3.63e-77 | — |

### Group-test interpretation

- **sex (male minus female):** mean difference 1,387.17 INR, 95% CI [91.86, 2,682.49], Cohen's d=0.115; BH-adjusted q < 0.05.
- **smoker (yes minus no):** mean difference 23,615.96 INR, 95% CI [22,197.21, 25,034.71], Cohen's d=3.161; BH-adjusted q < 0.05.
- **region:** omnibus H=4.734, epsilon²=0.001; not below BH-adjusted 0.05. This does not establish which group pairs differ.
- **children:** omnibus H=29.487, epsilon²=0.018; BH-adjusted q < 0.05. This does not establish which group pairs differ.
- **bmi_category:** omnibus H=16.683, epsilon²=0.010; BH-adjusted q < 0.05. This does not establish which group pairs differ.
- **age_group:** omnibus H=365.218, epsilon²=0.271; BH-adjusted q < 0.05. This does not establish which group pairs differ.

## Multivariable linear regression

An additive OLS model estimates conditional associations with charges on the original INR scale. HC3 heteroskedasticity-robust standard errors and confidence intervals are used. Continuous-term coefficients are per one-unit increase; indicator coefficients are relative to female, non-smoker, and northeast reference categories. BH q-values adjust the non-intercept coefficient tests.

- n=1338; R²=0.751; adjusted R²=0.749; in-sample residual RMSE=6,041.68 INR.
- These are adjusted associations, not causal effects. In-sample fit is not an independent prediction evaluation.

| Term | Coefficient (INR) | HC3 SE | 95% CI | p-value | BH q-value |
|---|---:|---:|---:|---:|---:|
| intercept | -11,938.54 | 1,051.11 | [-14,000.55, -9,876.53] | 1.34e-28 | — |
| age | 256.86 | 11.96 | [233.39, 280.32] | 4.74e-88 | 1.9e-87 |
| bmi | 339.19 | 31.88 | [276.65, 401.73] | 1.98e-25 | 5.29e-25 |
| children | 475.50 | 131.01 | [218.49, 732.51] | 0.000295 | 0.000589 |
| sex_male | -131.31 | 334.97 | [-788.44, 525.82] | 0.695 | 0.695 |
| smoker_yes | 23,848.53 | 578.08 | [22,714.49, 24,982.58] | 3.45e-240 | 2.76e-239 |
| region_northwest | -352.96 | 486.62 | [-1,307.58, 601.66] | 0.468 | 0.535 |
| region_southeast | -1,035.02 | 503.43 | [-2,022.62, -47.43] | 0.04 | 0.0533 |
| region_southwest | -960.05 | 463.01 | [-1,868.37, -51.73] | 0.0383 | 0.0533 |

### Interpretation of adjusted associations

- The unadjusted sex mean difference is statistically detectable after the specified correction but small in standardized magnitude (Cohen's d=0.115). In the multivariable model, the male coefficient is -131.31 INR (BH q=0.695), so the observed unadjusted difference does not persist as a detectable conditional association in this model.
- The smoker/non-smoker mean difference is large in this sample, and the adjusted smoker coefficient remains 23,848.53 INR (BH q=2.76e-239). This is an association; the observational data do not establish a causal effect.
- Age, BMI, and children have positive adjusted coefficients in the specified model. The age-group omnibus effect is larger than the child-count and BMI-category omnibus effects (epsilon-squared 0.271, 0.018, and 0.010, respectively).
- The region omnibus test is not below the BH-adjusted 0.05 threshold (q=0.192); the region indicator coefficients also do not meet the BH-adjusted threshold in this model.
- BMI category differences and a positive adjusted BMI coefficient do not establish that BMI-based discounts improve health or expenditure. The analysis has no intervention or wellness participation data and does not support BMI-only incentives.

## Assumptions and limitations

- Records are treated as independent; the supplied data do not identify household or provider clustering.
- Robust standard errors address heteroskedasticity in coefficient uncertainty, not nonlinear functional form, omitted variables, measurement error, or confounding.
- Charges are right-skewed and the original-scale OLS model is a descriptive adjusted-mean model. A log-scale sensitivity analysis and residual diagnostics should be reviewed before interpretation as a model of conditional means.
- Multiple-testing correction is applied within named test families; it does not remove all risks of selective analysis.
- No result establishes that gender, BMI, age, smoking, region, or children cause expenditure. The data do not include medical utilization, policy design, provider access, or longitudinal observations.
- Do not use these results alone to make eligibility or pricing decisions. BMI is not a complete measure of health; any wellness programme should be voluntary, privacy-preserving, and reviewed for fairness.
