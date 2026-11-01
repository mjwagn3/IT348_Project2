# Step 5 Test Log: Evaluate Classifier Performance

- Tester transcript: transcripts/29_2026-11-01_tester_step5.md

## Tests written (tester)

One row per test function.

| Test | What it checks (from the assignment or plan) |
| --- | --- |
| `test_compute_metrics_hand_checked_example` | PLAN Step 5: `compute_metrics([1,0,1,1,0],[1,0,0,1,1])` gives accuracy 0.6, precision/recall/F1 2/3 (hand-checked). |
| `test_compute_metrics_second_hand_checked_example` | A second hand-checked case (TP=1, FP=2, FN=3, TN=2): accuracy 3/8, precision 1/3, recall 1/4, F1 2/7. |
| `test_compute_metrics_matches_sklearn_on_random_labels` | (5 seeds) All four metrics equal the `sklearn.metrics` functions with `pos_label=1`. |
| `test_compute_metrics_accepts_pandas_and_numpy_inputs` | Lists, numpy arrays and pandas Series give the same metrics (ArrayLike signature). |
| `test_compute_metrics_returns_plain_floats_in_unit_interval` | Metric values are floats in [0, 1] (`dict[str, float]`). |
| `test_malware_is_the_positive_class` | AGENTS.md/PLAN: malware (1) is positive; swapping labels changes precision and recall as expected, accuracy unchanged. |
| `test_all_wrong_predictions_do_not_crash` | PLAN: all-wrong / no-malware predictions give 0 without errors (`zero_division=0`). |
| `test_compute_metrics_rejects_bad_input` | PLAN Step 5 additions: `ValueError` for empty labels or mismatched lengths. |
| `test_confusion_counts_hand_checked` | PLAN: `confusion_counts` gives tn=1, fp=1, fn=1, tp=2 on the hand example, as ints. |
| `test_confusion_counts_matches_sklearn_and_handles_one_class` | Counts match sklearn `confusion_matrix(labels=[0,1])`, all four keys present with one class only; length mismatch raises. |
| `test_evaluate_overall_table_has_one_row_per_classifier_and_all_columns` | PLAN: one row per classifier with columns classifier, n_rows, accuracy, precision, recall, f1, tn, fp, fn, tp; counts sum to n_rows. |
| `test_evaluate_overall_scores_the_held_out_rows_not_the_training_rows` | Evaluation uses the held-out split: metrics equal sklearn on the test-set predictions (a drifted year far from the training score), n_rows = len(X_test). |
| `test_evaluate_overall_does_not_fit` | PLAN: `evaluate_overall` only predicts; with every fit method mocked to raise it still works and scaler/model state is unchanged. |
| `test_evaluate_overall_rejects_bad_input` | PLAN Step 5 additions: `ValueError` for empty `models` or X_test/y_test length mismatch. |
| `test_save_table_creates_parent_folder` | PLAN: `save_table` writes a CSV (no index) and creates the parent folder. |
| `test_run_evaluation_passes_test_split_to_evaluate_overall` | `run_evaluation` passes X_test/y_test (not training data) to `evaluate_overall`, never fits, and the saved `step5_overall_metrics.csv` has the test-set metrics. |
| `test_metrics_module_has_no_project_imports` | PLAN (P2, static): `src/metrics.py` imports nothing from `src`. |
| `test_evaluation_module_never_fits` | Leakage (static): `src/evaluation.py` calls no fit/fit_transform/partial_fit and no `train_test_split`. |
| `test_real_overall_metrics_table` | Real data (skipped without input_data/ or the results CSV): >= 2 classifiers, n_rows = 45,000 (balanced), metrics in [0,1], accuracy > 0.5, metrics consistent with confusion counts. |

## Failures and decisions (student)

One row per failing test. Decision is "Accepted" (the test is right; the builder fixes the code) or "Rejected" (the test is wrong; the tester fixes the test). Add the commit with the fix.

| Test | Cause | Decision | Fixed in commit |
| --- | --- | --- | --- |

