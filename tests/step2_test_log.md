# Step 2 Test Log: Handle Data Drift

**Date:** 2026-10-28
**Tester:** fresh tester session (inputs: `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md`, `src/` signatures only)
**Test file:** `tests/test_step2_drift.py`
**Command:** `python -m pytest tests/ -v` (from the project root)


## Tests written

> **Added by the student on 2026-11-01** to match the harness template (`templates/test_log.md`), because the harness arrived after this log was written. The tester's original log follows unchanged.

| Test | What it checks |
| --- | --- |
| `test_ks_drift_output_columns_and_one_row_per_feature` | see the detailed list below |
| `test_identical_samples_give_zero_statistic` | see the detailed list below |
| `test_non_overlapping_feature_gives_statistic_one_and_ranks_first` | see the detailed list below |
| `test_ks_drift_matches_scipy_ks_2samp_directly` | see the detailed list below |
| `test_ks_drift_matches_scipy_on_random_pooled_years` | years_a pools several years; result equals ks_2samp on the pooled rows. |
| `test_constant_equal_feature_gives_zero_and_p_one_without_error` | see the detailed list below |
| `test_constant_but_different_feature_is_tested_not_skipped` | Constant in both samples but with different values is full drift (statistic 1). |
| `test_ks_drift_sorted_by_statistic_descending` | see the detailed list below |
| `test_ks_drift_statistics_and_pvalues_in_unit_interval` | see the detailed list below |
| `test_metadata_never_tested_as_feature` | see the detailed list below |
| `test_apkname_never_tested_even_if_present` | Guard 5: apkname is metadata. If a frame still carries it, it is not a feature. |
| `test_label_does_not_change_ks_result` | Flipping the labels must not change anything (label is not a feature). |
| `test_ks_drift_does_not_modify_input` | see the detailed list below |
| `test_drift_matrix_returns_two_year_by_year_frames` | see the detailed list below |
| `test_drift_matrix_symmetric_with_zero_diagonal` | see the detailed list below |
| `test_drift_matrix_values_in_unit_interval` | see the detailed list below |
| `test_drift_matrix_mean_ks_equals_mean_of_ks_drift` | see the detailed list below |
| `test_drift_matrix_alpha_changes_share` | see the detailed list below |
| `test_drift_matrix_identical_years_give_zero` | see the detailed list below |
| `test_top_drifting_features_columns_and_at_most_n_per_year` | see the detailed list below |
| `test_top_drifting_features_sorted_within_year` | see the detailed list below |
| `test_top_drifting_features_match_ks_drift_and_means` | see the detailed list below |
| `test_top_drifting_features_ranks_shifted_feature_first` | see the detailed list below |
| `test_top_drifting_features_excludes_metadata` | see the detailed list below |
| `test_model_modules_do_not_import_drift` | see the detailed list below |
| `test_only_main_imports_drift` | see the detailed list below |
| `test_real_pair_has_all_features_and_valid_range` | see the detailed list below |
| `test_real_pair_top_feature_matches_scipy` | see the detailed list below |
| `test_real_drift_matrix_8x8_symmetric_zero_diag` | see the detailed list below |
| `test_real_top_features_train_vs_test` | see the detailed list below |
| `test_r1_signatures_have_max_rows_per_year_default_none` | see the detailed list below |
| `test_r1_subsample_size_per_year` | see the detailed list below |
| `test_r1_subsample_odd_max_gives_floor_half_per_class` | see the detailed list below |
| `test_r1_subsample_larger_than_year_keeps_all_rows` | see the detailed list below |
| `test_r1_subsample_is_class_balanced` | mean(is_mal) over the subsample = malware share; must be exactly 0.5. |
| `test_r1_subsample_balanced_with_pooled_reference_years` | see the detailed list below |
| `test_r1_subsample_with_fewer_rows_in_one_class_keeps_that_class` | see the detailed list below |
| `test_r1_subsample_is_reproducible` | see the detailed list below |
| `test_r1_subsample_is_a_real_subset_not_the_first_rows` | In the blocked layout the first 10 rows of 2014 are all benign (ids 0-9); |
| `test_r1_year_subsample_independent_of_other_requested_years` | The 2014-vs-2015 cell does not change when 2016 is also requested. |
| `test_r1_none_equals_no_subsample` | see the detailed list below |
| `test_r2_drift_pairs_columns_and_one_row_per_pair` | see the detailed list below |
| `test_r2_features_tested_and_means_match_hand_calculation` | see the detailed list below |
| `test_r2_identical_years_give_zero_mean_ks` | see the detailed list below |
| `test_r2_feature_mask` | see the detailed list below |
| `test_r2_pairs_to_matrix_consistent_with_drift_matrix` | see the detailed list below |
| `test_r3_signatures_have_method_default_auto` | see the detailed list below |
| `test_r3_ks_drift_matches_scipy_for_each_method` | see the detailed list below |
| `test_r3_exact_and_asymp_give_different_pvalues` | Sanity check that the argument really changes the result. |
| `test_r3_method_passed_through_by_all_three_functions` | see the detailed list below |
| `test_r3_default_method_is_auto` | see the detailed list below |
| `test_r4_duplicate_years_raise` | see the detailed list below |
| `test_r4_overlapping_reference_and_compare_years_raise` | see the detailed list below |
| `test_r4_empty_feature_list_raises` | see the detailed list below |
| `test_r4_alpha_outside_unit_interval_raises` | see the detailed list below |
| `test_r4_alpha_inside_unit_interval_ok` | see the detailed list below |
| `test_r5_leaked_metadata_column_raises` | Simulate an upstream bug: the feature list that drift.py receives contains a |
| `test_r5_apkname_never_tested_in_any_function` | see the detailed list below |
| `test_r1_real_subsample_equal_size_and_reproducible` | see the detailed list below |

## Failures and decisions (student)

| Test | Cause | Decision | Fixed in commit |
| --- | --- | --- | --- |
| `test_r4_duplicate_years_raise[ks_drift_years_a]` (re-run 1) | `ks_drift` did not reject duplicate years in its first year list, unlike `drift_matrix` and `top_drifting_features` (accepted review R4). | Accepted (the test is right; the builder fixed the code) | 5f31af5 |
| `test_r4_duplicate_years_raise[ks_drift_years_b]` (re-run 1) | Same gap in the second year list of `ks_drift`. | Accepted (the test is right; the builder fixed the code) | 5f31af5 |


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


---

## Re-run after fixes (R1–R7), 2026-10-28

