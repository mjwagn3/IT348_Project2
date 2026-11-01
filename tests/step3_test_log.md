# Step 3 Test Log: Preprocess Data for Model Training

- Tester transcript: transcripts/21_2026-11-01_tester_step3.md

## Tests written (tester)

One row per test function. All tests are in `tests/test_step3_preprocessing.py`. Synthetic tests use small Step-1-shaped frames (5 features, years 2014–2019, 12 balanced rows per year; test years shifted by +1000 so train-only and train+test statistics differ clearly). Real-data tests are skipped when `input_data/` has no CSV files.

| Test | What it checks (from the assignment or plan) |
| --- | --- |
| `test_assert_disjoint_years_accepts_disjoint_sets` | Guard 1: disjoint, non-empty train/test years do not raise. |
| `test_assert_disjoint_years_raises_on_overlap` | Guard 1: a year in both sets raises `ValueError`. |
| `test_assert_disjoint_years_raises_on_empty_set` | Guard 1: an empty train or test set raises `ValueError` (parametrized, 2 cases). |
| `test_split_by_year_parts_hold_only_their_own_years` | Guard 2: train holds only train years, test only test years, with all their rows. |
| `test_split_by_year_train_and_test_share_no_years_or_rows` | AGENTS.md split rule: train and test share no years and no row index; no test-year row is in train. |
| `test_split_by_year_keeps_row_order_and_is_deterministic` | PLAN: no shuffle or sampling; row order kept; two calls give identical output. |
| `test_split_by_year_raises_on_overlapping_years` | PLAN: `split_by_year` calls `assert_disjoint_years`, so overlapping years raise. |
| `test_split_by_year_raises_when_requested_year_has_no_rows` | PLAN: a requested year with no rows raises `ValueError`. |
| `test_split_by_year_leaves_out_years_in_neither_set` | PLAN: years in neither set are simply left out (Step 7 subsets). |
| `test_split_by_year_raises_without_year_column` | Step 3 additions: missing `year` column raises `ValueError`. |
| `test_split_features_target_never_returns_apkname` | Guard 5: `apkname` is never a feature (rejected or excluded). |
| `test_split_features_target_excludes_metadata_and_uses_float32` | Guard 5 + PLAN: `X` has no `label`/`year`/`source_file`/`apkname`, only the feature columns in order, dtype `float32`; `y` is the 0/1 label, same length. |
| `test_split_features_target_raises_on_missing_label` | Step 3 additions: missing `label` raises `ValueError`. |
| `test_split_features_target_raises_on_non_binary_label` | Step 3 additions: a label other than 0/1 raises `ValueError`. |
| `test_train_and_test_have_identical_columns_in_same_order` | Train and test `X` have identical columns, in the same order, with the same dtypes. |
| `test_make_pipeline_has_scaler_then_model_steps` | Guard 3: `make_pipeline` returns `Pipeline([("scaler", StandardScaler()), ("model", ...)])`. |
| `test_make_pipeline_returns_independent_unfitted_steps` | PLAN: two pipelines do not share a scaler; the model is cloned; the scaler starts unfitted. |
| `test_scaler_statistics_equal_training_only_values` | Guard 3: after `fit`, the scaler's `mean_`/`scale_` equal hand-computed training-only values (not train+test) and `n_samples_seen_` equals the training row count. |
| `test_scaled_training_columns_have_mean_near_zero_and_unit_std` | Assignment "Normalize/Scale Features": scaled training columns have mean ≈ 0 and std ≈ 1. |
| `test_test_data_is_transformed_not_refit` | Guard 3: `predict` on test data leaves the scaler unchanged; test data is scaled with training statistics (so its mean stays far from 0), not refit. |
| `test_src_has_no_random_split_or_shuffle` | Guard 4 (static, AST): no `train_test_split` and no `shuffle=True` anywhere in `src/`. |
| `test_format_years` | Step 3 additions: `"2014-2016"`, `"2014,2016"`, `"2017"` (parametrized, 3 cases). |
| `test_format_years_raises_on_empty` | Step 3 additions: empty input raises `ValueError`. |
| `test_summarize_split_columns_and_counts` | Step 3 additions: columns `split, level, years, rows, benign, malware, n_features`; total and per-year rows add up. |
| `test_run_preprocessing_writes_summary_and_keeps_metadata` | Step 3 additions: `run_preprocessing` returns the split with metadata kept and writes `step3_split_summary.csv` with the planned columns. |
| `test_real_default_split_years` | AGENTS.md default split: train 2014–2016, test 2017–2021. |
| `test_real_split_shapes_and_rows_per_year` | Real data: train 54,000 × 1,848, test 45,000 × 1,848; per-year rows 18,000 ×3 (train) and 18,000/18,000/3,000/3,000/3,000 (test). |
| `test_real_split_no_shared_years_or_rows` | Real data: train and test share no years and no row index. |
| `test_real_split_each_part_and_year_class_balanced` | Real data: every year in each part has equal benign and malware rows. |
| `test_real_train_and_test_identical_columns` | Real data: train and test `X` have the same 1,848 columns in the same order, no metadata, `float32`. |
| `test_real_scaler_fit_on_training_years_only` | Real data, guard 3: scaler fitted through the pipeline sees exactly 54,000 rows, its mean equals the training mean, scaled training columns have mean ≈ 0, and predicting on test does not refit. |

