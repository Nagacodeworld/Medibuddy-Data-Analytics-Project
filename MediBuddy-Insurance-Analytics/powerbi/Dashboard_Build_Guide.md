# MediBuddy Power BI dashboard build guide

## Data sources

1. Import `data/processed/medibuddy_powerbi.csv`; rename the table to `MediBuddy BI`.
2. Import `reports/model_comparison.csv` as `Model Comparison`.
3. Import `reports/feature_importance.csv` as `Feature Importance`.
4. Import DAX measures from `DAX_Measures.md`. There are no relationships to create; the comparison and importance tables are model-level outputs.

The BI CSV contains 1,338 rows with no policy identifier. `is_test_set=1` marks the fixed 268-row held-out test partition. Prediction, residual, and absolute-error fields are blank for training rows. The source records remain sensitive; retain the project’s local-only data handling.

## Shared slicers

Create slicers for `sex` (label as Gender/Sex), `age_group`, `bmi_category`, `smoker`, and `region`. Sync the slicers across all four pages. Add a `children` slicer on Page 3 if space permits. These slicers filter the customer-level BI table. Disable interactions from these slicers to the global Model Comparison and Feature Importance visuals.

## Page 1 — Executive Overview

- Cards: Total Policies, Average Charges (INR), Total Charges (INR), Average Age (Years), Average BMI (kg/m2), Smoker Share.
- Clustered bar chart: average charges by region, sorted descending.
- Histogram/column chart: charges distribution, with sensible bins and INR labels.
- Keep slicers in a compact rail or top row; show the current filtered population.

## Page 2 — Customer Health Analysis

- Age distribution by age group, plus average charges by age group.
- BMI distribution and scatter plot of BMI versus charges; use transparency and avoid implying causation.
- Average/median charges by smoker status.
- Box or clustered column comparison by sex.
- Average charges and policy count by number of children.
- Keep BMI categories descriptive, not diagnoses.

## Page 3 — Regional and Policy Analysis

- Regional charges: average and median charges by region.
- Policy distribution: policy count by region.
- Regional cost comparison: region and sex as grouped series.
- Gender/Sex and dependents comparison: charges by number of children split by sex.
- Add a table with region, policy count, average charges, and median charges.

## Page 4 — Machine Learning

- Actual versus predicted scatter: x=`charges_inr`, y=`predicted_charges_inr`, visual-level filter `is_test_set = 1`; add a 45-degree reference line if available.
- KPI cards: Test MAE (INR), Test RMSE (INR), Test R-squared, Test Prediction Count.
- Model Comparison table: model, CV MAE/RMSE/R², test MAE/MSE/RMSE/R², and identify the CV-selected model.
- Feature Importance horizontal bar: feature and permutation importance mean; show standard-deviation error bars where practical.
- Label all error metrics as held-out test results. Model comparison and importance are global outputs and should not respond to customer slicers.

## Formatting and validation

- Use a white background, navy/blue headings, and teal accents. Format charge metrics as INR with separators and two decimals where space allows.
- Add page titles, clear units, and concise chart subtitles. Avoid red/green risk classifications.
- Check that the unfiltered cards show 1,338 policies, mean charges INR 13,270.42, and total charges INR 17,755,824.99 (rounded to two decimals).
- The Power BI model metrics should reconcile to the Python report when filtered to the 268 test rows: MAE INR 1,517.89, RMSE INR 4,389.91, and R² 0.8759.
- Model metrics in slicer subsets are recomputed from selected test rows and can differ from the overall metrics. Small subsets may yield unstable R²; display prediction count with the metrics.

## Artifact status

The CSV, DAX, measures, and four-page build specification are prepared. A `.pbix` file has not been generated in this environment; import the files above in Power BI Desktop and save the report as `powerbi/MediBuddy_Dashboard.pbix` after review.