**Tester:** fresh tester session (inputs: `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` incl. "Step 2 additions", the lead's list of accepted comments R1–R5, and `def` lines / docstrings in `src/` only).
**Command:** `python -m pytest tests/ -v` (from the project root)

### Summary

- Whole suite: 159 collected, **153 passed, 2 failed, 4 skipped**.
- Step 2: 79 tests (33 earlier + 46 new): **73 passed, 2 failed, 4 skipped**. Step 1: 80 tests, all still pass.
- All 33 earlier Step 2 tests are unchanged and still pass. That includes `test_apkname_never_tested_even_if_present`: a frame that still has `apkname` is accepted, and `apkname` is left out of the output.
- The earlier run had no failures, so no earlier failure needed fixing. The 4 skips are the same as before: the static checks for modules from Steps 3–7, which do not exist yet.
- **New failures:** 2. With duplicate years, `ks_drift` does not raise `ValueError` (details below).

### New tests (appended to `tests/test_step2_drift.py`)

Helper `blocked_frame`: each year is a block of benign rows followed by a block of malware rows, like the real files. Feature `is_mal` equals the label, so its mean over a subsample is the malware share. `row_id` is unique per row, and `noise` holds random counts. Taking the first rows of a year would give only benign rows. `tested_feature_mask` is imported as `feature_mask`, because pytest would otherwise collect it as a test (its name starts with "test").

**R1: `max_rows_per_year` (class-stratified, seeded subsample)**
- `test_r1_signatures_have_max_rows_per_year_default_none`: `ks_drift`, `drift_matrix` and `top_drifting_features` have the argument, with default `None`.
- `test_r1_subsample_size_per_year`: `max_rows_per_year=20` gives 20 rows per year in every pair. Without it, all rows are used (120 / 100).
- `test_r1_subsample_odd_max_gives_floor_half_per_class`: a value of 21 gives 10 + 10 = 20 rows (`max // 2` per class).
- `test_r1_subsample_larger_than_year_keeps_all_rows`: a value larger than the year keeps every row (80 / 60).
- `test_r1_subsample_is_class_balanced`: the mean of `is_mal` is exactly 0.5 in the reference and in each compare subsample (5 benign + 5 malware), and its KS is 0.
- `test_r1_subsample_balanced_with_pooled_reference_years`: still 0.5 when 2 reference years are pooled.
- `test_r1_subsample_with_fewer_rows_in_one_class_keeps_that_class`: a year with 40 benign and 3 malware rows gives 10 + 3 = 13 rows.
- `test_r1_subsample_is_reproducible`: two identical calls of each of the three functions give identical frames.
- `test_r1_subsample_is_a_real_subset_not_the_first_rows`: the subsample's `row_id` mean lies inside the year's range and differs from the mean of the first 10 rows.
- `test_r1_year_subsample_independent_of_other_requested_years`: the 2014-vs-2015 row of `drift_pairs` does not change when 2016 is also requested.
- `test_r1_none_equals_no_subsample`: an explicit `None` gives the same result as the default.
- `test_r1_real_subsample_equal_size_and_reproducible` (real data): for 2014 vs 2019 with `max_rows_per_year=3000`, both sides have 3,000 rows, `0 <= mean_ks_all <= mean_ks_tested <= 1`, and the result is reproducible.

**R2: per-pair summary (`drift_pairs`, `tested_feature_mask`, `pairs_to_matrix`)**
- `test_r2_drift_pairs_columns_and_one_row_per_pair`: the columns are `year_a, year_b, n_rows_a, n_rows_b, n_features_tested, mean_ks_all, mean_ks_tested, share_p_below_alpha`, with one row per unordered pair.
- `test_r2_features_tested_and_means_match_hand_calculation`: a frame with 3 constant-and-equal features and 3 tested ones (one of them constant but different) gives `n_features_tested = 3`. `mean_ks_all` is the sum over the tested features divided by 6, and `mean_ks_tested` is the mean over those 3. The sizes are right, and the share p < 0.05 matches `ks_drift`.
- `test_r2_identical_years_give_zero_mean_ks`: identical years give a mean KS of 0, and `n_features_tested` equals the mask count.
- `test_r2_tested_feature_mask`: a boolean Series in column order with the expected True/False values.
- `test_r2_pairs_to_matrix_consistent_with_drift_matrix`: `pairs_to_matrix(..., "mean_ks_all")` and `pairs_to_matrix(..., "share_p_below_alpha")` equal the two `drift_matrix` outputs. The tested-mean matrix is symmetric with a zero diagonal and is never below the all-features mean.

**R3: `method` passed to `ks_2samp`**
- `test_r3_signatures_have_method_default_auto`: all three functions have `method="auto"`.
- `test_r3_ks_drift_matches_scipy_for_each_method[auto|exact|asymp]`: the statistic and p-value equal `ks_2samp(a, b, method=...)`.
- `test_r3_exact_and_asymp_give_different_pvalues`: a sanity check that the argument really changes the p-value.
- `test_r3_method_passed_through_by_all_three_functions[auto|exact|asymp]`: a spy on `src.drift.ks_2samp` shows that every call receives the requested method.
- `test_r3_default_method_is_auto`: without the argument, every call receives `"auto"`.

**R4: input checks**
- `test_r4_duplicate_years_raise[ks_drift_years_a|ks_drift_years_b|drift_matrix_years|top_reference_years|top_compare_years]`: duplicate years raise `ValueError` in each function and argument.
- `test_r4_overlapping_reference_and_compare_years_raise`: `top_drifting_features` raises when a compare year is also a reference year.
- `test_r4_empty_feature_list_raises`: a frame with only `label`/`year`/`source_file` raises in all three functions.
- `test_r4_alpha_outside_unit_interval_raises[0.0|-0.05|1.0000001|1.5|2]`: `drift_matrix` raises.
- `test_r4_alpha_inside_unit_interval_ok[1e-12|0.05|1.0]`: accepted (1.0 is allowed, since the interval is (0, 1]).

**R5: metadata never tested**
- `test_r5_leaked_metadata_column_raises[label|year|source_file|apkname]`: simulates an upstream bug by monkeypatching `src.drift.get_feature_columns` to return the metadata column as a feature. `ks_drift`, `drift_matrix` and `top_drifting_features` must all raise `ValueError`.
- `test_r5_apkname_never_tested_in_any_function`: with `apkname` present in the frame, it never appears in the output of `ks_drift`, `top_drifting_features` or `tested_feature_mask` (a `ValueError` is also accepted).

### Failing tests

- `test_r4_duplicate_years_raise[ks_drift_years_a]`: `ks_drift(df, [2014, 2014], [2015])` does not raise `ValueError`. It silently treats the list as `[2014]`.
- `test_r4_duplicate_years_raise[ks_drift_years_b]`: same for `years_b` (`ks_drift(df, [2014], [2015, 2015])`).

Duplicate years are rejected by `drift_matrix` and by both arguments of `top_drifting_features`, but not by `ks_drift`. Its docstring lists only empty years and missing rows under "Raises". The accepted R4 asks for a `ValueError` for duplicate years, without limiting it to particular functions, so these tests count as failures. The lead should decide whether R4 was meant to cover `ks_drift` too.

Problems in my own test code during this session, fixed before the final run (these were not code failures):
- `tested_feature_mask` was imported under its own name, so pytest collected it as a test and reported an ERROR at setup. It is now imported as `feature_mask`.
- The duplicate-years checks were first one test with five `pytest.raises` blocks. I split them into a parametrized test, so each failing function is reported on its own.

### Full pytest output

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
plugins: anyio-4.15.1
collecting ... collected 159 items

tests/test_step1_data.py::test_parse_file_name_malware PASSED            [  0%]
tests/test_step1_data.py::test_parse_file_name_benign PASSED             [  1%]
tests/test_step1_data.py::test_parse_file_name_full_path_and_path_object PASSED [  1%]
tests/test_step1_data.py::test_parse_file_name_returns_ints PASSED       [  2%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_unknown_api.csv] PASSED [  3%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[2017_malware.csv] PASSED [  3%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_17_malware_api.csv] PASSED [  4%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_malware_api.txt] PASSED [  5%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_Malware_api.csv] PASSED [  5%]
tests/test_step1_data.py::test_drop_first_column_by_position PASSED      [  6%]
tests/test_step1_data.py::test_drop_first_column_is_positional_not_by_name PASSED [  6%]
tests/test_step1_data.py::test_drop_first_column_keeps_row_order PASSED  [  7%]
tests/test_step1_data.py::test_drop_first_column_returns_copy PASSED     [  8%]
tests/test_step1_data.py::test_drop_first_column_one_column_raises PASSED [  8%]
tests/test_step1_data.py::test_load_file_shape_and_columns PASSED        [  9%]
tests/test_step1_data.py::test_load_file_header_not_data_and_values_unchanged PASSED [ 10%]
tests/test_step1_data.py::test_load_file_metadata_from_file_name PASSED  [ 10%]
tests/test_step1_data.py::test_load_file_feature_dtypes_int32 PASSED     [ 11%]
tests/test_step1_data.py::test_load_file_first_column_not_apkname_raises PASSED [ 11%]
tests/test_step1_data.py::test_load_file_invalid_name_raises PASSED      [ 12%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[year] PASSED [ 13%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[label] PASSED [ 13%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[source_file] PASSED [ 14%]
tests/test_step1_data.py::test_check_columns_identical_passes_for_same_columns PASSED [ 15%]
tests/test_step1_data.py::test_check_columns_identical_different_name_same_year_raises PASSED [ 15%]
tests/test_step1_data.py::test_check_columns_identical_different_order_same_year_raises PASSED [ 16%]
tests/test_step1_data.py::test_check_columns_identical_checks_every_file_not_only_pairs PASSED [ 16%]
tests/test_step1_data.py::test_list_data_files_ignores_non_csv PASSED    [ 17%]
tests/test_step1_data.py::test_list_data_files_missing_folder_raises PASSED [ 18%]
tests/test_step1_data.py::test_list_data_files_empty_folder_raises PASSED [ 18%]
tests/test_step1_data.py::test_load_dataset_synthetic_combines_all_files PASSED [ 19%]
tests/test_step1_data.py::test_load_dataset_synthetic_mismatched_columns_raises PASSED [ 20%]
tests/test_step1_data.py::test_summarize_dataset_synthetic PASSED        [ 20%]
tests/test_step1_data.py::test_config_random_state PASSED                [ 21%]
tests/test_step1_data.py::test_config_data_dir_from_project_root PASSED  [ 22%]
tests/test_step1_data.py::test_config_constants_match_agents_md PASSED   [ 22%]
tests/test_step1_data.py::test_real_sixteen_files_two_per_year PASSED    [ 23%]
tests/test_step1_data.py::test_real_raw_files_have_1849_columns_first_is_apkname PASSED [ 23%]
tests/test_step1_data.py::test_real_total_rows PASSED                    [ 24%]
tests/test_step1_data.py::test_real_rows_per_file PASSED                 [ 25%]
tests/test_step1_data.py::test_real_feature_columns_after_drop PASSED    [ 25%]
tests/test_step1_data.py::test_real_balanced_classes_per_year PASSED     [ 26%]
tests/test_step1_data.py::test_real_labels_and_years PASSED              [ 27%]
tests/test_step1_data.py::test_real_columns_identical_across_files PASSED [ 27%]
tests/test_step1_data.py::test_real_feature_dtypes_int32 PASSED          [ 28%]
tests/test_step1_data.py::test_real_features_non_negative PASSED         [ 28%]
tests/test_step1_data.py::test_real_summary_matches_agents_md PASSED     [ 29%]
tests/test_step1_data.py::test_validate_dataset_accepts_valid_frame PASSED [ 30%]
tests/test_step1_data.py::test_validate_dataset_does_not_modify_frame PASSED [ 30%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2014] PASSED [ 31%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2021] PASSED [ 32%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[1999] PASSED [ 32%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2013] PASSED [ 33%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2022] PASSED [ 33%]
tests/test_step1_data.py::test_validate_dataset_year_missing_malware_file_raises PASSED [ 34%]
tests/test_step1_data.py::test_validate_dataset_year_missing_benign_file_raises PASSED [ 35%]
tests/test_step1_data.py::test_validate_dataset_year_with_two_benign_files_raises PASSED [ 35%]
tests/test_step1_data.py::test_validate_dataset_year_with_third_file_raises PASSED [ 36%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2015-0] PASSED [ 37%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2018-1] PASSED [ 37%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2021-0] PASSED [ 38%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_extra_raises PASSED [ 38%]
tests/test_step1_data.py::test_validate_dataset_assignment_row_counts_raise PASSED [ 39%]
tests/test_step1_data.py::test_validate_dataset_one_feature_missing_raises PASSED [ 40%]
tests/test_step1_data.py::test_validate_dataset_one_feature_extra_raises PASSED [ 40%]
tests/test_step1_data.py::test_validate_dataset_small_loaded_frame_raises PASSED [ 41%]
tests/test_step1_data.py::test_main_rejects_incomplete_dataset PASSED    [ 42%]
tests/test_step1_data.py::test_main_calls_validate_dataset_spy PASSED    [ 42%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[1999] PASSED [ 43%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2013] PASSED [ 44%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2022] PASSED [ 44%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2030] PASSED [ 45%]
tests/test_step1_data.py::test_load_dataset_rejects_only_out_of_range_file PASSED [ 45%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2014] PASSED [ 46%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2021] PASSED [ 47%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_first PASSED [ 47%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_any_position PASSED [ 48%]
tests/test_step1_data.py::test_get_feature_columns_raw_frame_without_metadata PASSED [ 49%]
tests/test_step1_data.py::test_get_feature_columns_keeps_order_of_other_columns PASSED [ 49%]
tests/test_step1_data.py::test_real_validate_dataset_accepts_real_data PASSED [ 50%]
tests/test_step2_drift.py::test_ks_drift_output_columns_and_one_row_per_feature PASSED [ 50%]
tests/test_step2_drift.py::test_identical_samples_give_zero_statistic PASSED [ 51%]
tests/test_step2_drift.py::test_non_overlapping_feature_gives_statistic_one_and_ranks_first PASSED [ 52%]
tests/test_step2_drift.py::test_ks_drift_matches_scipy_ks_2samp_directly PASSED [ 52%]
tests/test_step2_drift.py::test_ks_drift_matches_scipy_on_random_pooled_years PASSED [ 53%]
tests/test_step2_drift.py::test_constant_equal_feature_gives_zero_and_p_one_without_error PASSED [ 54%]
tests/test_step2_drift.py::test_constant_but_different_feature_is_tested_not_skipped PASSED [ 54%]
tests/test_step2_drift.py::test_ks_drift_sorted_by_statistic_descending PASSED [ 55%]
tests/test_step2_drift.py::test_ks_drift_statistics_and_pvalues_in_unit_interval PASSED [ 55%]
tests/test_step2_drift.py::test_metadata_never_tested_as_feature PASSED  [ 56%]
tests/test_step2_drift.py::test_apkname_never_tested_even_if_present PASSED [ 57%]
tests/test_step2_drift.py::test_label_does_not_change_ks_result PASSED   [ 57%]
tests/test_step2_drift.py::test_ks_drift_does_not_modify_input PASSED    [ 58%]
tests/test_step2_drift.py::test_drift_matrix_returns_two_year_by_year_frames PASSED [ 59%]
tests/test_step2_drift.py::test_drift_matrix_symmetric_with_zero_diagonal PASSED [ 59%]
tests/test_step2_drift.py::test_drift_matrix_values_in_unit_interval PASSED [ 60%]
tests/test_step2_drift.py::test_drift_matrix_mean_ks_equals_mean_of_ks_drift PASSED [ 61%]
tests/test_step2_drift.py::test_drift_matrix_alpha_changes_share PASSED  [ 61%]
tests/test_step2_drift.py::test_drift_matrix_identical_years_give_zero PASSED [ 62%]
tests/test_step2_drift.py::test_top_drifting_features_columns_and_at_most_n_per_year PASSED [ 62%]
tests/test_step2_drift.py::test_top_drifting_features_sorted_within_year PASSED [ 63%]
tests/test_step2_drift.py::test_top_drifting_features_match_ks_drift_and_means PASSED [ 64%]
tests/test_step2_drift.py::test_top_drifting_features_ranks_shifted_feature_first PASSED [ 64%]
tests/test_step2_drift.py::test_top_drifting_features_excludes_metadata PASSED [ 65%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[preprocessing.py] SKIPPED [ 66%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[models.py] SKIPPED [ 66%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[evaluation.py] SKIPPED [ 67%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[sustainable.py] SKIPPED [ 67%]
tests/test_step2_drift.py::test_only_main_imports_drift PASSED           [ 68%]
tests/test_step2_drift.py::test_real_pair_has_all_features_and_valid_range PASSED [ 69%]
tests/test_step2_drift.py::test_real_pair_top_feature_matches_scipy PASSED [ 69%]
tests/test_step2_drift.py::test_real_drift_matrix_8x8_symmetric_zero_diag PASSED [ 70%]
tests/test_step2_drift.py::test_real_top_features_train_vs_test PASSED   [ 71%]
tests/test_step2_drift.py::test_r1_signatures_have_max_rows_per_year_default_none PASSED [ 71%]
tests/test_step2_drift.py::test_r1_subsample_size_per_year PASSED        [ 72%]
tests/test_step2_drift.py::test_r1_subsample_odd_max_gives_floor_half_per_class PASSED [ 72%]
tests/test_step2_drift.py::test_r1_subsample_larger_than_year_keeps_all_rows PASSED [ 73%]
tests/test_step2_drift.py::test_r1_subsample_is_class_balanced PASSED    [ 74%]
tests/test_step2_drift.py::test_r1_subsample_balanced_with_pooled_reference_years PASSED [ 74%]
tests/test_step2_drift.py::test_r1_subsample_with_fewer_rows_in_one_class_keeps_that_class PASSED [ 75%]
tests/test_step2_drift.py::test_r1_subsample_is_reproducible PASSED      [ 76%]
tests/test_step2_drift.py::test_r1_subsample_is_a_real_subset_not_the_first_rows PASSED [ 76%]
tests/test_step2_drift.py::test_r1_year_subsample_independent_of_other_requested_years PASSED [ 77%]
tests/test_step2_drift.py::test_r1_none_equals_no_subsample PASSED       [ 77%]
tests/test_step2_drift.py::test_r2_drift_pairs_columns_and_one_row_per_pair PASSED [ 78%]
tests/test_step2_drift.py::test_r2_features_tested_and_means_match_hand_calculation PASSED [ 79%]
tests/test_step2_drift.py::test_r2_identical_years_give_zero_mean_ks PASSED [ 79%]
tests/test_step2_drift.py::test_r2_feature_mask PASSED                   [ 80%]
tests/test_step2_drift.py::test_r2_pairs_to_matrix_consistent_with_drift_matrix PASSED [ 81%]
tests/test_step2_drift.py::test_r3_signatures_have_method_default_auto PASSED [ 81%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[auto] PASSED [ 82%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[exact] PASSED [ 83%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[asymp] PASSED [ 83%]
tests/test_step2_drift.py::test_r3_exact_and_asymp_give_different_pvalues PASSED [ 84%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[auto] PASSED [ 84%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[exact] PASSED [ 85%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[asymp] PASSED [ 86%]
tests/test_step2_drift.py::test_r3_default_method_is_auto PASSED         [ 86%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_a] FAILED [ 87%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_b] FAILED [ 88%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[drift_matrix_years] PASSED [ 88%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_reference_years] PASSED [ 89%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_compare_years] PASSED [ 89%]
tests/test_step2_drift.py::test_r4_overlapping_reference_and_compare_years_raise PASSED [ 90%]
tests/test_step2_drift.py::test_r4_empty_feature_list_raises PASSED      [ 91%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[0.0] PASSED [ 91%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[-0.05] PASSED [ 92%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.0000001] PASSED [ 93%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.5] PASSED [ 93%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[2] PASSED [ 94%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1e-12] PASSED [ 94%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[0.05] PASSED [ 95%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1.0] PASSED [ 96%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[label] PASSED [ 96%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[year] PASSED [ 97%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[source_file] PASSED [ 98%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[apkname] PASSED [ 98%]
tests/test_step2_drift.py::test_r5_apkname_never_tested_in_any_function PASSED [ 99%]
tests/test_step2_drift.py::test_r1_real_subsample_equal_size_and_reproducible PASSED [100%]

================================== FAILURES ===================================
_______________ test_r4_duplicate_years_raise[ks_drift_years_a] _______________

r4_frame =     f0  f1  f2  label  year                   source_file
0    2   1   1      0  2014   sampled_2014_benign_api.csv
1 ...csv
38   0   3   2      0  2017   sampled_2017_benign_api.csv
39   3   1   3      1  2017  sampled_2017_malware_api.csv
case = 'ks_drift_years_a'

    @pytest.mark.parametrize("case", list(DUPLICATE_YEAR_CALLS))
    def test_r4_duplicate_years_raise(r4_frame, case):
>       with pytest.raises(ValueError):
             ^^^^^^^^^^^^^^^^^^^^^^^^^
E       Failed: DID NOT RAISE ValueError

tests\test_step2_drift.py:720: Failed
_______________ test_r4_duplicate_years_raise[ks_drift_years_b] _______________

r4_frame =     f0  f1  f2  label  year                   source_file
0    2   1   1      0  2014   sampled_2014_benign_api.csv
1 ...csv
38   0   3   2      0  2017   sampled_2017_benign_api.csv
39   3   1   3      1  2017  sampled_2017_malware_api.csv
case = 'ks_drift_years_b'

    @pytest.mark.parametrize("case", list(DUPLICATE_YEAR_CALLS))
    def test_r4_duplicate_years_raise(r4_frame, case):
>       with pytest.raises(ValueError):
             ^^^^^^^^^^^^^^^^^^^^^^^^^
E       Failed: DID NOT RAISE ValueError

tests\test_step2_drift.py:720: Failed
=========================== short test summary info ===========================
FAILED tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_a]
FAILED tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_b]
============= 2 failed, 153 passed, 4 skipped in 63.13s (0:01:03) =============
```

## Re-run 2 after fix T1–T2, 2026-10-28

**Tester:** fresh tester session. No tests were changed for this run.
**Command:** `python -m pytest tests/ -v` (from the project root)

### Summary

- Whole suite: 159 collected, **155 passed, 0 failed, 4 skipped**.
- Step 2: 79 tests: **75 passed, 0 failed, 4 skipped**. Step 1: 80 tests, all still pass.
- The 4 skips are the same as before: the static checks for modules from Steps 3–7, which do not exist yet.

### Earlier failures now fixed

- `test_r4_duplicate_years_raise[ks_drift_years_a]`: now **PASSED** (`ks_drift` raises `ValueError` for duplicate `years_a`).
- `test_r4_duplicate_years_raise[ks_drift_years_b]`: now **PASSED** (`ks_drift` raises `ValueError` for duplicate `years_b`).

### Failing tests

None.

### Full pytest output

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
plugins: anyio-4.15.1
collecting ... collected 159 items

tests/test_step1_data.py::test_parse_file_name_malware PASSED            [  0%]
tests/test_step1_data.py::test_parse_file_name_benign PASSED             [  1%]
tests/test_step1_data.py::test_parse_file_name_full_path_and_path_object PASSED [  1%]
tests/test_step1_data.py::test_parse_file_name_returns_ints PASSED       [  2%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_unknown_api.csv] PASSED [  3%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[2017_malware.csv] PASSED [  3%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_17_malware_api.csv] PASSED [  4%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_malware_api.txt] PASSED [  5%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_Malware_api.csv] PASSED [  5%]
tests/test_step1_data.py::test_drop_first_column_by_position PASSED      [  6%]
tests/test_step1_data.py::test_drop_first_column_is_positional_not_by_name PASSED [  6%]
tests/test_step1_data.py::test_drop_first_column_keeps_row_order PASSED  [  7%]
tests/test_step1_data.py::test_drop_first_column_returns_copy PASSED     [  8%]
tests/test_step1_data.py::test_drop_first_column_one_column_raises PASSED [  8%]
tests/test_step1_data.py::test_load_file_shape_and_columns PASSED        [  9%]
tests/test_step1_data.py::test_load_file_header_not_data_and_values_unchanged PASSED [ 10%]
tests/test_step1_data.py::test_load_file_metadata_from_file_name PASSED  [ 10%]
tests/test_step1_data.py::test_load_file_feature_dtypes_int32 PASSED     [ 11%]
tests/test_step1_data.py::test_load_file_first_column_not_apkname_raises PASSED [ 11%]
tests/test_step1_data.py::test_load_file_invalid_name_raises PASSED      [ 12%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[year] PASSED [ 13%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[label] PASSED [ 13%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[source_file] PASSED [ 14%]
tests/test_step1_data.py::test_check_columns_identical_passes_for_same_columns PASSED [ 15%]
tests/test_step1_data.py::test_check_columns_identical_different_name_same_year_raises PASSED [ 15%]
tests/test_step1_data.py::test_check_columns_identical_different_order_same_year_raises PASSED [ 16%]
tests/test_step1_data.py::test_check_columns_identical_checks_every_file_not_only_pairs PASSED [ 16%]
tests/test_step1_data.py::test_list_data_files_ignores_non_csv PASSED    [ 17%]
tests/test_step1_data.py::test_list_data_files_missing_folder_raises PASSED [ 18%]
tests/test_step1_data.py::test_list_data_files_empty_folder_raises PASSED [ 18%]
tests/test_step1_data.py::test_load_dataset_synthetic_combines_all_files PASSED [ 19%]
tests/test_step1_data.py::test_load_dataset_synthetic_mismatched_columns_raises PASSED [ 20%]
tests/test_step1_data.py::test_summarize_dataset_synthetic PASSED        [ 20%]
tests/test_step1_data.py::test_config_random_state PASSED                [ 21%]
tests/test_step1_data.py::test_config_data_dir_from_project_root PASSED  [ 22%]
tests/test_step1_data.py::test_config_constants_match_agents_md PASSED   [ 22%]
tests/test_step1_data.py::test_real_sixteen_files_two_per_year PASSED    [ 23%]
tests/test_step1_data.py::test_real_raw_files_have_1849_columns_first_is_apkname PASSED [ 23%]
tests/test_step1_data.py::test_real_total_rows PASSED                    [ 24%]
tests/test_step1_data.py::test_real_rows_per_file PASSED                 [ 25%]
tests/test_step1_data.py::test_real_feature_columns_after_drop PASSED    [ 25%]
tests/test_step1_data.py::test_real_balanced_classes_per_year PASSED     [ 26%]
tests/test_step1_data.py::test_real_labels_and_years PASSED              [ 27%]
tests/test_step1_data.py::test_real_columns_identical_across_files PASSED [ 27%]
tests/test_step1_data.py::test_real_feature_dtypes_int32 PASSED          [ 28%]
tests/test_step1_data.py::test_real_features_non_negative PASSED         [ 28%]
tests/test_step1_data.py::test_real_summary_matches_agents_md PASSED     [ 29%]
tests/test_step1_data.py::test_validate_dataset_accepts_valid_frame PASSED [ 30%]
tests/test_step1_data.py::test_validate_dataset_does_not_modify_frame PASSED [ 30%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2014] PASSED [ 31%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2021] PASSED [ 32%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[1999] PASSED [ 32%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2013] PASSED [ 33%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2022] PASSED [ 33%]
tests/test_step1_data.py::test_validate_dataset_year_missing_malware_file_raises PASSED [ 34%]
tests/test_step1_data.py::test_validate_dataset_year_missing_benign_file_raises PASSED [ 35%]
tests/test_step1_data.py::test_validate_dataset_year_with_two_benign_files_raises PASSED [ 35%]
tests/test_step1_data.py::test_validate_dataset_year_with_third_file_raises PASSED [ 36%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2015-0] PASSED [ 37%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2018-1] PASSED [ 37%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2021-0] PASSED [ 38%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_extra_raises PASSED [ 38%]
tests/test_step1_data.py::test_validate_dataset_assignment_row_counts_raise PASSED [ 39%]
tests/test_step1_data.py::test_validate_dataset_one_feature_missing_raises PASSED [ 40%]
tests/test_step1_data.py::test_validate_dataset_one_feature_extra_raises PASSED [ 40%]
tests/test_step1_data.py::test_validate_dataset_small_loaded_frame_raises PASSED [ 41%]
tests/test_step1_data.py::test_main_rejects_incomplete_dataset PASSED    [ 42%]
tests/test_step1_data.py::test_main_calls_validate_dataset_spy PASSED    [ 42%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[1999] PASSED [ 43%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2013] PASSED [ 44%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2022] PASSED [ 44%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2030] PASSED [ 45%]
tests/test_step1_data.py::test_load_dataset_rejects_only_out_of_range_file PASSED [ 45%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2014] PASSED [ 46%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2021] PASSED [ 47%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_first PASSED [ 47%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_any_position PASSED [ 48%]
tests/test_step1_data.py::test_get_feature_columns_raw_frame_without_metadata PASSED [ 49%]
tests/test_step1_data.py::test_get_feature_columns_keeps_order_of_other_columns PASSED [ 49%]
tests/test_step1_data.py::test_real_validate_dataset_accepts_real_data PASSED [ 50%]
tests/test_step2_drift.py::test_ks_drift_output_columns_and_one_row_per_feature PASSED [ 50%]
tests/test_step2_drift.py::test_identical_samples_give_zero_statistic PASSED [ 51%]
tests/test_step2_drift.py::test_non_overlapping_feature_gives_statistic_one_and_ranks_first PASSED [ 52%]
tests/test_step2_drift.py::test_ks_drift_matches_scipy_ks_2samp_directly PASSED [ 52%]
tests/test_step2_drift.py::test_ks_drift_matches_scipy_on_random_pooled_years PASSED [ 53%]
tests/test_step2_drift.py::test_constant_equal_feature_gives_zero_and_p_one_without_error PASSED [ 54%]
tests/test_step2_drift.py::test_constant_but_different_feature_is_tested_not_skipped PASSED [ 54%]
tests/test_step2_drift.py::test_ks_drift_sorted_by_statistic_descending PASSED [ 55%]
tests/test_step2_drift.py::test_ks_drift_statistics_and_pvalues_in_unit_interval PASSED [ 55%]
tests/test_step2_drift.py::test_metadata_never_tested_as_feature PASSED  [ 56%]
tests/test_step2_drift.py::test_apkname_never_tested_even_if_present PASSED [ 57%]
tests/test_step2_drift.py::test_label_does_not_change_ks_result PASSED   [ 57%]
tests/test_step2_drift.py::test_ks_drift_does_not_modify_input PASSED    [ 58%]
tests/test_step2_drift.py::test_drift_matrix_returns_two_year_by_year_frames PASSED [ 59%]
tests/test_step2_drift.py::test_drift_matrix_symmetric_with_zero_diagonal PASSED [ 59%]
tests/test_step2_drift.py::test_drift_matrix_values_in_unit_interval PASSED [ 60%]
tests/test_step2_drift.py::test_drift_matrix_mean_ks_equals_mean_of_ks_drift PASSED [ 61%]
tests/test_step2_drift.py::test_drift_matrix_alpha_changes_share PASSED  [ 61%]
tests/test_step2_drift.py::test_drift_matrix_identical_years_give_zero PASSED [ 62%]
tests/test_step2_drift.py::test_top_drifting_features_columns_and_at_most_n_per_year PASSED [ 62%]
tests/test_step2_drift.py::test_top_drifting_features_sorted_within_year PASSED [ 63%]
tests/test_step2_drift.py::test_top_drifting_features_match_ks_drift_and_means PASSED [ 64%]
tests/test_step2_drift.py::test_top_drifting_features_ranks_shifted_feature_first PASSED [ 64%]
tests/test_step2_drift.py::test_top_drifting_features_excludes_metadata PASSED [ 65%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[preprocessing.py] SKIPPED [ 66%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[models.py] SKIPPED [ 66%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[evaluation.py] SKIPPED [ 67%]
tests/test_step2_drift.py::test_model_modules_do_not_import_drift[sustainable.py] SKIPPED [ 67%]
tests/test_step2_drift.py::test_only_main_imports_drift PASSED           [ 68%]
tests/test_step2_drift.py::test_real_pair_has_all_features_and_valid_range PASSED [ 69%]
tests/test_step2_drift.py::test_real_pair_top_feature_matches_scipy PASSED [ 69%]
tests/test_step2_drift.py::test_real_drift_matrix_8x8_symmetric_zero_diag PASSED [ 70%]
tests/test_step2_drift.py::test_real_top_features_train_vs_test PASSED   [ 71%]
tests/test_step2_drift.py::test_r1_signatures_have_max_rows_per_year_default_none PASSED [ 71%]
tests/test_step2_drift.py::test_r1_subsample_size_per_year PASSED        [ 72%]
tests/test_step2_drift.py::test_r1_subsample_odd_max_gives_floor_half_per_class PASSED [ 72%]
tests/test_step2_drift.py::test_r1_subsample_larger_than_year_keeps_all_rows PASSED [ 73%]
tests/test_step2_drift.py::test_r1_subsample_is_class_balanced PASSED    [ 74%]
tests/test_step2_drift.py::test_r1_subsample_balanced_with_pooled_reference_years PASSED [ 74%]
tests/test_step2_drift.py::test_r1_subsample_with_fewer_rows_in_one_class_keeps_that_class PASSED [ 75%]
tests/test_step2_drift.py::test_r1_subsample_is_reproducible PASSED      [ 76%]
tests/test_step2_drift.py::test_r1_subsample_is_a_real_subset_not_the_first_rows PASSED [ 76%]
tests/test_step2_drift.py::test_r1_year_subsample_independent_of_other_requested_years PASSED [ 77%]
tests/test_step2_drift.py::test_r1_none_equals_no_subsample PASSED       [ 77%]
tests/test_step2_drift.py::test_r2_drift_pairs_columns_and_one_row_per_pair PASSED [ 78%]
tests/test_step2_drift.py::test_r2_features_tested_and_means_match_hand_calculation PASSED [ 79%]
tests/test_step2_drift.py::test_r2_identical_years_give_zero_mean_ks PASSED [ 79%]
tests/test_step2_drift.py::test_r2_feature_mask PASSED                   [ 80%]
tests/test_step2_drift.py::test_r2_pairs_to_matrix_consistent_with_drift_matrix PASSED [ 81%]
tests/test_step2_drift.py::test_r3_signatures_have_method_default_auto PASSED [ 81%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[auto] PASSED [ 82%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[exact] PASSED [ 83%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[asymp] PASSED [ 83%]
tests/test_step2_drift.py::test_r3_exact_and_asymp_give_different_pvalues PASSED [ 84%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[auto] PASSED [ 84%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[exact] PASSED [ 85%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[asymp] PASSED [ 86%]
tests/test_step2_drift.py::test_r3_default_method_is_auto PASSED         [ 86%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_a] PASSED [ 87%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_b] PASSED [ 88%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[drift_matrix_years] PASSED [ 88%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_reference_years] PASSED [ 89%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_compare_years] PASSED [ 89%]
tests/test_step2_drift.py::test_r4_overlapping_reference_and_compare_years_raise PASSED [ 90%]
tests/test_step2_drift.py::test_r4_empty_feature_list_raises PASSED      [ 91%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[0.0] PASSED [ 91%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[-0.05] PASSED [ 92%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.0000001] PASSED [ 93%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.5] PASSED [ 93%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[2] PASSED [ 94%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1e-12] PASSED [ 94%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[0.05] PASSED [ 95%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1.0] PASSED [ 96%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[label] PASSED [ 96%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[year] PASSED [ 97%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[source_file] PASSED [ 98%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[apkname] PASSED [ 98%]
tests/test_step2_drift.py::test_r5_apkname_never_tested_in_any_function PASSED [ 99%]
tests/test_step2_drift.py::test_r1_real_subsample_equal_size_and_reproducible PASSED [100%]

================== 155 passed, 4 skipped in 61.70s (0:01:01) ==================
```

### Run 1: PASSED

- Time: 2026-11-01T13:13:56-06:00
- Commit: cd22dc7
- Result: 75 passed, 4 skipped in 44.76s
- Files: test_step2_drift.py

```
... (50 earlier lines omitted)
tests/test_step2_drift.py::test_r1_year_subsample_independent_of_other_requested_years PASSED [ 54%]
tests/test_step2_drift.py::test_r1_none_equals_no_subsample PASSED       [ 55%]
tests/test_step2_drift.py::test_r2_drift_pairs_columns_and_one_row_per_pair PASSED [ 56%]
tests/test_step2_drift.py::test_r2_features_tested_and_means_match_hand_calculation PASSED [ 58%]
tests/test_step2_drift.py::test_r2_identical_years_give_zero_mean_ks PASSED [ 59%]
tests/test_step2_drift.py::test_r2_feature_mask PASSED                   [ 60%]
tests/test_step2_drift.py::test_r2_pairs_to_matrix_consistent_with_drift_matrix PASSED [ 62%]
tests/test_step2_drift.py::test_r3_signatures_have_method_default_auto PASSED [ 63%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[auto] PASSED [ 64%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[exact] PASSED [ 65%]
tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[asymp] PASSED [ 67%]
tests/test_step2_drift.py::test_r3_exact_and_asymp_give_different_pvalues PASSED [ 68%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[auto] PASSED [ 69%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[exact] PASSED [ 70%]
tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[asymp] PASSED [ 72%]
tests/test_step2_drift.py::test_r3_default_method_is_auto PASSED         [ 73%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_a] PASSED [ 74%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_b] PASSED [ 75%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[drift_matrix_years] PASSED [ 77%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_reference_years] PASSED [ 78%]
tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_compare_years] PASSED [ 79%]
tests/test_step2_drift.py::test_r4_overlapping_reference_and_compare_years_raise PASSED [ 81%]
tests/test_step2_drift.py::test_r4_empty_feature_list_raises PASSED      [ 82%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[0.0] PASSED [ 83%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[-0.05] PASSED [ 84%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.0000001] PASSED [ 86%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.5] PASSED [ 87%]
tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[2] PASSED [ 88%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1e-12] PASSED [ 89%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[0.05] PASSED [ 91%]
tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1.0] PASSED [ 92%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[label] PASSED [ 93%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[year] PASSED [ 94%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[source_file] PASSED [ 96%]
tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[apkname] PASSED [ 97%]
tests/test_step2_drift.py::test_r5_apkname_never_tested_in_any_function PASSED [ 98%]
tests/test_step2_drift.py::test_r1_real_subsample_equal_size_and_reproducible PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step2_drift.py::test_ks_drift_output_columns_and_one_row_per_feature
PASSED tests/test_step2_drift.py::test_identical_samples_give_zero_statistic
PASSED tests/test_step2_drift.py::test_non_overlapping_feature_gives_statistic_one_and_ranks_first
PASSED tests/test_step2_drift.py::test_ks_drift_matches_scipy_ks_2samp_directly
PASSED tests/test_step2_drift.py::test_ks_drift_matches_scipy_on_random_pooled_years
PASSED tests/test_step2_drift.py::test_constant_equal_feature_gives_zero_and_p_one_without_error
PASSED tests/test_step2_drift.py::test_constant_but_different_feature_is_tested_not_skipped
PASSED tests/test_step2_drift.py::test_ks_drift_sorted_by_statistic_descending
PASSED tests/test_step2_drift.py::test_ks_drift_statistics_and_pvalues_in_unit_interval
PASSED tests/test_step2_drift.py::test_metadata_never_tested_as_feature
PASSED tests/test_step2_drift.py::test_apkname_never_tested_even_if_present
PASSED tests/test_step2_drift.py::test_label_does_not_change_ks_result
PASSED tests/test_step2_drift.py::test_ks_drift_does_not_modify_input
PASSED tests/test_step2_drift.py::test_drift_matrix_returns_two_year_by_year_frames
PASSED tests/test_step2_drift.py::test_drift_matrix_symmetric_with_zero_diagonal
PASSED tests/test_step2_drift.py::test_drift_matrix_values_in_unit_interval
PASSED tests/test_step2_drift.py::test_drift_matrix_mean_ks_equals_mean_of_ks_drift
PASSED tests/test_step2_drift.py::test_drift_matrix_alpha_changes_share
PASSED tests/test_step2_drift.py::test_drift_matrix_identical_years_give_zero
PASSED tests/test_step2_drift.py::test_top_drifting_features_columns_and_at_most_n_per_year
PASSED tests/test_step2_drift.py::test_top_drifting_features_sorted_within_year
PASSED tests/test_step2_drift.py::test_top_drifting_features_match_ks_drift_and_means
PASSED tests/test_step2_drift.py::test_top_drifting_features_ranks_shifted_feature_first
PASSED tests/test_step2_drift.py::test_top_drifting_features_excludes_metadata
PASSED tests/test_step2_drift.py::test_only_main_imports_drift
PASSED tests/test_step2_drift.py::test_real_pair_has_all_features_and_valid_range
PASSED tests/test_step2_drift.py::test_real_pair_top_feature_matches_scipy
PASSED tests/test_step2_drift.py::test_real_drift_matrix_8x8_symmetric_zero_diag
PASSED tests/test_step2_drift.py::test_real_top_features_train_vs_test
PASSED tests/test_step2_drift.py::test_r1_signatures_have_max_rows_per_year_default_none
PASSED tests/test_step2_drift.py::test_r1_subsample_size_per_year
PASSED tests/test_step2_drift.py::test_r1_subsample_odd_max_gives_floor_half_per_class
PASSED tests/test_step2_drift.py::test_r1_subsample_larger_than_year_keeps_all_rows
PASSED tests/test_step2_drift.py::test_r1_subsample_is_class_balanced
PASSED tests/test_step2_drift.py::test_r1_subsample_balanced_with_pooled_reference_years
PASSED tests/test_step2_drift.py::test_r1_subsample_with_fewer_rows_in_one_class_keeps_that_class
PASSED tests/test_step2_drift.py::test_r1_subsample_is_reproducible
PASSED tests/test_step2_drift.py::test_r1_subsample_is_a_real_subset_not_the_first_rows
PASSED tests/test_step2_drift.py::test_r1_year_subsample_independent_of_other_requested_years
PASSED tests/test_step2_drift.py::test_r1_none_equals_no_subsample
PASSED tests/test_step2_drift.py::test_r2_drift_pairs_columns_and_one_row_per_pair
PASSED tests/test_step2_drift.py::test_r2_features_tested_and_means_match_hand_calculation
PASSED tests/test_step2_drift.py::test_r2_identical_years_give_zero_mean_ks
PASSED tests/test_step2_drift.py::test_r2_feature_mask
PASSED tests/test_step2_drift.py::test_r2_pairs_to_matrix_consistent_with_drift_matrix
PASSED tests/test_step2_drift.py::test_r3_signatures_have_method_default_auto
PASSED tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[auto]
PASSED tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[exact]
PASSED tests/test_step2_drift.py::test_r3_ks_drift_matches_scipy_for_each_method[asymp]
PASSED tests/test_step2_drift.py::test_r3_exact_and_asymp_give_different_pvalues
PASSED tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[auto]
PASSED tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[exact]
PASSED tests/test_step2_drift.py::test_r3_method_passed_through_by_all_three_functions[asymp]
PASSED tests/test_step2_drift.py::test_r3_default_method_is_auto
PASSED tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_a]
PASSED tests/test_step2_drift.py::test_r4_duplicate_years_raise[ks_drift_years_b]
PASSED tests/test_step2_drift.py::test_r4_duplicate_years_raise[drift_matrix_years]
PASSED tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_reference_years]
PASSED tests/test_step2_drift.py::test_r4_duplicate_years_raise[top_compare_years]
PASSED tests/test_step2_drift.py::test_r4_overlapping_reference_and_compare_years_raise
PASSED tests/test_step2_drift.py::test_r4_empty_feature_list_raises
PASSED tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[0.0]
PASSED tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[-0.05]
PASSED tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.0000001]
PASSED tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[1.5]
PASSED tests/test_step2_drift.py::test_r4_alpha_outside_unit_interval_raises[2]
PASSED tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1e-12]
PASSED tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[0.05]
PASSED tests/test_step2_drift.py::test_r4_alpha_inside_unit_interval_ok[1.0]
PASSED tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[label]
PASSED tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[year]
PASSED tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[source_file]
PASSED tests/test_step2_drift.py::test_r5_leaked_metadata_column_raises[apkname]
PASSED tests/test_step2_drift.py::test_r5_apkname_never_tested_in_any_function
PASSED tests/test_step2_drift.py::test_r1_real_subsample_equal_size_and_reproducible
SKIPPED [1] tests\test_step2_drift.py:335: src/preprocessing.py does not exist yet (later step)
SKIPPED [1] tests\test_step2_drift.py:335: src/models.py does not exist yet (later step)
SKIPPED [1] tests\test_step2_drift.py:335: src/evaluation.py does not exist yet (later step)
SKIPPED [1] tests\test_step2_drift.py:335: src/sustainable.py does not exist yet (later step)
======================= 75 passed, 4 skipped in 44.76s ========================
```