## Failures and decisions (student)

One row per failing test. Decision is "Accepted" (the test is right; the builder fixes the code) or "Rejected" (the test is wrong; the tester fixes the test). Add the commit with the fix.

| Test | Cause | Decision | Fixed in commit |
| --- | --- | --- | --- |

## Runs (added by `python harness.py test N`; do not edit)

### Run 1: PASSED

- Time: 2026-11-01T13:29:18-06:00
- Commit: 74344b8
- Result: 34 passed in 27.84s
- Files: test_step3_preprocessing.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 34 items

tests/test_step3_preprocessing.py::test_assert_disjoint_years_accepts_disjoint_sets PASSED [  2%]
tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_overlap PASSED [  5%]
tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train0-test0] PASSED [  8%]
tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train1-test1] PASSED [ 11%]
tests/test_step3_preprocessing.py::test_split_by_year_parts_hold_only_their_own_years PASSED [ 14%]
tests/test_step3_preprocessing.py::test_split_by_year_train_and_test_share_no_years_or_rows PASSED [ 17%]
tests/test_step3_preprocessing.py::test_split_by_year_keeps_row_order_and_is_deterministic PASSED [ 20%]
tests/test_step3_preprocessing.py::test_split_by_year_raises_on_overlapping_years PASSED [ 23%]
tests/test_step3_preprocessing.py::test_split_by_year_raises_when_requested_year_has_no_rows PASSED [ 26%]
tests/test_step3_preprocessing.py::test_split_by_year_leaves_out_years_in_neither_set PASSED [ 29%]
tests/test_step3_preprocessing.py::test_split_by_year_raises_without_year_column PASSED [ 32%]
tests/test_step3_preprocessing.py::test_split_features_target_never_returns_apkname PASSED [ 35%]
tests/test_step3_preprocessing.py::test_split_features_target_excludes_metadata_and_uses_float32 PASSED [ 38%]
tests/test_step3_preprocessing.py::test_split_features_target_raises_on_missing_label PASSED [ 41%]
tests/test_step3_preprocessing.py::test_split_features_target_raises_on_non_binary_label PASSED [ 44%]
tests/test_step3_preprocessing.py::test_train_and_test_have_identical_columns_in_same_order PASSED [ 47%]
tests/test_step3_preprocessing.py::test_make_pipeline_has_scaler_then_model_steps PASSED [ 50%]
tests/test_step3_preprocessing.py::test_make_pipeline_returns_independent_unfitted_steps PASSED [ 52%]
tests/test_step3_preprocessing.py::test_scaler_statistics_equal_training_only_values PASSED [ 55%]
tests/test_step3_preprocessing.py::test_scaled_training_columns_have_mean_near_zero_and_unit_std PASSED [ 58%]
tests/test_step3_preprocessing.py::test_test_data_is_transformed_not_refit PASSED [ 61%]
tests/test_step3_preprocessing.py::test_src_has_no_random_split_or_shuffle PASSED [ 64%]
tests/test_step3_preprocessing.py::test_format_years[years0-2014-2016] PASSED [ 67%]
tests/test_step3_preprocessing.py::test_format_years[years1-2014,2016] PASSED [ 70%]
tests/test_step3_preprocessing.py::test_format_years[years2-2017] PASSED [ 73%]
tests/test_step3_preprocessing.py::test_format_years_raises_on_empty PASSED [ 76%]
tests/test_step3_preprocessing.py::test_summarize_split_columns_and_counts PASSED [ 79%]
tests/test_step3_preprocessing.py::test_run_preprocessing_writes_summary_and_keeps_metadata PASSED [ 82%]
tests/test_step3_preprocessing.py::test_real_default_split_years PASSED  [ 85%]
tests/test_step3_preprocessing.py::test_real_split_shapes_and_rows_per_year PASSED [ 88%]
tests/test_step3_preprocessing.py::test_real_split_no_shared_years_or_rows PASSED [ 91%]
tests/test_step3_preprocessing.py::test_real_split_each_part_and_year_class_balanced PASSED [ 94%]
tests/test_step3_preprocessing.py::test_real_train_and_test_identical_columns PASSED [ 97%]
tests/test_step3_preprocessing.py::test_real_scaler_fit_on_training_years_only PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_accepts_disjoint_sets
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_overlap
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train0-test0]
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train1-test1]
PASSED tests/test_step3_preprocessing.py::test_split_by_year_parts_hold_only_their_own_years
PASSED tests/test_step3_preprocessing.py::test_split_by_year_train_and_test_share_no_years_or_rows
PASSED tests/test_step3_preprocessing.py::test_split_by_year_keeps_row_order_and_is_deterministic
PASSED tests/test_step3_preprocessing.py::test_split_by_year_raises_on_overlapping_years
PASSED tests/test_step3_preprocessing.py::test_split_by_year_raises_when_requested_year_has_no_rows
PASSED tests/test_step3_preprocessing.py::test_split_by_year_leaves_out_years_in_neither_set
PASSED tests/test_step3_preprocessing.py::test_split_by_year_raises_without_year_column
PASSED tests/test_step3_preprocessing.py::test_split_features_target_never_returns_apkname
PASSED tests/test_step3_preprocessing.py::test_split_features_target_excludes_metadata_and_uses_float32
PASSED tests/test_step3_preprocessing.py::test_split_features_target_raises_on_missing_label
PASSED tests/test_step3_preprocessing.py::test_split_features_target_raises_on_non_binary_label
PASSED tests/test_step3_preprocessing.py::test_train_and_test_have_identical_columns_in_same_order
PASSED tests/test_step3_preprocessing.py::test_make_pipeline_has_scaler_then_model_steps
PASSED tests/test_step3_preprocessing.py::test_make_pipeline_returns_independent_unfitted_steps
PASSED tests/test_step3_preprocessing.py::test_scaler_statistics_equal_training_only_values
PASSED tests/test_step3_preprocessing.py::test_scaled_training_columns_have_mean_near_zero_and_unit_std
PASSED tests/test_step3_preprocessing.py::test_test_data_is_transformed_not_refit
PASSED tests/test_step3_preprocessing.py::test_src_has_no_random_split_or_shuffle
PASSED tests/test_step3_preprocessing.py::test_format_years[years0-2014-2016]
PASSED tests/test_step3_preprocessing.py::test_format_years[years1-2014,2016]
PASSED tests/test_step3_preprocessing.py::test_format_years[years2-2017]
PASSED tests/test_step3_preprocessing.py::test_format_years_raises_on_empty
PASSED tests/test_step3_preprocessing.py::test_summarize_split_columns_and_counts
PASSED tests/test_step3_preprocessing.py::test_run_preprocessing_writes_summary_and_keeps_metadata
PASSED tests/test_step3_preprocessing.py::test_real_default_split_years
PASSED tests/test_step3_preprocessing.py::test_real_split_shapes_and_rows_per_year
PASSED tests/test_step3_preprocessing.py::test_real_split_no_shared_years_or_rows
PASSED tests/test_step3_preprocessing.py::test_real_split_each_part_and_year_class_balanced
PASSED tests/test_step3_preprocessing.py::test_real_train_and_test_identical_columns
PASSED tests/test_step3_preprocessing.py::test_real_scaler_fit_on_training_years_only
============================= 34 passed in 27.84s =============================
```

### Run 2: PASSED

- Time: 2026-11-01T13:40:31-06:00
- Commit: d380061
- Result: 34 passed in 27.38s
- Files: test_step3_preprocessing.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 34 items

tests/test_step3_preprocessing.py::test_assert_disjoint_years_accepts_disjoint_sets PASSED [  2%]
tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_overlap PASSED [  5%]
tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train0-test0] PASSED [  8%]
tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train1-test1] PASSED [ 11%]
tests/test_step3_preprocessing.py::test_split_by_year_parts_hold_only_their_own_years PASSED [ 14%]
tests/test_step3_preprocessing.py::test_split_by_year_train_and_test_share_no_years_or_rows PASSED [ 17%]
tests/test_step3_preprocessing.py::test_split_by_year_keeps_row_order_and_is_deterministic PASSED [ 20%]
tests/test_step3_preprocessing.py::test_split_by_year_raises_on_overlapping_years PASSED [ 23%]
tests/test_step3_preprocessing.py::test_split_by_year_raises_when_requested_year_has_no_rows PASSED [ 26%]
tests/test_step3_preprocessing.py::test_split_by_year_leaves_out_years_in_neither_set PASSED [ 29%]
tests/test_step3_preprocessing.py::test_split_by_year_raises_without_year_column PASSED [ 32%]
tests/test_step3_preprocessing.py::test_split_features_target_never_returns_apkname PASSED [ 35%]
tests/test_step3_preprocessing.py::test_split_features_target_excludes_metadata_and_uses_float32 PASSED [ 38%]
tests/test_step3_preprocessing.py::test_split_features_target_raises_on_missing_label PASSED [ 41%]
tests/test_step3_preprocessing.py::test_split_features_target_raises_on_non_binary_label PASSED [ 44%]
tests/test_step3_preprocessing.py::test_train_and_test_have_identical_columns_in_same_order PASSED [ 47%]
tests/test_step3_preprocessing.py::test_make_pipeline_has_scaler_then_model_steps PASSED [ 50%]
tests/test_step3_preprocessing.py::test_make_pipeline_returns_independent_unfitted_steps PASSED [ 52%]
tests/test_step3_preprocessing.py::test_scaler_statistics_equal_training_only_values PASSED [ 55%]
tests/test_step3_preprocessing.py::test_scaled_training_columns_have_mean_near_zero_and_unit_std PASSED [ 58%]
tests/test_step3_preprocessing.py::test_test_data_is_transformed_not_refit PASSED [ 61%]
tests/test_step3_preprocessing.py::test_src_has_no_random_split_or_shuffle PASSED [ 64%]
tests/test_step3_preprocessing.py::test_format_years[years0-2014-2016] PASSED [ 67%]
tests/test_step3_preprocessing.py::test_format_years[years1-2014,2016] PASSED [ 70%]
tests/test_step3_preprocessing.py::test_format_years[years2-2017] PASSED [ 73%]
tests/test_step3_preprocessing.py::test_format_years_raises_on_empty PASSED [ 76%]
tests/test_step3_preprocessing.py::test_summarize_split_columns_and_counts PASSED [ 79%]
tests/test_step3_preprocessing.py::test_run_preprocessing_writes_summary_and_keeps_metadata PASSED [ 82%]
tests/test_step3_preprocessing.py::test_real_default_split_years PASSED  [ 85%]
tests/test_step3_preprocessing.py::test_real_split_shapes_and_rows_per_year PASSED [ 88%]
tests/test_step3_preprocessing.py::test_real_split_no_shared_years_or_rows PASSED [ 91%]
tests/test_step3_preprocessing.py::test_real_split_each_part_and_year_class_balanced PASSED [ 94%]
tests/test_step3_preprocessing.py::test_real_train_and_test_identical_columns PASSED [ 97%]
tests/test_step3_preprocessing.py::test_real_scaler_fit_on_training_years_only PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_accepts_disjoint_sets
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_overlap
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train0-test0]
PASSED tests/test_step3_preprocessing.py::test_assert_disjoint_years_raises_on_empty_set[train1-test1]
PASSED tests/test_step3_preprocessing.py::test_split_by_year_parts_hold_only_their_own_years
PASSED tests/test_step3_preprocessing.py::test_split_by_year_train_and_test_share_no_years_or_rows
PASSED tests/test_step3_preprocessing.py::test_split_by_year_keeps_row_order_and_is_deterministic
PASSED tests/test_step3_preprocessing.py::test_split_by_year_raises_on_overlapping_years
PASSED tests/test_step3_preprocessing.py::test_split_by_year_raises_when_requested_year_has_no_rows
PASSED tests/test_step3_preprocessing.py::test_split_by_year_leaves_out_years_in_neither_set
PASSED tests/test_step3_preprocessing.py::test_split_by_year_raises_without_year_column
PASSED tests/test_step3_preprocessing.py::test_split_features_target_never_returns_apkname
PASSED tests/test_step3_preprocessing.py::test_split_features_target_excludes_metadata_and_uses_float32
PASSED tests/test_step3_preprocessing.py::test_split_features_target_raises_on_missing_label
PASSED tests/test_step3_preprocessing.py::test_split_features_target_raises_on_non_binary_label
PASSED tests/test_step3_preprocessing.py::test_train_and_test_have_identical_columns_in_same_order
PASSED tests/test_step3_preprocessing.py::test_make_pipeline_has_scaler_then_model_steps
PASSED tests/test_step3_preprocessing.py::test_make_pipeline_returns_independent_unfitted_steps
PASSED tests/test_step3_preprocessing.py::test_scaler_statistics_equal_training_only_values
PASSED tests/test_step3_preprocessing.py::test_scaled_training_columns_have_mean_near_zero_and_unit_std
PASSED tests/test_step3_preprocessing.py::test_test_data_is_transformed_not_refit
PASSED tests/test_step3_preprocessing.py::test_src_has_no_random_split_or_shuffle
PASSED tests/test_step3_preprocessing.py::test_format_years[years0-2014-2016]
PASSED tests/test_step3_preprocessing.py::test_format_years[years1-2014,2016]
PASSED tests/test_step3_preprocessing.py::test_format_years[years2-2017]
PASSED tests/test_step3_preprocessing.py::test_format_years_raises_on_empty
PASSED tests/test_step3_preprocessing.py::test_summarize_split_columns_and_counts
PASSED tests/test_step3_preprocessing.py::test_run_preprocessing_writes_summary_and_keeps_metadata
PASSED tests/test_step3_preprocessing.py::test_real_default_split_years
PASSED tests/test_step3_preprocessing.py::test_real_split_shapes_and_rows_per_year
PASSED tests/test_step3_preprocessing.py::test_real_split_no_shared_years_or_rows
PASSED tests/test_step3_preprocessing.py::test_real_split_each_part_and_year_class_balanced
PASSED tests/test_step3_preprocessing.py::test_real_train_and_test_identical_columns
PASSED tests/test_step3_preprocessing.py::test_real_scaler_fit_on_training_years_only
============================= 34 passed in 27.38s =============================
```
