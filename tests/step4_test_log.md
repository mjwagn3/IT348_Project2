# Step 4 Test Log: Apply Machine Learning Classifiers

- Tester transcript: transcripts/25_2026-11-01_tester_step4.md

## Tests written (tester)

One row per test function.

| Test | What it checks (from the assignment or plan) |
| --- | --- |
| `test_get_classifiers_has_at_least_two_real_classifiers` | Assignment "Select Classifiers": at least two non-Dummy scikit-learn estimators with `fit`/`predict`. |
| `test_get_classifiers_plan_models_and_names` | PLAN Step 4: `logistic_regression` is a `LogisticRegression`, `random_forest` is a `RandomForestClassifier`; name constants match the plan. |
| `test_get_classifiers_plan_hyperparameters` | PLAN Step 4 hyperparameters: LR `max_iter=1000`, `class_weight="balanced"`; RF `n_estimators=100`, `class_weight="balanced"`, `n_jobs=-1`. |
| `test_get_classifiers_dummy_only_when_requested` | PLAN (R8): `DummyClassifier(strategy="most_frequent")` appears only with `include_dummy=True` and does not replace a real classifier. |
| `test_get_classifiers_random_state_is_42_by_default` | AGENTS/PLAN: every estimator that uses randomness has `random_state=42`; the Dummy's strategy is deterministic. |
| `test_get_classifiers_random_state_argument_is_used` | `random_state` argument of `get_classifiers` is passed to the estimators. |
| `test_get_classifiers_returns_new_unfitted_objects` | `get_classifiers` returns fresh, unfitted estimators on each call. |
| `test_train_classifiers_returns_fitted_pipelines_with_scaler_first` | PLAN: `train_classifiers` returns fitted `Pipeline`s, one per classifier, whose first step is a `StandardScaler`. |
| `test_each_classifier_fits_and_predicts` | Each classifier fits and predicts on a small synthetic dataset, one prediction per row. |
| `test_predictions_use_only_the_two_class_labels` | `classes_` is {0, 1} and predictions use only benign (0) / malware (1). |
| `test_dummy_reference_also_fits_and_predicts` | With `include_dummy=True`, all three pipelines (incl. Dummy) fit and predict only 0/1. |
| `test_training_twice_gives_identical_predictions` | PLAN: two training runs with the same `random_state` give identical predictions and probabilities. |
| `test_real_models_beat_most_frequent_baseline` | PLAN: both real models beat the most-frequent Dummy (and reach > 0.8 accuracy) on learnable synthetic data. |
| `test_scaler_sees_only_training_rows` | Leakage: scaler `n_samples_seen_` and `mean_` equal those of the training rows only. |
| `test_fit_is_called_only_with_training_rows` | PLAN: spy on `Pipeline.fit` shows one fit per classifier, each on exactly the training rows (same index). |
| `test_train_classifiers_keeps_input_estimators_unfitted` | Each model is cloned into its pipeline; the input estimators stay unfitted. |
| `test_pipelines_do_not_share_a_scaler` | Guard 3: each classifier has its own scaler object. |
| `test_train_classifiers_does_not_use_metadata_columns` | No `label`/`year`/`source_file`/`apkname` among the fitted features; feature count is preserved. |
| `test_train_classifiers_rejects_empty_mapping` | PLAN Step 4 additions: `ValueError` if `classifiers` is empty. |
| `test_train_classifiers_rejects_length_mismatch` | PLAN Step 4 additions: `ValueError` if `X_train` and `y_train` lengths differ. |
| `test_run_training_writes_summary` | PLAN Step 4 additions: `run_training` returns the pipelines and writes `step4_training_summary.csv` with the planned columns and values (n_iter/max_iter only for LR). |
| `test_real_both_pipelines_fit_on_training_years` | Real data (skipped without `input_data/`): both pipelines fit on the 54,000 x 1,848 2014–2016 set, scaler `n_samples_seen_ == 54000`, predictions on test rows are 0/1. |

## Failures and decisions (student)

One row per failing test. Decision is "Accepted" (the test is right; the builder fixes the code) or "Rejected" (the test is wrong; the tester fixes the test). Add the commit with the fix.

| Test | Cause | Decision | Fixed in commit |
| --- | --- | --- | --- |

## Runs (added by `python harness.py test N`; do not edit)

### Run 1: PASSED

- Time: 2026-11-01T13:52:57-06:00
- Commit: b93b99a
- Result: 22 passed in 41.98s
- Files: test_step4_models.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 22 items

