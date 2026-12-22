# Machine learning model training and evaluation

Target: `charges_inr` (source label: charges in INR; meaning is unspecified).
Rows: 1338; train rows: 1070; held-out test rows: 268. Split: 80:20, random_state=42.
Categorical fields use one-hot encoding and numerical fields are passed through a Scikit-learn ColumnTransformer. All learned preprocessing is inside each CV pipeline, so it is fitted within training folds and never on the test set.

## Tuning and model selection

Five-fold shuffled KFold CV runs only on the training partition. Linear Regression uses a small grid for intercept handling; the tree ensembles use randomized hyperparameter search (12 draws each). The final model is selected by lowest mean CV MAE. The test set is not used to select hyperparameters or rank the winner.
The selected configuration's CV metrics are tuning-set estimates and may be optimistic after searching configurations; the independent held-out test results provide the primary generalization check.

XGBoost was not run because its native library could not load in this environment: `XGBoostError: Error message(s): ['[WinError 4551] An Application Control policy has blocked this file']`. The host blocked the DLL; no XGBoost metrics are available.

## Model comparison

CV values summarize the selected configuration's five training folds. Test metrics are computed once after CV selection; comparison metrics are shown for transparency and do not change the selected model.

| Model | CV MAE | CV MSE | CV RMSE | CV R² | Test MAE | Test MSE | Test RMSE | Test R² |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gradient Boosting **(selected)** | 1,702.10 | 21,269,303.28 | 4,611.87 | 0.8540 | 1,517.89 | 19,271,313.97 | 4,389.91 | 0.8759 |
| Random Forest | 2,553.81 | 20,909,747.41 | 4,572.72 | 0.8563 | 2,431.83 | 18,526,385.90 | 4,304.23 | 0.8807 |
| Decision Tree | 2,737.54 | 23,101,202.66 | 4,806.37 | 0.8409 | 2,652.03 | 20,442,765.16 | 4,521.37 | 0.8683 |
| Linear Regression | 4,234.98 | 37,737,178.56 | 6,143.06 | 0.7389 | 4,181.19 | 33,596,915.85 | 5,796.28 | 0.7836 |

Selected model: **Gradient Boosting**, based on training CV MAE of INR 1,702.10. Held-out test MAE is INR 1,517.89, RMSE INR 4,389.91, and R² 0.8759. These are error metrics, not accuracy percentages.

![Model comparison](figures/12_model_comparison.png)

## Held-out test residual analysis

Residual is defined as actual minus predicted. Mean residual: INR 946.74; median absolute error: INR 312.09; 90th-percentile absolute error: INR 1,120.39.

![Actual versus predicted](figures/13_actual_vs_predicted.png)

![Residual diagnostics](figures/14_test_residual_diagnostics.png)

## Feature importance

Permutation importance is computed by shuffling each original input feature on the held-out set and measuring the resulting decrease in MAE skill. It describes this fitted model, is sensitive to correlated predictors, and is not a causal effect.

![Permutation feature importance](figures/15_feature_importance.png)

## Artifacts and limitations

The full best pipeline, including preprocessing, is saved as `models/best_model.joblib`; a preprocessing-only artifact and metadata are saved alongside it. Data are a single observational sample, so performance may not transfer to future populations or settings. The target definition is unknown, and no claim/premium distinction can be inferred. Test scores are from one split and should not be interpreted as guaranteed future performance.
