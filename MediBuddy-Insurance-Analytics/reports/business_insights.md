# MediBuddy business insights

## Executive summary

This analysis covers 1,338 one-to-one merged policy records. The source outcome is labelled `charges in INR`; the workbooks do not establish whether this means premium, claim, or another expenditure amount. Findings below therefore refer to **recorded charges**, not claims or premiums. All subgroup comparisons are observational. Statistical association, including a small p-value, is not evidence of causation or a sufficient basis for individual eligibility or pricing decisions.

The overall mean recorded charge is INR 13,270.42 and median is INR 9,382.03. Smoking status has the largest observed association with charges and is the most important feature in the selected Gradient Boosting model. Age also shows a clear association. BMI contributes some predictive information but its simple correlation and category effect sizes are small. Region differences were not statistically distinguishable in the omnibus test. Sex showed a small unadjusted mean difference that did not persist in the adjusted regression. Dependents showed a statistically detectable but small omnibus association with no monotonic pattern.

## Answers to the eight business questions

### 1. Does gender influence eligibility or expenditure?

**Finding.** The dataset contains the field `sex` with female/male values, not an eligibility outcome or a separate gender identity measure. It cannot answer whether sex affects policy eligibility. The observed expenditure difference is small and does not persist after adjustment.

**Evidence.** Mean recorded charges were INR 13,956.75 for male records (n=676) and INR 12,569.58 for female records (n=662), a male-minus-female difference of INR 1,387.17 (95% CI INR 91.86–2,682.49; Welch test, BH q=0.0358; Cohen’s d=0.115). In the multivariable HC3 OLS model, the male coefficient was −INR 131.31 (95% CI −INR 788.44 to INR 525.82; BH q=0.695).

**Implication and recommendation.** The raw difference is small; the adjusted model does not find a conditional sex association at the specified threshold. Do not use sex to exclude applicants or set individual terms based on this analysis. Check eligibility and fairness with actual eligibility/decision data, product context, and appropriate governance.

**Limitations.** The files record only policies already present; they contain no applications, denials, eligibility criteria, or protected-class audit outcomes. The adjusted model controls only the supplied variables and is not causal.

### 2. What is the average amount spent per policy?

**Finding.** Since one merged row corresponds to one unique policy number, the descriptive mean is INR 13,270.42 per recorded policy.

**Evidence.** Across 1,338 records: mean INR 13,270.42; median INR 9,382.03; minimum INR 1,121.87; maximum INR 63,770.43; standard deviation INR 12,110.01.

**Implication and recommendation.** Use the mean as an aggregate planning statistic with the median and spread alongside it. The mean is higher than the median and sensitive to the high-cost tail. Validate the amount’s unit and business definition before using it for budgeting, pricing, or claims reserving.

**Limitations.** There is no time period, exposure duration, currency-source documentation, or definition of what “charges” measures. The maximum is retained and could be legitimate; it must not be interpreted as an error solely because it is large.

### 3. Should insurance policies differ by geographical location?

**Finding.** Group means vary, but the available evidence does not establish a region-level difference in the overall charge distributions.

**Evidence.** Mean charges range from INR 12,346.94 in the southwest to INR 14,735.41 in the southeast. Kruskal–Wallis H=4.734, df=3, BH q=0.192, epsilon-squared=0.001. Region indicators in the adjusted model also did not meet the BH-adjusted 0.05 threshold (q≈0.053 for southeast and southwest versus northeast; northwest q≈0.535).

**Implication and recommendation.** Do not introduce regional prices or separate products based on these descriptive means. First examine provider networks, access, utilization, product mix, and persistent experience across time; validate any proposal against actuarial and jurisdiction-specific review.

**Limitations.** The four region labels are broad, and the dataset has no provider, cost-of-care, access, utilization, or policy-design variables. No post-hoc pairwise region comparisons were performed.

### 4. Do dependents affect expenditure?

**Finding.** Recorded charges differ across children-count groups, but the omnibus effect is small and the pattern is not monotonic.

**Evidence.** Kruskal–Wallis H=29.487, df=5, BH q=3.72×10⁻⁵, epsilon-squared=0.018. Mean charges are INR 12,365.98 for 0 children (n=574), INR 12,731.17 for 1 (n=324), INR 15,073.56 for 2 (n=240), INR 15,355.32 for 3 (n=157), INR 13,850.66 for 4 (n=25), and INR 8,786.04 for 5 (n=18).

**Implication and recommendation.** The group pattern may help describe the portfolio, but it does not support a simple per-dependent loading. Treat the small 4- and 5-child groups cautiously and investigate composition and policy design before any pricing use.

**Limitations.** The test is omnibus and does not establish which pairs differ. The supplied field is number of children, not necessarily all covered dependents.

### 5. Can BMI help predict insurance claims?

**Finding.** BMI helps predict **recorded charges in this sample**, but the evidence is modest for the simple association and does not concern claims specifically unless the target definition is confirmed.

**Evidence.** Pearson r=0.198 and Spearman ρ=0.119 with charges. BMI category omnibus test: Kruskal–Wallis H=16.683, df=3, BH q=0.00109, epsilon-squared=0.010. The adjusted OLS coefficient was +INR 339.19 per BMI unit (95% CI INR 276.65–401.73; BH q≈5.29×10⁻²⁵). BMI ranked third in the selected model’s test-set permutation importance (mean increase in MAE when shuffled ≈INR 1,867).