tests/test_step4_models.py::test_get_classifiers_has_at_least_two_real_classifiers PASSED [  4%]
tests/test_step4_models.py::test_get_classifiers_plan_models_and_names PASSED [  9%]
tests/test_step4_models.py::test_get_classifiers_plan_hyperparameters PASSED [ 13%]
tests/test_step4_models.py::test_get_classifiers_dummy_only_when_requested PASSED [ 18%]
tests/test_step4_models.py::test_get_classifiers_random_state_is_42_by_default PASSED [ 22%]
tests/test_step4_models.py::test_get_classifiers_random_state_argument_is_used PASSED [ 27%]
tests/test_step4_models.py::test_get_classifiers_returns_new_unfitted_objects PASSED [ 31%]
tests/test_step4_models.py::test_train_classifiers_returns_fitted_pipelines_with_scaler_first PASSED [ 36%]
tests/test_step4_models.py::test_each_classifier_fits_and_predicts PASSED [ 40%]
tests/test_step4_models.py::test_predictions_use_only_the_two_class_labels PASSED [ 45%]
tests/test_step4_models.py::test_dummy_reference_also_fits_and_predicts PASSED [ 50%]
tests/test_step4_models.py::test_training_twice_gives_identical_predictions PASSED [ 54%]
tests/test_step4_models.py::test_real_models_beat_most_frequent_baseline PASSED [ 59%]
tests/test_step4_models.py::test_scaler_sees_only_training_rows PASSED   [ 63%]
tests/test_step4_models.py::test_fit_is_called_only_with_training_rows PASSED [ 68%]
tests/test_step4_models.py::test_train_classifiers_keeps_input_estimators_unfitted PASSED [ 72%]
tests/test_step4_models.py::test_pipelines_do_not_share_a_scaler PASSED  [ 77%]
tests/test_step4_models.py::test_train_classifiers_does_not_use_metadata_columns PASSED [ 81%]
tests/test_step4_models.py::test_train_classifiers_rejects_empty_mapping PASSED [ 86%]
tests/test_step4_models.py::test_train_classifiers_rejects_length_mismatch PASSED [ 90%]
tests/test_step4_models.py::test_run_training_writes_summary PASSED      [ 95%]
tests/test_step4_models.py::test_real_both_pipelines_fit_on_training_years PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step4_models.py::test_get_classifiers_has_at_least_two_real_classifiers
PASSED tests/test_step4_models.py::test_get_classifiers_plan_models_and_names
PASSED tests/test_step4_models.py::test_get_classifiers_plan_hyperparameters
PASSED tests/test_step4_models.py::test_get_classifiers_dummy_only_when_requested
PASSED tests/test_step4_models.py::test_get_classifiers_random_state_is_42_by_default
PASSED tests/test_step4_models.py::test_get_classifiers_random_state_argument_is_used
PASSED tests/test_step4_models.py::test_get_classifiers_returns_new_unfitted_objects
PASSED tests/test_step4_models.py::test_train_classifiers_returns_fitted_pipelines_with_scaler_first
PASSED tests/test_step4_models.py::test_each_classifier_fits_and_predicts
PASSED tests/test_step4_models.py::test_predictions_use_only_the_two_class_labels
PASSED tests/test_step4_models.py::test_dummy_reference_also_fits_and_predicts
PASSED tests/test_step4_models.py::test_training_twice_gives_identical_predictions
PASSED tests/test_step4_models.py::test_real_models_beat_most_frequent_baseline
PASSED tests/test_step4_models.py::test_scaler_sees_only_training_rows
PASSED tests/test_step4_models.py::test_fit_is_called_only_with_training_rows
PASSED tests/test_step4_models.py::test_train_classifiers_keeps_input_estimators_unfitted
PASSED tests/test_step4_models.py::test_pipelines_do_not_share_a_scaler
PASSED tests/test_step4_models.py::test_train_classifiers_does_not_use_metadata_columns
PASSED tests/test_step4_models.py::test_train_classifiers_rejects_empty_mapping
PASSED tests/test_step4_models.py::test_train_classifiers_rejects_length_mismatch
PASSED tests/test_step4_models.py::test_run_training_writes_summary
PASSED tests/test_step4_models.py::test_real_both_pipelines_fit_on_training_years
============================= 22 passed in 41.98s =============================
```

### Run 2: PASSED

- Time: 2026-11-01T14:03:46-06:00
- Commit: 04aa8ae
- Result: 22 passed in 40.61s
- Files: test_step4_models.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 22 items

tests/test_step4_models.py::test_get_classifiers_has_at_least_two_real_classifiers PASSED [  4%]
tests/test_step4_models.py::test_get_classifiers_plan_models_and_names PASSED [  9%]
tests/test_step4_models.py::test_get_classifiers_plan_hyperparameters PASSED [ 13%]
tests/test_step4_models.py::test_get_classifiers_dummy_only_when_requested PASSED [ 18%]
tests/test_step4_models.py::test_get_classifiers_random_state_is_42_by_default PASSED [ 22%]
tests/test_step4_models.py::test_get_classifiers_random_state_argument_is_used PASSED [ 27%]
tests/test_step4_models.py::test_get_classifiers_returns_new_unfitted_objects PASSED [ 31%]
tests/test_step4_models.py::test_train_classifiers_returns_fitted_pipelines_with_scaler_first PASSED [ 36%]
tests/test_step4_models.py::test_each_classifier_fits_and_predicts PASSED [ 40%]
tests/test_step4_models.py::test_predictions_use_only_the_two_class_labels PASSED [ 45%]
tests/test_step4_models.py::test_dummy_reference_also_fits_and_predicts PASSED [ 50%]
tests/test_step4_models.py::test_training_twice_gives_identical_predictions PASSED [ 54%]
tests/test_step4_models.py::test_real_models_beat_most_frequent_baseline PASSED [ 59%]
tests/test_step4_models.py::test_scaler_sees_only_training_rows PASSED   [ 63%]
tests/test_step4_models.py::test_fit_is_called_only_with_training_rows PASSED [ 68%]
tests/test_step4_models.py::test_train_classifiers_keeps_input_estimators_unfitted PASSED [ 72%]
tests/test_step4_models.py::test_pipelines_do_not_share_a_scaler PASSED  [ 77%]
tests/test_step4_models.py::test_train_classifiers_does_not_use_metadata_columns PASSED [ 81%]
tests/test_step4_models.py::test_train_classifiers_rejects_empty_mapping PASSED [ 86%]
tests/test_step4_models.py::test_train_classifiers_rejects_length_mismatch PASSED [ 90%]
tests/test_step4_models.py::test_run_training_writes_summary PASSED      [ 95%]
tests/test_step4_models.py::test_real_both_pipelines_fit_on_training_years PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step4_models.py::test_get_classifiers_has_at_least_two_real_classifiers
PASSED tests/test_step4_models.py::test_get_classifiers_plan_models_and_names
PASSED tests/test_step4_models.py::test_get_classifiers_plan_hyperparameters
PASSED tests/test_step4_models.py::test_get_classifiers_dummy_only_when_requested
PASSED tests/test_step4_models.py::test_get_classifiers_random_state_is_42_by_default
PASSED tests/test_step4_models.py::test_get_classifiers_random_state_argument_is_used
PASSED tests/test_step4_models.py::test_get_classifiers_returns_new_unfitted_objects
PASSED tests/test_step4_models.py::test_train_classifiers_returns_fitted_pipelines_with_scaler_first
PASSED tests/test_step4_models.py::test_each_classifier_fits_and_predicts
PASSED tests/test_step4_models.py::test_predictions_use_only_the_two_class_labels
PASSED tests/test_step4_models.py::test_dummy_reference_also_fits_and_predicts
PASSED tests/test_step4_models.py::test_training_twice_gives_identical_predictions
PASSED tests/test_step4_models.py::test_real_models_beat_most_frequent_baseline
PASSED tests/test_step4_models.py::test_scaler_sees_only_training_rows
PASSED tests/test_step4_models.py::test_fit_is_called_only_with_training_rows
PASSED tests/test_step4_models.py::test_train_classifiers_keeps_input_estimators_unfitted
PASSED tests/test_step4_models.py::test_pipelines_do_not_share_a_scaler
PASSED tests/test_step4_models.py::test_train_classifiers_does_not_use_metadata_columns
PASSED tests/test_step4_models.py::test_train_classifiers_rejects_empty_mapping
PASSED tests/test_step4_models.py::test_train_classifiers_rejects_length_mismatch
PASSED tests/test_step4_models.py::test_run_training_writes_summary
PASSED tests/test_step4_models.py::test_real_both_pipelines_fit_on_training_years
============================= 22 passed in 40.61s =============================
```
