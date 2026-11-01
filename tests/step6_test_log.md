# Step 6 Test Log: Test Data Prediction

- Tester transcript: transcripts/33_2026-11-01_tester_step6.md

## Tests written (tester)

One row per test function.

| Test | What it checks (from the assignment or plan) |
| --- | --- |
| `test_one_row_per_classifier_per_year` | `evaluate_per_year` returns exactly one row per (classifier, year), and each classifier covers every year in `test_df` (PLAN Step 6 tests; lead requirement). |
| `test_columns_are_the_planned_per_year_columns` | Columns are `classifier, year, n_rows, accuracy, precision, recall, f1, tn, fp, fn, tp` in that order (PLAN `PER_YEAR_COLUMNS`). |
| `test_rows_ordered_by_model_then_year` | Rows are in `models` order, then by year ascending (PLAN Step 6 additions). |
| `test_years_equal_the_years_in_test_df_even_if_unordered` | With shuffled, interleaved rows, the output years still equal the years in `test_df`. |
| `test_n_rows_per_year_match_the_year_sizes` | `n_rows` equals each year's row count and `tn+fp+fn+tp == n_rows`. |
| `test_all_metric_values_are_between_0_and_1` | Every accuracy, precision, recall and F1 value is finite and in [0, 1] (lead requirement). |
| `test_each_row_equals_compute_metrics_on_that_year_alone` | Each row's metrics and confusion counts equal `compute_metrics`/`confusion_counts` on that year's rows alone (PLAN Step 6 tests). |
| `test_drifted_year_scores_lower_than_undrifted_year` | A synthetic drifted (flipped-signal) year scores clearly lower than an undrifted one, so years are scored separately (ASSIGNMENT "Analyze Performance on Drifted Data"). |
| `test_malware_is_the_positive_class_per_year` | Predicting all-malware on a balanced year gives recall 1, precision 0.5, tp = fp = n/2 (AGENTS: malware = 1 is positive). |
| `test_metadata_columns_are_not_passed_as_features` | `predict` receives only the feature columns, never `label`, `year`, `source_file` or `apkname` (AGENTS). |
| `test_predict_called_once_per_year_with_that_years_rows_only` | `predict` is called once per year with exactly that year's rows. |
| `test_evaluate_per_year_does_not_fit` | With every fit-like method mocked to raise, evaluation still runs and gives the same table (PLAN: predict only, no fitting on test years). |
| `test_scaler_state_unchanged_after_evaluation` | The fitted scaler's `mean_` is unchanged after per-year evaluation (no refit on test years). |
| `test_frame_with_a_training_year_gets_a_row_for_it` | `evaluate_per_year` scores any year it is given, so `main` must pass only test years (PLAN Step 6 tests). |
| `test_run_per_year_evaluation_rejects_training_years` | `run_per_year_evaluation` raises `ValueError` when `test_df` includes a training year (PLAN guard 1). |
| `test_run_per_year_evaluation_writes_outputs_for_test_years` | `run_per_year_evaluation` scores exactly 2017–2021 and writes `step6_per_year_metrics.csv`, `step6_accuracy_by_year.csv` (`year` + one column per classifier) and the PNG (PLAN Step 6 additions). |
| `test_run_per_year_evaluation_checks_against_step5_overall` | A consistent Step 5 table passes the cross-check; one with a wrong `n_rows` raises `ValueError` (PLAN Step 6 additions). |
| `test_main_scores_exactly_the_test_years` | `config.TEST_YEARS` is 2017–2021 and disjoint from `TRAIN_YEARS` (AGENTS default split). |
| `test_evaluate_per_year_rejects_bad_input` | `ValueError` for empty `models`, empty `test_df`, or no `year` column (PLAN input checks). |
| `test_accuracy_by_year_table_shape_and_values` | Wide table has rows = years (ascending), columns = classifiers in input order, values equal the long-table accuracies, all in [0, 1]. |
| `test_accuracy_by_year_table_rejects_duplicates_and_missing_columns` | `ValueError` on a duplicate (classifier, year) row or a missing column (PLAN input checks). |
| `test_real_per_year_one_entry_per_test_year_per_classifier` | Real data: at least two classifiers, one row per test year per classifier, years exactly 2017–2021, `n_rows` 18,000/18,000/3,000/3,000/3,000 (AGENTS table). |
| `test_real_per_year_metrics_in_unit_interval` | Real data: every metric in [0, 1], confusion counts sum to `n_rows`, accuracy equals `(tn+tp)/n_rows`. |
| `test_real_per_year_adds_up_to_step5_overall` | Real data: per classifier, per-year `n_rows` sum to 45,000 and confusion counts sum to the Step 5 values; row-weighted accuracy equals Step 5 accuracy within 1e-9 (PLAN Step 6 tests). |
| `test_real_accuracy_by_year_table_matches_long_table` | Real data: `step6_accuracy_by_year.csv` has years 2017–2021, columns `year` + classifiers, and values equal the long table's accuracies. |

