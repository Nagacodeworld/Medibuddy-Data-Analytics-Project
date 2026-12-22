# Model artifacts

The selected fitted pipeline is saved locally as `best_model.joblib`. It includes preprocessing and the tuned Gradient Boosting estimator. `preprocessing_pipeline.joblib` and `model_metadata.json` are generated alongside it. These files are excluded from version control.

The XGBoost candidate could not be evaluated on this host because Windows application control blocked its native DLL. No XGBoost model or score was produced. See `reports/model_performance.md` for the tested model comparison and evaluation limitations.