**Implication and recommendation.** BMI can be retained as one candidate predictive feature for aggregate estimation, subject to validation, fairness checks, and use limits. Do not treat its model importance or adjusted association as a causal health effect or an individual health assessment.

**Limitations.** BMI is an incomplete health measure; this dataset omits medical history and utilization. Permutation importance is model- and sample-dependent and can be affected by correlated predictors. The available target is not confirmed as claim amount.

### 6. Does smoking status influence expenditure?

**Finding.** Smoking status has a large association with recorded charges and remains strongly associated after adjustment. The analysis does not establish causation.

**Evidence.** Mean charges were INR 32,050.23 for smokers (n=274) and INR 8,434.27 for non-smokers (n=1,064). The mean difference was INR 23,615.96 (95% CI INR 22,197.21–25,034.71; Welch test, BH q≈1.18×10⁻¹⁰²; Cohen’s d=3.161). The adjusted smoker coefficient was +INR 23,848.53 (95% CI INR 22,714.49–24,982.58; BH q≈2.76×10⁻²³⁹). Smoking status ranked first in test-set permutation importance (≈INR 7,232).

**Implication and recommendation.** Smoking status is highly predictive in this sample, but should not trigger automatic denial or an unreviewed surcharge. Any use in a product should be transparent, evidence-based, consistently applied, and reviewed for fairness and applicable rules. Consider supportive cessation resources rather than punitive wellness framing.

**Limitations.** The data do not define smoking measurement, duration, cessation, or medical outcomes and cannot isolate causal effect. The target’s premium/claim meaning is unknown.

### 7. Does age influence expenditure?

**Finding.** Older age is associated with higher recorded charges in this sample, with a clear age-group gradient.

**Evidence.** Pearson r=0.299; Spearman ρ=0.534. The age-group Kruskal–Wallis test was H=365.218, df=4, BH q≈3.63×10⁻⁷⁷, epsilon-squared=0.271. Group means rose from INR 9,182.49 for ages 18–29 (n=417) to INR 21,248.02 for ages 60+ (n=114). In adjusted OLS, the coefficient was +INR 256.86 per year (95% CI INR 233.39–280.32; BH q≈1.90×10⁻⁸⁷).

**Implication and recommendation.** Age may be useful for portfolio forecasting and model estimation, but these results alone do not set a premium schedule. Validate across time and product segments and subject any pricing use to actuarial, fairness, and jurisdiction-specific review.

**Limitations.** Only ages 18–64 occur in the source; the 60+ descriptive group is therefore ages 60–64 in this sample. Age may proxy for omitted health, utilization, or policy factors.

### 8. Should MediBuddy offer BMI-based discounts?

**Finding.** The dataset does not provide evidence that a BMI-only discount is fair, effective, or cost-saving.

**Evidence.** Mean charges are higher in the BMI 30+ group (INR 15,552.34; n=707) than the 18.5–<25 group (INR 10,409.34; n=225), but the BMI-category effect size is small (epsilon-squared=0.010). The data include no wellness programme, intervention, behavior change, outcomes, or causal comparison.

**Implication and recommendation.** Do not grant or withhold discounts based on BMI alone using this analysis. If exploring wellness incentives, pilot voluntary and accessible supports, measure outcomes prospectively, protect health data, provide reasonable accommodations, and assess who is disadvantaged or excluded. Do not treat BMI categories as diagnoses.

**Limitations.** This is a cross-sectional observational dataset. It cannot estimate the impact of a wellness programme or whether any observed charge difference would be changed by an intervention.

## Responsible pricing and data governance

- Keep eligibility decisions separate from this descriptive analysis; no eligibility outcome exists in the supplied files.
- Validate target definition, currency, exposure period, and source provenance before using charges for product pricing or financial planning.
- Review model behavior, errors, and access across demographic and health groups before any operational use. Provide human review and a way to challenge errors; do not automate approval or rejection.
- Minimize and protect policy-linked health records. Remove direct identifiers from analytical exports, restrict access, define retention, and use appropriate notice and purpose controls. If Indian data-protection law applies, assess the Digital Personal Data Protection Act’s scope, lawful processing requirements, and phased commencement against the actual processing context ([Government of India Act text](https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf), [MeitY DPDP Rules 2025 and implementation materials](https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa?pageTitle=Digital-Personal-)).
- The dataset does not prove the jurisdiction from INR alone. If an Indian health-insurance product is intended, review current IRDAI health-insurance requirements and product governance with qualified actuarial and legal stakeholders; the Government of India references the 29 May 2024 Master Circular on Health Insurance Business and inclusive-underwriting measures ([Rajya Sabha answer, 10 February 2026](https://sansad.in/getFile/annex/270/AU1188_INhPXL.pdf?source=pqars)).

## Cross-cutting limitations

The sample has 1,338 rows, one record per policy, and no time dimension. It does not identify claim versus premium, policy duration, denials, utilization, diagnoses, provider access, treatment costs, or intervention effects. Group comparisons and regression are observational; statistical significance does not establish causality or practical impact. Subgroups with few records have less stable summaries. The ML test result is from one 80:20 split, and XGBoost could not be evaluated because the host blocked its native library. Do not extrapolate these findings beyond the supplied sample without external validation.