## Failures and decisions (student)

One row per failing test. Decision is "Accepted" (the test is right; the builder fixes the code) or "Rejected" (the test is wrong; the tester fixes the test). Add the commit with the fix.

| Test | Cause | Decision | Fixed in commit |
| --- | --- | --- | --- |

## Runs (added by `python harness.py test N`; do not edit)

### Run 1: PASSED

- Time: 2026-11-01T14:33:32-06:00
- Commit: 67d71ef
- Result: 25 passed in 5.57s
- Files: test_step6_per_year.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 25 items

tests/test_step6_per_year.py::test_one_row_per_classifier_per_year PASSED [  4%]
tests/test_step6_per_year.py::test_columns_are_the_planned_per_year_columns PASSED [  8%]
tests/test_step6_per_year.py::test_rows_ordered_by_model_then_year PASSED [ 12%]
tests/test_step6_per_year.py::test_years_equal_the_years_in_test_df_even_if_unordered PASSED [ 16%]
tests/test_step6_per_year.py::test_n_rows_per_year_match_the_year_sizes PASSED [ 20%]
tests/test_step6_per_year.py::test_all_metric_values_are_between_0_and_1 PASSED [ 24%]
tests/test_step6_per_year.py::test_each_row_equals_compute_metrics_on_that_year_alone PASSED [ 28%]
tests/test_step6_per_year.py::test_drifted_year_scores_lower_than_undrifted_year PASSED [ 32%]
tests/test_step6_per_year.py::test_malware_is_the_positive_class_per_year PASSED [ 36%]
tests/test_step6_per_year.py::test_metadata_columns_are_not_passed_as_features PASSED [ 40%]
tests/test_step6_per_year.py::test_predict_called_once_per_year_with_that_years_rows_only PASSED [ 44%]
tests/test_step6_per_year.py::test_evaluate_per_year_does_not_fit PASSED [ 48%]
tests/test_step6_per_year.py::test_scaler_state_unchanged_after_evaluation PASSED [ 52%]
tests/test_step6_per_year.py::test_frame_with_a_training_year_gets_a_row_for_it PASSED [ 56%]
tests/test_step6_per_year.py::test_run_per_year_evaluation_rejects_training_years PASSED [ 60%]
tests/test_step6_per_year.py::test_run_per_year_evaluation_writes_outputs_for_test_years PASSED [ 64%]
tests/test_step6_per_year.py::test_run_per_year_evaluation_checks_against_step5_overall PASSED [ 68%]
tests/test_step6_per_year.py::test_main_scores_exactly_the_test_years PASSED [ 72%]
tests/test_step6_per_year.py::test_evaluate_per_year_rejects_bad_input PASSED [ 76%]
tests/test_step6_per_year.py::test_accuracy_by_year_table_shape_and_values PASSED [ 80%]
tests/test_step6_per_year.py::test_accuracy_by_year_table_rejects_duplicates_and_missing_columns PASSED [ 84%]
tests/test_step6_per_year.py::test_real_per_year_one_entry_per_test_year_per_classifier PASSED [ 88%]
tests/test_step6_per_year.py::test_real_per_year_metrics_in_unit_interval PASSED [ 92%]
tests/test_step6_per_year.py::test_real_per_year_adds_up_to_step5_overall PASSED [ 96%]
tests/test_step6_per_year.py::test_real_accuracy_by_year_table_matches_long_table PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step6_per_year.py::test_one_row_per_classifier_per_year
PASSED tests/test_step6_per_year.py::test_columns_are_the_planned_per_year_columns
PASSED tests/test_step6_per_year.py::test_rows_ordered_by_model_then_year
PASSED tests/test_step6_per_year.py::test_years_equal_the_years_in_test_df_even_if_unordered
PASSED tests/test_step6_per_year.py::test_n_rows_per_year_match_the_year_sizes
PASSED tests/test_step6_per_year.py::test_all_metric_values_are_between_0_and_1
PASSED tests/test_step6_per_year.py::test_each_row_equals_compute_metrics_on_that_year_alone
PASSED tests/test_step6_per_year.py::test_drifted_year_scores_lower_than_undrifted_year
PASSED tests/test_step6_per_year.py::test_malware_is_the_positive_class_per_year
PASSED tests/test_step6_per_year.py::test_metadata_columns_are_not_passed_as_features
PASSED tests/test_step6_per_year.py::test_predict_called_once_per_year_with_that_years_rows_only
PASSED tests/test_step6_per_year.py::test_evaluate_per_year_does_not_fit
PASSED tests/test_step6_per_year.py::test_scaler_state_unchanged_after_evaluation
PASSED tests/test_step6_per_year.py::test_frame_with_a_training_year_gets_a_row_for_it
PASSED tests/test_step6_per_year.py::test_run_per_year_evaluation_rejects_training_years
PASSED tests/test_step6_per_year.py::test_run_per_year_evaluation_writes_outputs_for_test_years
PASSED tests/test_step6_per_year.py::test_run_per_year_evaluation_checks_against_step5_overall
PASSED tests/test_step6_per_year.py::test_main_scores_exactly_the_test_years
PASSED tests/test_step6_per_year.py::test_evaluate_per_year_rejects_bad_input
PASSED tests/test_step6_per_year.py::test_accuracy_by_year_table_shape_and_values
PASSED tests/test_step6_per_year.py::test_accuracy_by_year_table_rejects_duplicates_and_missing_columns
PASSED tests/test_step6_per_year.py::test_real_per_year_one_entry_per_test_year_per_classifier
PASSED tests/test_step6_per_year.py::test_real_per_year_metrics_in_unit_interval
PASSED tests/test_step6_per_year.py::test_real_per_year_adds_up_to_step5_overall
PASSED tests/test_step6_per_year.py::test_real_accuracy_by_year_table_matches_long_table
============================= 25 passed in 5.57s ==============================
```

### Run 2: PASSED

- Time: 2026-11-01T14:43:54-06:00
- Commit: d63a1c1
- Result: 25 passed in 5.80s
- Files: test_step6_per_year.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 25 items

tests/test_step6_per_year.py::test_one_row_per_classifier_per_year PASSED [  4%]
tests/test_step6_per_year.py::test_columns_are_the_planned_per_year_columns PASSED [  8%]
tests/test_step6_per_year.py::test_rows_ordered_by_model_then_year PASSED [ 12%]
tests/test_step6_per_year.py::test_years_equal_the_years_in_test_df_even_if_unordered PASSED [ 16%]
tests/test_step6_per_year.py::test_n_rows_per_year_match_the_year_sizes PASSED [ 20%]
tests/test_step6_per_year.py::test_all_metric_values_are_between_0_and_1 PASSED [ 24%]
tests/test_step6_per_year.py::test_each_row_equals_compute_metrics_on_that_year_alone PASSED [ 28%]
tests/test_step6_per_year.py::test_drifted_year_scores_lower_than_undrifted_year PASSED [ 32%]
tests/test_step6_per_year.py::test_malware_is_the_positive_class_per_year PASSED [ 36%]
tests/test_step6_per_year.py::test_metadata_columns_are_not_passed_as_features PASSED [ 40%]
tests/test_step6_per_year.py::test_predict_called_once_per_year_with_that_years_rows_only PASSED [ 44%]
tests/test_step6_per_year.py::test_evaluate_per_year_does_not_fit PASSED [ 48%]
tests/test_step6_per_year.py::test_scaler_state_unchanged_after_evaluation PASSED [ 52%]
tests/test_step6_per_year.py::test_frame_with_a_training_year_gets_a_row_for_it PASSED [ 56%]
tests/test_step6_per_year.py::test_run_per_year_evaluation_rejects_training_years PASSED [ 60%]
tests/test_step6_per_year.py::test_run_per_year_evaluation_writes_outputs_for_test_years PASSED [ 64%]
tests/test_step6_per_year.py::test_run_per_year_evaluation_checks_against_step5_overall PASSED [ 68%]
tests/test_step6_per_year.py::test_main_scores_exactly_the_test_years PASSED [ 72%]
tests/test_step6_per_year.py::test_evaluate_per_year_rejects_bad_input PASSED [ 76%]
tests/test_step6_per_year.py::test_accuracy_by_year_table_shape_and_values PASSED [ 80%]
tests/test_step6_per_year.py::test_accuracy_by_year_table_rejects_duplicates_and_missing_columns PASSED [ 84%]
tests/test_step6_per_year.py::test_real_per_year_one_entry_per_test_year_per_classifier PASSED [ 88%]
tests/test_step6_per_year.py::test_real_per_year_metrics_in_unit_interval PASSED [ 92%]
tests/test_step6_per_year.py::test_real_per_year_adds_up_to_step5_overall PASSED [ 96%]
tests/test_step6_per_year.py::test_real_accuracy_by_year_table_matches_long_table PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step6_per_year.py::test_one_row_per_classifier_per_year
PASSED tests/test_step6_per_year.py::test_columns_are_the_planned_per_year_columns
PASSED tests/test_step6_per_year.py::test_rows_ordered_by_model_then_year
PASSED tests/test_step6_per_year.py::test_years_equal_the_years_in_test_df_even_if_unordered
PASSED tests/test_step6_per_year.py::test_n_rows_per_year_match_the_year_sizes
PASSED tests/test_step6_per_year.py::test_all_metric_values_are_between_0_and_1
PASSED tests/test_step6_per_year.py::test_each_row_equals_compute_metrics_on_that_year_alone
PASSED tests/test_step6_per_year.py::test_drifted_year_scores_lower_than_undrifted_year
PASSED tests/test_step6_per_year.py::test_malware_is_the_positive_class_per_year
PASSED tests/test_step6_per_year.py::test_metadata_columns_are_not_passed_as_features
PASSED tests/test_step6_per_year.py::test_predict_called_once_per_year_with_that_years_rows_only
PASSED tests/test_step6_per_year.py::test_evaluate_per_year_does_not_fit
PASSED tests/test_step6_per_year.py::test_scaler_state_unchanged_after_evaluation
PASSED tests/test_step6_per_year.py::test_frame_with_a_training_year_gets_a_row_for_it
PASSED tests/test_step6_per_year.py::test_run_per_year_evaluation_rejects_training_years
PASSED tests/test_step6_per_year.py::test_run_per_year_evaluation_writes_outputs_for_test_years
PASSED tests/test_step6_per_year.py::test_run_per_year_evaluation_checks_against_step5_overall
PASSED tests/test_step6_per_year.py::test_main_scores_exactly_the_test_years
PASSED tests/test_step6_per_year.py::test_evaluate_per_year_rejects_bad_input
PASSED tests/test_step6_per_year.py::test_accuracy_by_year_table_shape_and_values
PASSED tests/test_step6_per_year.py::test_accuracy_by_year_table_rejects_duplicates_and_missing_columns
PASSED tests/test_step6_per_year.py::test_real_per_year_one_entry_per_test_year_per_classifier
PASSED tests/test_step6_per_year.py::test_real_per_year_metrics_in_unit_interval
PASSED tests/test_step6_per_year.py::test_real_per_year_adds_up_to_step5_overall
PASSED tests/test_step6_per_year.py::test_real_accuracy_by_year_table_matches_long_table
============================= 25 passed in 5.80s ==============================
```
