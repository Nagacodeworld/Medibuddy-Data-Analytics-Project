# MediBuddy exploratory data analysis

Analysis population: **1,338 records** from the cleaned, one-to-one merged dataset.
The outcome is called **recorded charges** below because the workbook does not establish whether it represents premiums, claims, or another expenditure measure.
This report is descriptive; group differences and correlations do not establish statistical significance or causation.

## Overall charges

- Mean: **INR 13,270.42**
- Median: **INR 9,382.03**
- Minimum: **INR 1,121.87**
- Maximum: **INR 63,770.43**
- Standard deviation: **INR 12,110.01**

The mean and median summarize different parts of a right-skewed cost distribution. The mean is sensitive to high-cost records; the median describes the middle policy. These are descriptive planning references, not premium or claims forecasts.

![Recorded charge distribution](figures/01_charge_distribution.png)

## Business-question EDA findings

### 1. Gender and charges

| sex | n | Mean (INR) | Median (INR) | Min (INR) | Max (INR) |
|---|---:|---:|---:|---:|---:|
| female | 662 | 12,569.58 | 9,412.96 | 1,607.51 | 63,770.43 |
| male | 676 | 13,956.75 | 9,369.62 | 1,121.87 | 62,592.87 |

The table describes observed charges by recorded sex. It does not establish that sex causes the difference or justifies eligibility restrictions or sex-based pricing. A fairness and regulatory review is required before any use in decisions.

![Charges by sex](figures/03_charges_by_sex.png)

### 2. Average, median, minimum, and maximum charges

The overall values are reported above. Their spread indicates substantial variation in recorded charges; high values are retained and should be examined rather than discarded automatically.

### 3. Region and charges

| region | n | Mean (INR) | Median (INR) | Min (INR) | Max (INR) |
|---|---:|---:|---:|---:|---:|
| northeast | 324 | 13,406.38 | 10,057.65 | 1,694.80 | 58,571.07 |
| northwest | 325 | 12,417.58 | 8,965.80 | 1,621.34 | 60,021.40 |
| southeast | 364 | 14,735.41 | 9,294.13 | 1,121.87 | 63,770.43 |
| southwest | 325 | 12,346.94 | 8,798.59 | 1,241.57 | 52,590.83 |

Regional differences may reflect customer mix, provider access, or other factors. The descriptive comparison alone does not justify regional pricing or separate products.

![Charges by region](figures/04_charges_by_region.png)

### 4. Number of children and charges

| children | n | Mean (INR) | Median (INR) | Min (INR) | Max (INR) |
|---|---:|---:|---:|---:|---:|
| 0.0 | 574 | 12,365.98 | 9,856.95 | 1,121.87 | 63,770.43 |
| 1.0 | 324 | 12,731.17 | 8,483.87 | 1,711.03 | 58,571.07 |
| 2.0 | 240 | 15,073.56 | 9,264.98 | 2,304.00 | 49,577.66 |
| 3.0 | 157 | 15,355.32 | 10,600.55 | 3,443.06 | 60,021.40 |
| 4.0 | 25 | 13,850.66 | 11,033.66 | 4,504.66 | 40,182.25 |
| 5.0 | 18 | 8,786.04 | 8,589.57 | 4,687.80 | 19,023.26 |

The group table shows recorded charges by the supplied children count. It is an association and does not by itself indicate that dependents drive expenditure.

![Charges by number of children](figures/05_charges_by_children.png)

### 5. BMI and charges

Pearson correlation between BMI and recorded charges is **0.198**; Spearman rank correlation is **0.119**. The values summarize linear and monotonic association, respectively; they do not imply causality or a clinically meaningful relationship.

| bmi_category | n | Mean (INR) | Median (INR) | Min (INR) | Max (INR) |
|---|---:|---:|---:|---:|---:|
| 18.5-<25 | 225 | 10,409.34 | 8,603.82 | 1,121.87 | 35,069.37 |
| 25-<30 | 386 | 10,987.51 | 8,659.38 | 1,252.41 | 38,245.59 |
| 30+ | 707 | 15,552.34 | 9,964.06 | 1,131.51 | 63,770.43 |
| <18.5 | 20 | 8,852.20 | 6,759.26 | 1,621.34 | 32,734.19 |

The BMI groups are descriptive population bands, not diagnoses. A potential relationship should be evaluated with confounder adjustment and fairness/privacy review before use in a wellness programme.

![BMI and charges](figures/08_bmi_vs_charges.png)

![Charges by BMI category](figures/09_charges_by_bmi_category.png)

### 6. Smoking status and charges

| smoker | n | Mean (INR) | Median (INR) | Min (INR) | Max (INR) |
|---|---:|---:|---:|---:|---:|
| no | 1064 | 8,434.27 | 7,345.41 | 1,121.87 | 36,910.61 |
| yes | 274 | 32,050.23 | 34,456.35 | 12,829.46 | 63,770.43 |

The observed smoker/non-smoker comparison is descriptive. It does not alone establish causal effect or determine responsible underwriting; significance, confounding, fairness, and applicable rules require separate assessment.

![Charges by smoking status](figures/06_charges_by_smoking_status.png)

### 7. Age and charges

Pearson correlation between age and recorded charges is **0.299**. The scatter and binned-median line show the observed pattern without asserting that age alone explains expenditure.

![Age and charges](figures/07_age_vs_charges.png)

### 8. BMI-based wellness discount opportunities

BMI bands and the continuous BMI relationship can help frame a follow-up analysis, but this EDA does not support introducing a BMI-only discount. BMI is an incomplete health measure, observed differences may be confounded, and the data contain no wellness participation or intervention outcomes. Consider voluntary, privacy-preserving wellness support with incentives tied to participation or access, subject to fairness and regulatory review, rather than penalizing individuals based on BMI.

## Distribution and correlation views

![Age and BMI distributions](figures/02_age_and_bmi_distributions.png)

![Numeric correlation heatmap](figures/10_numeric_correlation_heatmap.png)

![Mean charge comparison overview](figures/11_mean_charge_comparison_overview.png)

## Limitations and next step

The data are observational and contain one cross-sectional record per policy. No provider, utilization, medical history, policy design, or time dimension is supplied. Phase 4 should test selected group differences with appropriate inferential methods and effect sizes, while distinguishing statistical association from business or causal impact.
