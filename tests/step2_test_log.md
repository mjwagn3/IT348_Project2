# Step 2 Test Log: Handle Data Drift

**Date:** 2026-10-28
**Tester:** fresh tester session (inputs: `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md`, `src/` signatures only)
**Test file:** `tests/test_step2_drift.py`
**Command:** `python -m pytest tests/ -v` (from the project root)

## Summary

- Step 2 tests: **33** (29 passed, 0 failed, 4 skipped).
- Whole suite: 113 collected, **109 passed, 4 skipped, 0 failed** (Step 1's 80 tests unchanged and still pass).
- The 4 skips are the static "does not import `drift`" checks for `preprocessing.py`, `models.py`, `evaluation.py` and `sustainable.py`, which do not exist yet (Steps 3–7). They will run automatically once those modules exist. `test_only_main_imports_drift` covers the existing modules now.
- Real-data tests ran (input_data/ present). To keep runtime low they use one full-row year pair (2019 vs 2021, 3,000 rows each) plus a deterministic subsample (first 150 rows per year and class, no shuffle) for the 8 × 8 matrix and the train-vs-test top features, as PLAN.md allows ("It may use `max_rows_per_year` for speed"). `drift.py` has no `max_rows_per_year` argument, so the subsample is built in the test.

## Tests and what they check

### `ks_drift` (synthetic)
| Test | Checks |
|------|--------|
| `test_ks_drift_output_columns_and_one_row_per_feature` | Columns are exactly `feature`, `ks_statistic`, `p_value`; one row per feature. |
| `test_identical_samples_give_zero_statistic` | Identical samples in two years give statistic 0 (and p-value 1) for every feature. |
| `test_non_overlapping_feature_gives_statistic_one_and_ranks_first` | A feature that is all 0 vs. all 5 gets statistic 1.0 and ranks first; an unchanged feature gets 0. |
| `test_ks_drift_matches_scipy_ks_2samp_directly` | Hand-made two-feature case: statistic and p-value equal `scipy.stats.ks_2samp` called directly. |
| `test_ks_drift_matches_scipy_on_random_pooled_years` | With `years_a` pooling two years, results equal `ks_2samp` on the pooled rows vs. the other year's rows. |
| `test_constant_equal_feature_gives_zero_and_p_one_without_error` | Constant and equal features (all 0, all 7) give statistic 0.0, p-value 1.0, no NaN, no error. |
| `test_constant_but_different_feature_is_tested_not_skipped` | Constant in both samples but with different values is treated as full drift (statistic 1, p < 1), not as "no drift". |
| `test_ks_drift_sorted_by_statistic_descending` | Output sorted by `ks_statistic` descending. |
| `test_ks_drift_statistics_and_pvalues_in_unit_interval` | All statistics and p-values are in [0, 1]. |
| `test_metadata_never_tested_as_feature` | `label`, `year`, `source_file` never appear in `feature`. |
| `test_apkname_never_tested_even_if_present` | Even if a frame still has an `apkname` column, it is not tested (guard 5). |
| `test_label_does_not_change_ks_result` | Flipping `label` does not change any result (label is not a feature). |
| `test_ks_drift_does_not_modify_input` | The input DataFrame is unchanged. |

### `drift_matrix` (synthetic)
| Test | Checks |
|------|--------|
| `test_drift_matrix_returns_two_year_by_year_frames` | Returns a tuple of two DataFrames, each 4 × 4, indexed and columned by the given years in order. |
| `test_drift_matrix_symmetric_with_zero_diagonal` | Both matrices are symmetric with a 0.0 diagonal. |
| `test_drift_matrix_values_in_unit_interval` | All entries are in [0, 1]. |
| `test_drift_matrix_mean_ks_equals_mean_of_ks_drift` | Entry (a, b) of the mean-KS matrix equals the mean of `ks_drift(a, b)` statistics; the share matrix equals the fraction of p < 0.05. |
| `test_drift_matrix_alpha_changes_share` | A tiny alpha never gives a larger share than alpha = 1.0; with alpha = 1.0 the share equals the fraction of p < 1. |
| `test_drift_matrix_identical_years_give_zero` | Identical years give an all-zero matrix for both outputs. |

### `top_drifting_features` (synthetic)
| Test | Checks |
|------|--------|
| `test_top_drifting_features_columns_and_at_most_n_per_year` | Columns `compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`; at most `n` rows per compare year; every compare year present; n > #features returns all features, no more. |
| `test_top_drifting_features_sorted_within_year` | Sorted by statistic (descending) within each compare year. |
| `test_top_drifting_features_match_ks_drift_and_means` | Top-n statistics equal the n largest from `ks_drift` (pooled reference vs. compare year); p-values match; `mean_reference` / `mean_compare` equal hand-computed means. |
| `test_top_drifting_features_ranks_shifted_feature_first` | A feature that moves from 0 to 5 is the single top feature with statistic 1.0. |
| `test_top_drifting_features_excludes_metadata` | No metadata column in `feature`. |

### Static checks (guard 7, R14: drift is for reporting only)
| Test | Checks |
|------|--------|
| `test_model_modules_do_not_import_drift[preprocessing.py / models.py / evaluation.py / sustainable.py]` | AST check: these modules do not import `drift`. Skipped while the module does not exist yet. |
| `test_only_main_imports_drift` | AST check over every `src/*.py`: the only importer of `drift` is `main.py` (so drift output cannot feed feature selection or modelling). |

### Real data (skipped only if `input_data/` is missing)
| Test | Checks |
|------|--------|
| `test_real_pair_has_all_features_and_valid_range` | Full-row KS for 2019 vs 2021: exactly 1,848 rows, the set of features equals the 1,848 feature columns, no metadata, statistics and p-values in [0, 1], sorted descending. |
| `test_real_pair_top_feature_matches_scipy` | The top real feature's statistic and p-value equal `scipy.stats.ks_2samp` on the raw columns. |
| `test_real_drift_matrix_8x8_symmetric_zero_diag` | On the deterministic subsample, both matrices are 8 × 8 for 2014–2021, symmetric, zero diagonal, values in [0, 1]. |
| `test_real_top_features_train_vs_test` | `top_drifting_features(TRAIN_YEARS → TEST_YEARS, n=20)`: right columns, all 5 test years, ≤ 20 per year, only names from the 1,848 feature columns, no metadata, values in [0, 1]. |

## Failing tests

None. All Step 2 tests passed; 4 were skipped because the modules they check (Steps 3–7) do not exist yet.

## Full pytest output

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
plugins: anyio-4.15.1
collecting ... collected 113 items

tests/test_step1_data.py::test_parse_file_name_malware PASSED            [  0%]
tests/test_step1_data.py::test_parse_file_name_benign PASSED             [  1%]
tests/test_step1_data.py::test_parse_file_name_full_path_and_path_object PASSED [  2%]
tests/test_step1_data.py::test_parse_file_name_returns_ints PASSED       [  3%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_unknown_api.csv] PASSED [  4%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[2017_malware.csv] PASSED [  5%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_17_malware_api.csv] PASSED [  6%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_malware_api.txt] PASSED [  7%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_Malware_api.csv] PASSED [  7%]
tests/test_step1_data.py::test_drop_first_column_by_position PASSED      [  8%]
tests/test_step1_data.py::test_drop_first_column_is_positional_not_by_name PASSED [  9%]
tests/test_step1_data.py::test_drop_first_column_keeps_row_order PASSED  [ 10%]
tests/test_step1_data.py::test_drop_first_column_returns_copy PASSED     [ 11%]
tests/test_step1_data.py::test_drop_first_column_one_column_raises PASSED [ 12%]
tests/test_step1_data.py::test_load_file_shape_and_columns PASSED        [ 13%]
tests/test_step1_data.py::test_load_file_header_not_data_and_values_unchanged PASSED [ 14%]
tests/test_step1_data.py::test_load_file_metadata_from_file_name PASSED  [ 15%]
tests/test_step1_data.py::test_load_file_feature_dtypes_int32 PASSED     [ 15%]
tests/test_step1_data.py::test_load_file_first_column_not_apkname_raises PASSED [ 16%]
tests/test_step1_data.py::test_load_file_invalid_name_raises PASSED      [ 17%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[year] PASSED [ 18%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[label] PASSED [ 19%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[source_file] PASSED [ 20%]
tests/test_step1_data.py::test_check_columns_identical_passes_for_same_columns PASSED [ 21%]
tests/test_step1_data.py::test_check_columns_identical_different_name_same_year_raises PASSED [ 22%]
tests/test_step1_data.py::test_check_columns_identical_different_order_same_year_raises PASSED [ 23%]
tests/test_step1_data.py::test_check_columns_identical_checks_every_file_not_only_pairs PASSED [ 23%]
tests/test_step1_data.py::test_list_data_files_ignores_non_csv PASSED    [ 24%]
tests/test_step1_data.py::test_list_data_files_missing_folder_raises PASSED [ 25%]
tests/test_step1_data.py::test_list_data_files_empty_folder_raises PASSED [ 26%]
tests/test_step1_data.py::test_load_dataset_synthetic_combines_all_files PASSED [ 27%]
tests/test_step1_data.py::test_load_dataset_synthetic_mismatched_columns_raises PASSED [ 28%]
tests/test_step1_data.py::test_summarize_dataset_synthetic PASSED        [ 29%]
tests/test_step1_data.py::test_config_random_state PASSED                [ 30%]
tests/test_step1_data.py::test_config_data_dir_from_project_root PASSED  [ 30%]
tests/test_step1_data.py::test_config_constants_match_agents_md PASSED   [ 31%]
tests/test_step1_data.py::test_real_sixteen_files_two_per_year PASSED    [ 32%]
tests/test_step1_data.py::test_real_raw_files_have_1849_columns_first_is_apkname PASSED [ 33%]
tests/test_step1_data.py::test_real_total_rows PASSED                    [ 34%]
tests/test_step1_data.py::test_real_rows_per_file PASSED                 [ 35%]
tests/test_step1_data.py::test_real_feature_columns_after_drop PASSED    [ 36%]
tests/test_step1_data.py::test_real_balanced_classes_per_year PASSED     [ 37%]
tests/test_step1_data.py::test_real_labels_and_years PASSED              [ 38%]
tests/test_step1_data.py::test_real_columns_identical_across_files PASSED [ 38%]
tests/test_step1_data.py::test_real_feature_dtypes_int32 PASSED          [ 39%]
tests/test_step1_data.py::test_real_features_non_negative PASSED         [ 40%]
tests/test_step1_data.py::test_real_summary_matches_agents_md PASSED     [ 41%]
tests/test_step1_data.py::test_validate_dataset_accepts_valid_frame PASSED [ 42%]
tests/test_step1_data.py::test_validate_dataset_does_not_modify_frame PASSED [ 43%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2014] PASSED [ 44%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2021] PASSED [ 45%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[1999] PASSED [ 46%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2013] PASSED [ 46%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2022] PASSED [ 47%]
tests/test_step1_data.py::test_validate_dataset_year_missing_malware_file_raises PASSED [ 48%]
tests/test_step1_data.py::test_validate_dataset_year_missing_benign_file_raises PASSED [ 49%]
tests/test_step1_data.py::test_validate_dataset_year_with_two_benign_files_raises PASSED [ 50%]
tests/test_step1_data.py::test_validate_dataset_year_with_third_file_raises PASSED [ 51%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2015-0] PASSED [ 52%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2018-1] PASSED [ 53%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2021-0] PASSED [ 53%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_extra_raises PASSED [ 54%]
tests/test_step1_data.py::test_validate_dataset_assignment_row_counts_raise PASSED [ 55%]
tests/test_step1_data.py::test_validate_dataset_one_feature_missing_raises PASSED [ 56%]
tests/test_step1_data.py::test_validate_dataset_one_feature_extra_raises PASSED [ 57%]
tests/test_step1_data.py::test_validate_dataset_small_loaded_frame_raises PASSED [ 58%]
tests/test_step1_data.py::test_main_rejects_incomplete_dataset PASSED    [ 59%]
tests/test_step1_data.py::test_main_calls_validate_dataset_spy PASSED    [ 60%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[1999] PASSED [ 61%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2013] PASSED [ 61%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2022] PASSED [ 62%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2030] PASSED [ 63%]
tests/test_step1_data.py::test_load_dataset_rejects_only_out_of_range_file PASSED [ 64%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2014] PASSED [ 65%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2021] PASSED [ 66%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_first PASSED [ 67%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_any_position PASSED [ 68%]
tests/test_step1_data.py::test_get_feature_columns_raw_frame_without_metadata PASSED [ 69%]
tests/test_step1_data.py::test_get_feature_columns_keeps_order_of_other_columns PASSED [ 69%]
tests/test_step1_data.py::test_real_validate_dataset_accepts_real_data PASSED [ 70%]
tests/test_step2_drift.py::test_ks_drift_output_columns_and_one_row_per_feature PASSED [ 71%]
tests/test_step2_drift.py::test_identical_samples_give_zero_statistic PASSED [ 72%]
tests/test_step2_drift.py::test_non_overlapping_feature_gives_statistic_one_and_ranks_first PASSED [ 73%]
tests/test_step2_drift.py::test_ks_drift_matches_scipy_ks_2samp_directly PASSED [ 74%]
tests/test_step2_drift.py::test_ks_drift_matches_scipy_on_random_pooled_years PASSED [ 75%]
tests/test_step2_drift.py::test_constant_equal_feature_gives_zero_and_p_one_without_error PASSED [ 76%]
tests/test_step2_drift.py::test_constant_but_different_feature_is_tested_not_skipped PASSED [ 76%]
tests/test_step2_drift.py::test_ks_drift_sorted_by_statistic_descending PASSED [ 77%]
tests/test_step2_drift.py::test_ks_drift_statistics_and_pvalues_in_unit_interval PASSED [ 78%]
tests/test_step2_drift.py::test_metadata_never_tested_as_feature PASSED  [ 79%]
tests/test_step2_drift.py::test_apkname_never_tested_even_if_present PASSED [ 80%]
tests/test_step2_drift.py::test_label_does_not_change_ks_result PASSED   [ 81%]
tests/test_step2_drift.py::test_ks_drift_does_not_modify_input PASSED    [ 82%]
tests/test_step2_drift.py::test_drift_matrix_returns_two_year_by_year_frames PASSED [ 83%]
tests/test_step2_drift.py::test_drift_matrix_symmetric_with_zero_diagonal PASSED [ 84%]
tests/test_step2_drift.py::test_drift_matrix_values_in_unit_interval PASSED [ 84%]
tests/test_step2_drift.py::test_drift_matrix_mean_ks_equals_mean_of_ks_drift PASSED [ 85%]
tests/test_step2_drift.py::test_drift_matrix_alpha_changes_share PASSED  [ 86%]
tests/test_step2_drift.py::test_drift_matrix_identical_years_give_zero PASSED [ 87%]
tests/test_step2_drift.py::test_top_drifting_features_columns_and_at_most_n_per_year PASSED [ 88%]
tests/test_step2_drift.py::test_top_drifting_features_sorted_within_year PASSED [ 89%]
tests/test_step2_drift.py::test_top_drifting_features_match_ks_drift_and_means PASSED [ 90%]
tests/test_step2_drift.py::test_top_drifting_features_ranks_shifted_feature_first PASSED [ 91%]
tests/test_step2_drift.py::test_top_drifting_features_excludes_metadata PASSED [ 92%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[preprocessing.py] SKIPPED [ 92%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[models.py] SKIPPED [ 93%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[evaluation.py] SKIPPED [ 94%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[sustainable.py] SKIPPED [ 95%]
tests/test_step2_drift.py::test_only_main_imports_drift PASSED           [ 96%]
tests/test_step2_drift.py::test_real_pair_has_all_features_and_valid_range PASSED [ 97%]
tests/test_step2_drift.py::test_real_pair_top_feature_matches_scipy PASSED [ 98%]
tests/test_step2_drift.py::test_real_drift_matrix_8x8_symmetric_zero_diag PASSED [ 99%]
tests/test_step2_drift.py::test_real_top_features_train_vs_test PASSED   [100%]

======================= 109 passed, 4 skipped in 59.84s =======================
```