## Runs (added by `python harness.py test N`; do not edit)

### Run 1: PASSED

- Time: 2026-11-01T14:13:35-06:00
- Commit: f9f1f7a
- Result: 23 passed in 2.79s
- Files: test_step5_evaluation.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 23 items

tests/test_step5_evaluation.py::test_compute_metrics_hand_checked_example PASSED [  4%]
tests/test_step5_evaluation.py::test_compute_metrics_second_hand_checked_example PASSED [  8%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[0] PASSED [ 13%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[1] PASSED [ 17%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[2] PASSED [ 21%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[3] PASSED [ 26%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[4] PASSED [ 30%]
tests/test_step5_evaluation.py::test_compute_metrics_accepts_pandas_and_numpy_inputs PASSED [ 34%]
tests/test_step5_evaluation.py::test_compute_metrics_returns_plain_floats_in_unit_interval PASSED [ 39%]
tests/test_step5_evaluation.py::test_malware_is_the_positive_class PASSED [ 43%]
tests/test_step5_evaluation.py::test_all_wrong_predictions_do_not_crash PASSED [ 47%]
tests/test_step5_evaluation.py::test_compute_metrics_rejects_bad_input PASSED [ 52%]
tests/test_step5_evaluation.py::test_confusion_counts_hand_checked PASSED [ 56%]
tests/test_step5_evaluation.py::test_confusion_counts_matches_sklearn_and_handles_one_class PASSED [ 60%]
tests/test_step5_evaluation.py::test_evaluate_overall_table_has_one_row_per_classifier_and_all_columns PASSED [ 65%]
tests/test_step5_evaluation.py::test_evaluate_overall_scores_the_held_out_rows_not_the_training_rows PASSED [ 69%]
tests/test_step5_evaluation.py::test_evaluate_overall_does_not_fit PASSED [ 73%]
tests/test_step5_evaluation.py::test_evaluate_overall_rejects_bad_input PASSED [ 78%]
tests/test_step5_evaluation.py::test_save_table_creates_parent_folder PASSED [ 82%]
tests/test_step5_evaluation.py::test_run_evaluation_passes_test_split_to_evaluate_overall PASSED [ 86%]
tests/test_step5_evaluation.py::test_metrics_module_has_no_project_imports PASSED [ 91%]
tests/test_step5_evaluation.py::test_evaluation_module_never_fits PASSED [ 95%]
tests/test_step5_evaluation.py::test_real_overall_metrics_table PASSED   [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step5_evaluation.py::test_compute_metrics_hand_checked_example
PASSED tests/test_step5_evaluation.py::test_compute_metrics_second_hand_checked_example
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[0]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[1]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[2]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[3]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[4]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_accepts_pandas_and_numpy_inputs
PASSED tests/test_step5_evaluation.py::test_compute_metrics_returns_plain_floats_in_unit_interval
PASSED tests/test_step5_evaluation.py::test_malware_is_the_positive_class
PASSED tests/test_step5_evaluation.py::test_all_wrong_predictions_do_not_crash
PASSED tests/test_step5_evaluation.py::test_compute_metrics_rejects_bad_input
PASSED tests/test_step5_evaluation.py::test_confusion_counts_hand_checked
PASSED tests/test_step5_evaluation.py::test_confusion_counts_matches_sklearn_and_handles_one_class
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_table_has_one_row_per_classifier_and_all_columns
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_scores_the_held_out_rows_not_the_training_rows
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_does_not_fit
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_rejects_bad_input
PASSED tests/test_step5_evaluation.py::test_save_table_creates_parent_folder
PASSED tests/test_step5_evaluation.py::test_run_evaluation_passes_test_split_to_evaluate_overall
PASSED tests/test_step5_evaluation.py::test_metrics_module_has_no_project_imports
PASSED tests/test_step5_evaluation.py::test_evaluation_module_never_fits
PASSED tests/test_step5_evaluation.py::test_real_overall_metrics_table
============================= 23 passed in 2.79s ==============================
```

### Run 2: PASSED

- Time: 2026-11-01T14:21:05-06:00
- Commit: 8d48fae
- Result: 23 passed in 3.31s
- Files: test_step5_evaluation.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 23 items

tests/test_step5_evaluation.py::test_compute_metrics_hand_checked_example PASSED [  4%]
tests/test_step5_evaluation.py::test_compute_metrics_second_hand_checked_example PASSED [  8%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[0] PASSED [ 13%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[1] PASSED [ 17%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[2] PASSED [ 21%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[3] PASSED [ 26%]
tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[4] PASSED [ 30%]
tests/test_step5_evaluation.py::test_compute_metrics_accepts_pandas_and_numpy_inputs PASSED [ 34%]
tests/test_step5_evaluation.py::test_compute_metrics_returns_plain_floats_in_unit_interval PASSED [ 39%]
tests/test_step5_evaluation.py::test_malware_is_the_positive_class PASSED [ 43%]
tests/test_step5_evaluation.py::test_all_wrong_predictions_do_not_crash PASSED [ 47%]
tests/test_step5_evaluation.py::test_compute_metrics_rejects_bad_input PASSED [ 52%]
tests/test_step5_evaluation.py::test_confusion_counts_hand_checked PASSED [ 56%]
tests/test_step5_evaluation.py::test_confusion_counts_matches_sklearn_and_handles_one_class PASSED [ 60%]
tests/test_step5_evaluation.py::test_evaluate_overall_table_has_one_row_per_classifier_and_all_columns PASSED [ 65%]
tests/test_step5_evaluation.py::test_evaluate_overall_scores_the_held_out_rows_not_the_training_rows PASSED [ 69%]
tests/test_step5_evaluation.py::test_evaluate_overall_does_not_fit PASSED [ 73%]
tests/test_step5_evaluation.py::test_evaluate_overall_rejects_bad_input PASSED [ 78%]
tests/test_step5_evaluation.py::test_save_table_creates_parent_folder PASSED [ 82%]
tests/test_step5_evaluation.py::test_run_evaluation_passes_test_split_to_evaluate_overall PASSED [ 86%]
tests/test_step5_evaluation.py::test_metrics_module_has_no_project_imports PASSED [ 91%]
tests/test_step5_evaluation.py::test_evaluation_module_never_fits PASSED [ 95%]
tests/test_step5_evaluation.py::test_real_overall_metrics_table PASSED   [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step5_evaluation.py::test_compute_metrics_hand_checked_example
PASSED tests/test_step5_evaluation.py::test_compute_metrics_second_hand_checked_example
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[0]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[1]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[2]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[3]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_matches_sklearn_on_random_labels[4]
PASSED tests/test_step5_evaluation.py::test_compute_metrics_accepts_pandas_and_numpy_inputs
PASSED tests/test_step5_evaluation.py::test_compute_metrics_returns_plain_floats_in_unit_interval
PASSED tests/test_step5_evaluation.py::test_malware_is_the_positive_class
PASSED tests/test_step5_evaluation.py::test_all_wrong_predictions_do_not_crash
PASSED tests/test_step5_evaluation.py::test_compute_metrics_rejects_bad_input
PASSED tests/test_step5_evaluation.py::test_confusion_counts_hand_checked
PASSED tests/test_step5_evaluation.py::test_confusion_counts_matches_sklearn_and_handles_one_class
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_table_has_one_row_per_classifier_and_all_columns
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_scores_the_held_out_rows_not_the_training_rows
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_does_not_fit
PASSED tests/test_step5_evaluation.py::test_evaluate_overall_rejects_bad_input
PASSED tests/test_step5_evaluation.py::test_save_table_creates_parent_folder
PASSED tests/test_step5_evaluation.py::test_run_evaluation_passes_test_split_to_evaluate_overall
PASSED tests/test_step5_evaluation.py::test_metrics_module_has_no_project_imports
PASSED tests/test_step5_evaluation.py::test_evaluation_module_never_fits
PASSED tests/test_step5_evaluation.py::test_real_overall_metrics_table
============================= 23 passed in 3.31s ==============================
```
