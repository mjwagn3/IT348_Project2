# Step 1 Test Log: Prepare the Data

- **Tester session:** fresh session, 2026-10-28. Inputs: `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` (Step 1 "How it will be tested"), and `src/` signatures only.
- **Test file:** `tests/test_step1_data.py` (plus `tests/conftest.py`, which only puts the project root on `sys.path`).
- **Command:** `python -m pytest tests/ -v` from the project root.
- **Real data:** `input_data/` was present, so the real-data tests ran (none skipped). The full dataset is loaded once by a module-scoped fixture `real_df`.
- **Expected numbers** come from the verified table in `AGENTS.md` (9,000 rows per file for 2014–2018, 1,500 for 2019–2021, 99,000 total, 1,849 raw columns, 1,848 features), not the 1,500-rows statement in `ASSIGNMENT.md`.


## Tests written

> **Added by the student on 2026-11-01** to match the harness template (`templates/test_log.md`), because the harness arrived after this log was written. The tester's original log follows unchanged.

| Test | What it checks |
| --- | --- |
| `test_parse_file_name_malware` | see the detailed list below |
| `test_parse_file_name_benign` | see the detailed list below |
| `test_parse_file_name_full_path_and_path_object` | see the detailed list below |
| `test_parse_file_name_returns_ints` | see the detailed list below |
| `test_parse_file_name_rejects_invalid` | see the detailed list below |
| `test_drop_first_column_by_position` | see the detailed list below |
| `test_drop_first_column_is_positional_not_by_name` | see the detailed list below |
| `test_drop_first_column_keeps_row_order` | see the detailed list below |
| `test_drop_first_column_returns_copy` | see the detailed list below |
| `test_drop_first_column_one_column_raises` | see the detailed list below |
| `test_load_file_shape_and_columns` | see the detailed list below |
| `test_load_file_header_not_data_and_values_unchanged` | see the detailed list below |
| `test_load_file_metadata_from_file_name` | see the detailed list below |
| `test_load_file_feature_dtypes_int32` | see the detailed list below |
| `test_load_file_first_column_not_apkname_raises` | see the detailed list below |
| `test_load_file_invalid_name_raises` | see the detailed list below |
| `test_load_file_existing_metadata_column_raises` | see the detailed list below |
| `test_check_columns_identical_passes_for_same_columns` | see the detailed list below |
| `test_check_columns_identical_different_name_same_year_raises` | see the detailed list below |
| `test_check_columns_identical_different_order_same_year_raises` | see the detailed list below |
| `test_check_columns_identical_checks_every_file_not_only_pairs` | see the detailed list below |
| `test_list_data_files_ignores_non_csv` | see the detailed list below |
| `test_list_data_files_missing_folder_raises` | see the detailed list below |
| `test_list_data_files_empty_folder_raises` | see the detailed list below |
| `test_load_dataset_synthetic_combines_all_files` | see the detailed list below |
| `test_load_dataset_synthetic_mismatched_columns_raises` | see the detailed list below |
| `test_summarize_dataset_synthetic` | see the detailed list below |
| `test_config_random_state` | see the detailed list below |
| `test_config_data_dir_from_project_root` | see the detailed list below |
| `test_config_constants_match_agents_md` | see the detailed list below |
| `test_real_sixteen_files_two_per_year` | see the detailed list below |
| `test_real_raw_files_have_1849_columns_first_is_apkname` | see the detailed list below |
| `test_real_total_rows` | see the detailed list below |
| `test_real_rows_per_file` | see the detailed list below |
| `test_real_feature_columns_after_drop` | see the detailed list below |
| `test_real_balanced_classes_per_year` | see the detailed list below |
| `test_real_labels_and_years` | see the detailed list below |
| `test_real_columns_identical_across_files` | see the detailed list below |
| `test_real_feature_dtypes_int32` | see the detailed list below |
| `test_real_features_non_negative` | see the detailed list below |
| `test_real_summary_matches_agents_md` | see the detailed list below |
| `test_validate_dataset_accepts_valid_frame` | see the detailed list below |
| `test_validate_dataset_does_not_modify_frame` | see the detailed list below |
| `test_validate_dataset_missing_year_raises` | see the detailed list below |
| `test_validate_dataset_extra_year_raises` | see the detailed list below |
| `test_validate_dataset_year_missing_malware_file_raises` | see the detailed list below |
| `test_validate_dataset_year_missing_benign_file_raises` | see the detailed list below |
| `test_validate_dataset_year_with_two_benign_files_raises` | see the detailed list below |
| `test_validate_dataset_year_with_third_file_raises` | see the detailed list below |
| `test_validate_dataset_file_one_row_short_raises` | see the detailed list below |
| `test_validate_dataset_file_one_row_extra_raises` | see the detailed list below |
| `test_validate_dataset_assignment_row_counts_raise` | see the detailed list below |
| `test_validate_dataset_one_feature_missing_raises` | see the detailed list below |
| `test_validate_dataset_one_feature_extra_raises` | see the detailed list below |
| `test_validate_dataset_small_loaded_frame_raises` | see the detailed list below |
| `test_main_rejects_incomplete_dataset` | see the detailed list below |
| `test_main_calls_validate_dataset_spy` | see the detailed list below |
| `test_load_dataset_rejects_year_outside_range` | see the detailed list below |
| `test_load_dataset_rejects_only_out_of_range_file` | see the detailed list below |
| `test_load_dataset_accepts_boundary_years` | see the detailed list below |
| `test_get_feature_columns_excludes_apkname_first` | see the detailed list below |
| `test_get_feature_columns_excludes_apkname_any_position` | see the detailed list below |
| `test_get_feature_columns_raw_frame_without_metadata` | see the detailed list below |
| `test_get_feature_columns_keeps_order_of_other_columns` | see the detailed list below |
| `test_real_validate_dataset_accepts_real_data` | see the detailed list below |

## Failures and decisions (student)

| Test | Cause | Decision | Fixed in commit |
| --- | --- | --- | --- |


## Run 1 (2026-10-28): 47 tests, 47 passed, 0 failed, 0 skipped

### Tests and what they check

**Synthetic tests (`tmp_path` / in-memory)**

| Test | What it checks |
|------|----------------|
| `test_parse_file_name_malware` | `parse_file_name("sampled_2017_malware_api.csv") == (2017, 1)` |
| `test_parse_file_name_benign` | `parse_file_name("sampled_2014_benign_api.csv") == (2014, 0)` |
| `test_parse_file_name_full_path_and_path_object` | A full path (as `Path` and as `str`) and a bare `Path` give the same result as the base name |
| `test_parse_file_name_returns_ints` | Year and label are returned as `int` |
| `test_parse_file_name_rejects_invalid[...]` (5 cases) | `ValueError` for `sampled_2017_unknown_api.csv`, `2017_malware.csv`, `sampled_17_malware_api.csv`, `sampled_2017_malware_api.txt`, `sampled_2017_Malware_api.csv` |
| `test_drop_first_column_by_position` | Exactly the first column is removed; other columns, values and rows kept in order |
| `test_drop_first_column_is_positional_not_by_name` | Drop is by position: when the first column is not `apkname`, the first column is still the one dropped |
| `test_drop_first_column_keeps_row_order` | Row order and index are preserved |
| `test_drop_first_column_returns_copy` | Modifying the result does not change the input |
| `test_drop_first_column_one_column_raises` | `ValueError` on a one-column frame |
| `test_load_file_shape_and_columns` | CSV with *k* columns → *k − 1* + 3 columns; no `apkname`; `label`, `year`, `source_file` present; feature columns in order |
| `test_load_file_header_not_data_and_values_unchanged` | Header row not read as data (row count correct); feature values unchanged |
| `test_load_file_metadata_from_file_name` | `label`/`year` come from the file name (malware → 1, benign → 0); `source_file` is the base name; `label` dtype is `int8` |
| `test_load_file_feature_dtypes_int32` | Every feature column is `int32` (not `int64`/`float64`) |
| `test_load_file_first_column_not_apkname_raises` | `ValueError` when the first column is not named `apkname` |
| `test_load_file_invalid_name_raises` | `ValueError` for a CSV whose name does not match the pattern |
| `test_load_file_existing_metadata_column_raises[year/label/source_file]` | `ValueError` if the file already has a column called `year`, `label` or `source_file` |
| `test_check_columns_identical_passes_for_same_columns` | No error when two files have identical feature columns |
| `test_check_columns_identical_different_name_same_year_raises` | `ValueError` for two files of the same year (2017 benign/malware) differing in one column name |
| `test_check_columns_identical_different_order_same_year_raises` | `ValueError` for two files of the same year differing only in column order |
| `test_check_columns_identical_checks_every_file_not_only_pairs` | `ValueError` when only the third of three files differs (every file is compared) |
| `test_list_data_files_ignores_non_csv` | Non-CSV files are ignored; result sorted by name |
| `test_list_data_files_missing_folder_raises` | `FileNotFoundError` for a missing folder |
| `test_list_data_files_empty_folder_raises` | `FileNotFoundError` for a folder with no CSV files |
| `test_load_dataset_synthetic_combines_all_files` | Combines all files with a fresh 0..n−1 index, no `apkname`, labels {0,1}, rows in sorted-file order |
| `test_load_dataset_synthetic_mismatched_columns_raises` | `load_dataset` raises `ValueError` when files' columns differ in order |
| `test_summarize_dataset_synthetic` | Summary has columns `year, n_files, n_rows, n_benign, n_malware, n_features` with correct per-year values |
| `test_config_random_state` | `config.RANDOM_STATE == 42` |
| `test_config_data_dir_from_project_root` | `PROJECT_ROOT` is the repo root; `DATA_DIR`/`RESULTS_DIR` are built from it |
| `test_config_constants_match_agents_md` | `LABEL_MAP`, `N_FEATURES`, `EXPECTED_ROWS_PER_FILE`, `ALL_YEARS`, `FEATURE_DTYPE` match `AGENTS.md`/`PLAN.md` |

**Real-data tests (`input_data/`, module-scoped fixture)**

| Test | What it checks |
|------|----------------|
| `test_real_sixteen_files_two_per_year` | 16 CSV files; one benign and one malware file for each year 2014–2021 |
| `test_real_raw_files_have_1849_columns_first_is_apkname` | Every raw file has 1,849 columns and the first (dropped) column is named `apkname` |
| `test_real_total_rows` | 99,000 rows in the combined dataset |
| `test_real_rows_per_file` | 9,000 rows per file for 2014–2018, 1,500 for 2019–2021 |
| `test_real_feature_columns_after_drop` | 1,848 feature columns, no `apkname`, metadata not among features, 1,851 total columns |
| `test_real_balanced_classes_per_year` | Benign = malware per year (9,000/9,000 or 1,500/1,500) |
| `test_real_labels_and_years` | Labels exactly {0, 1}; years exactly 2014–2021 |
| `test_real_columns_identical_across_files` | Raw headers identical (names and order) across all 16 files; `check_columns_identical` passes; no NaN in combined features |
| `test_real_feature_dtypes_int32` | All 1,848 feature columns are `int32` |
| `test_real_features_non_negative` | All feature counts are ≥ 0 |
| `test_real_summary_matches_agents_md` | `summarize_dataset` matches the `AGENTS.md` table for every year |

### Full pytest output

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
plugins: anyio-4.15.1
collecting ... collected 47 items

tests/test_step1_data.py::test_parse_file_name_malware PASSED            [  2%]
tests/test_step1_data.py::test_parse_file_name_benign PASSED             [  4%]
tests/test_step1_data.py::test_parse_file_name_full_path_and_path_object PASSED [  6%]
tests/test_step1_data.py::test_parse_file_name_returns_ints PASSED       [  8%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_unknown_api.csv] PASSED [ 10%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[2017_malware.csv] PASSED [ 12%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_17_malware_api.csv] PASSED [ 14%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_malware_api.txt] PASSED [ 17%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_Malware_api.csv] PASSED [ 19%]
tests/test_step1_data.py::test_drop_first_column_by_position PASSED      [ 21%]
tests/test_step1_data.py::test_drop_first_column_is_positional_not_by_name PASSED [ 23%]
tests/test_step1_data.py::test_drop_first_column_keeps_row_order PASSED  [ 25%]
tests/test_step1_data.py::test_drop_first_column_returns_copy PASSED     [ 27%]
tests/test_step1_data.py::test_drop_first_column_one_column_raises PASSED [ 29%]
tests/test_step1_data.py::test_load_file_shape_and_columns PASSED        [ 31%]
tests/test_step1_data.py::test_load_file_header_not_data_and_values_unchanged PASSED [ 34%]
tests/test_step1_data.py::test_load_file_metadata_from_file_name PASSED  [ 36%]
tests/test_step1_data.py::test_load_file_feature_dtypes_int32 PASSED     [ 38%]
tests/test_step1_data.py::test_load_file_first_column_not_apkname_raises PASSED [ 40%]
tests/test_step1_data.py::test_load_file_invalid_name_raises PASSED      [ 42%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[year] PASSED [ 44%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[label] PASSED [ 46%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[source_file] PASSED [ 48%]
tests/test_step1_data.py::test_check_columns_identical_passes_for_same_columns PASSED [ 51%]
tests/test_step1_data.py::test_check_columns_identical_different_name_same_year_raises PASSED [ 53%]
tests/test_step1_data.py::test_check_columns_identical_different_order_same_year_raises PASSED [ 55%]
tests/test_step1_data.py::test_check_columns_identical_checks_every_file_not_only_pairs PASSED [ 57%]
tests/test_step1_data.py::test_list_data_files_ignores_non_csv PASSED    [ 59%]
tests/test_step1_data.py::test_list_data_files_missing_folder_raises PASSED [ 61%]
tests/test_step1_data.py::test_list_data_files_empty_folder_raises PASSED [ 63%]
tests/test_step1_data.py::test_load_dataset_synthetic_combines_all_files PASSED [ 65%]
tests/test_step1_data.py::test_load_dataset_synthetic_mismatched_columns_raises PASSED [ 68%]
tests/test_step1_data.py::test_summarize_dataset_synthetic PASSED        [ 70%]
tests/test_step1_data.py::test_config_random_state PASSED                [ 72%]
tests/test_step1_data.py::test_config_data_dir_from_project_root PASSED  [ 74%]
tests/test_step1_data.py::test_config_constants_match_agents_md PASSED   [ 76%]
tests/test_step1_data.py::test_real_sixteen_files_two_per_year PASSED    [ 78%]
tests/test_step1_data.py::test_real_raw_files_have_1849_columns_first_is_apkname PASSED [ 80%]
tests/test_step1_data.py::test_real_total_rows PASSED                    [ 82%]
tests/test_step1_data.py::test_real_rows_per_file PASSED                 [ 85%]
tests/test_step1_data.py::test_real_feature_columns_after_drop PASSED    [ 87%]
tests/test_step1_data.py::test_real_balanced_classes_per_year PASSED     [ 89%]
tests/test_step1_data.py::test_real_labels_and_years PASSED              [ 91%]
tests/test_step1_data.py::test_real_columns_identical_across_files PASSED [ 93%]
tests/test_step1_data.py::test_real_feature_dtypes_int32 PASSED          [ 95%]
tests/test_step1_data.py::test_real_features_non_negative PASSED         [ 97%]
tests/test_step1_data.py::test_real_summary_matches_agents_md PASSED     [100%]

============================= 47 passed in 28.26s =============================
```

### Failing tests

None. All 47 tests passed; no tests were skipped.


---

## Re-run after fixes (R1–R3), 2026-10-28: 80 tests, 80 passed, 0 failed, 0 skipped

The project lead accepted review findings R1–R3 and the builder fixed them. This run adds 33 tests for those fixes to `tests/test_step1_data.py`. The 47 tests from Run 1 are unchanged. Run 1 had no failures, so this re-run fixes no earlier test failures. It checks the new behavior required by R1–R3.

### New tests and what they check

**Helper:** `make_valid_combined_frame()` and the module-scoped `valid_frame` fixture build an in-memory frame shaped like the real combined dataset. It has 16 files (one benign and one malware file per year, 2014–2021), the verified row counts from `AGENTS.md` (9,000 rows per file for 2014–2018 and 1,500 for 2019–2021, so 99,000 rows) and 1,848 all-zero feature columns stored as `uint8` (about 180 MB), plus `year`, `label` and `source_file`. Each failure test changes exactly one thing in a copy of this valid frame, so only the condition under test can make validation fail.

**R1: `validate_dataset(df)` (synthetic)**

| Test | What it checks |
|------|----------------|
| `test_validate_dataset_accepts_valid_frame` | Passing case: the valid 99,000-row, 1,848-feature frame does not raise. |
| `test_validate_dataset_does_not_modify_frame` | Validation does not change the frame's shape or columns. |
| `test_validate_dataset_missing_year_raises[2014, 2021]` | Years not exactly 2014–2021 (a first or last year missing) → `ValueError`. |
| `test_validate_dataset_extra_year_raises[1999, 2013, 2022]` | Years not exactly 2014–2021 (a complete, balanced extra year added) → `ValueError`. |
| `test_validate_dataset_year_missing_malware_file_raises` | 2019 has only a benign file → `ValueError`. |
| `test_validate_dataset_year_missing_benign_file_raises` | 2016 has only a malware file → `ValueError`. |
| `test_validate_dataset_year_with_two_benign_files_raises` | 2020 has two benign files and no malware file (row counts unchanged) → `ValueError`. |
| `test_validate_dataset_year_with_third_file_raises` | 2019 has a third, correctly sized file (a second malware file) → `ValueError`. |
| `test_validate_dataset_file_one_row_short_raises[2015-0, 2018-1, 2021-0]` | One file is one row short of the `AGENTS.md` count → `ValueError`. |
| `test_validate_dataset_file_one_row_extra_raises` | The 2017 malware file has 9,001 rows → `ValueError`. |
| `test_validate_dataset_assignment_row_counts_raise` | 1,500 rows in every file (the `ASSIGNMENT.md` number, wrong for 2014–2018) → `ValueError`. |
| `test_validate_dataset_one_feature_missing_raises` | 1,847 feature columns → `ValueError`. |
| `test_validate_dataset_one_feature_extra_raises` | 1,849 feature columns → `ValueError`. |
| `test_validate_dataset_small_loaded_frame_raises` | A tiny dataset loaded with `load_dataset` from `tmp_path` (2 years, 3 rows per file, 3 features) → `ValueError`. |
| `test_main_rejects_incomplete_dataset` | `main(data_dir=..., results_dir=...)` on a well-formed but incomplete `tmp_path` dataset raises `ValueError`, so `main` validates the data. |
| `test_main_calls_validate_dataset_spy` | A spy that replaces `validate_dataset` is called exactly once by `main`, with the combined frame (4 rows × 6 columns). |

**R2: `load_dataset(data_dir)` rejects years outside 2014–2021**

| Test | What it checks |
|------|----------------|
| `test_load_dataset_rejects_year_outside_range[1999, 2013, 2022, 2030]` | A valid 2014 pair plus a correctly named file for an out-of-range year → `ValueError`. |
| `test_load_dataset_rejects_only_out_of_range_file` | `sampled_1999_benign_api.csv` alone: the name parses as `(1999, 0)`, but `load_dataset` raises `ValueError`. |
| `test_load_dataset_accepts_boundary_years[2014, 2021]` | The boundary years 2014 and 2021 are still accepted. |

**R3: `get_feature_columns(df)` never returns `apkname`**

| Test | What it checks |
|------|----------------|
| `test_get_feature_columns_excludes_apkname_first` | A frame with `apkname` first plus metadata returns only the feature columns. |
| `test_get_feature_columns_excludes_apkname_any_position` | `apkname` in the middle is excluded too. |
| `test_get_feature_columns_raw_frame_without_metadata` | A raw frame (`apkname` + features, no metadata) returns only the features. |
| `test_get_feature_columns_keeps_order_of_other_columns` | The remaining feature columns keep their original order. |

**R1 on real data**

| Test | What it checks |
|------|----------------|
| `test_real_validate_dataset_accepts_real_data` | `validate_dataset` accepts the real `input_data/` dataset (it reuses the module-scoped `real_df` fixture). |

### Full pytest output

Command: `python -m pytest tests/ -v`

```
﻿============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
plugins: anyio-4.15.1
collecting ... collected 80 items

tests/test_step1_data.py::test_parse_file_name_malware PASSED            [  1%]
tests/test_step1_data.py::test_parse_file_name_benign PASSED             [  2%]
tests/test_step1_data.py::test_parse_file_name_full_path_and_path_object PASSED [  3%]
tests/test_step1_data.py::test_parse_file_name_returns_ints PASSED       [  5%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_unknown_api.csv] PASSED [  6%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[2017_malware.csv] PASSED [  7%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_17_malware_api.csv] PASSED [  8%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_malware_api.txt] PASSED [ 10%]
tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_Malware_api.csv] PASSED [ 11%]
tests/test_step1_data.py::test_drop_first_column_by_position PASSED      [ 12%]
tests/test_step1_data.py::test_drop_first_column_is_positional_not_by_name PASSED [ 13%]
tests/test_step1_data.py::test_drop_first_column_keeps_row_order PASSED  [ 15%]
tests/test_step1_data.py::test_drop_first_column_returns_copy PASSED     [ 16%]
tests/test_step1_data.py::test_drop_first_column_one_column_raises PASSED [ 17%]
tests/test_step1_data.py::test_load_file_shape_and_columns PASSED        [ 18%]
tests/test_step1_data.py::test_load_file_header_not_data_and_values_unchanged PASSED [ 20%]
tests/test_step1_data.py::test_load_file_metadata_from_file_name PASSED  [ 21%]
tests/test_step1_data.py::test_load_file_feature_dtypes_int32 PASSED     [ 22%]
tests/test_step1_data.py::test_load_file_first_column_not_apkname_raises PASSED [ 23%]
tests/test_step1_data.py::test_load_file_invalid_name_raises PASSED      [ 25%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[year] PASSED [ 26%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[label] PASSED [ 27%]
tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[source_file] PASSED [ 28%]
tests/test_step1_data.py::test_check_columns_identical_passes_for_same_columns PASSED [ 30%]
tests/test_step1_data.py::test_check_columns_identical_different_name_same_year_raises PASSED [ 31%]
tests/test_step1_data.py::test_check_columns_identical_different_order_same_year_raises PASSED [ 32%]
tests/test_step1_data.py::test_check_columns_identical_checks_every_file_not_only_pairs PASSED [ 33%]
tests/test_step1_data.py::test_list_data_files_ignores_non_csv PASSED    [ 35%]
tests/test_step1_data.py::test_list_data_files_missing_folder_raises PASSED [ 36%]
tests/test_step1_data.py::test_list_data_files_empty_folder_raises PASSED [ 37%]
tests/test_step1_data.py::test_load_dataset_synthetic_combines_all_files PASSED [ 38%]
tests/test_step1_data.py::test_load_dataset_synthetic_mismatched_columns_raises PASSED [ 40%]
tests/test_step1_data.py::test_summarize_dataset_synthetic PASSED        [ 41%]
tests/test_step1_data.py::test_config_random_state PASSED                [ 42%]
tests/test_step1_data.py::test_config_data_dir_from_project_root PASSED  [ 43%]
tests/test_step1_data.py::test_config_constants_match_agents_md PASSED   [ 45%]
tests/test_step1_data.py::test_real_sixteen_files_two_per_year PASSED    [ 46%]
tests/test_step1_data.py::test_real_raw_files_have_1849_columns_first_is_apkname PASSED [ 47%]
tests/test_step1_data.py::test_real_total_rows PASSED                    [ 48%]
tests/test_step1_data.py::test_real_rows_per_file PASSED                 [ 50%]
tests/test_step1_data.py::test_real_feature_columns_after_drop PASSED    [ 51%]
tests/test_step1_data.py::test_real_balanced_classes_per_year PASSED     [ 52%]
tests/test_step1_data.py::test_real_labels_and_years PASSED              [ 53%]
tests/test_step1_data.py::test_real_columns_identical_across_files PASSED [ 55%]
tests/test_step1_data.py::test_real_feature_dtypes_int32 PASSED          [ 56%]
tests/test_step1_data.py::test_real_features_non_negative PASSED         [ 57%]
tests/test_step1_data.py::test_real_summary_matches_agents_md PASSED     [ 58%]
tests/test_step1_data.py::test_validate_dataset_accepts_valid_frame PASSED [ 60%]
tests/test_step1_data.py::test_validate_dataset_does_not_modify_frame PASSED [ 61%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2014] PASSED [ 62%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2021] PASSED [ 63%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[1999] PASSED [ 65%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2013] PASSED [ 66%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2022] PASSED [ 67%]
tests/test_step1_data.py::test_validate_dataset_year_missing_malware_file_raises PASSED [ 68%]
tests/test_step1_data.py::test_validate_dataset_year_missing_benign_file_raises PASSED [ 70%]
tests/test_step1_data.py::test_validate_dataset_year_with_two_benign_files_raises PASSED [ 71%]
tests/test_step1_data.py::test_validate_dataset_year_with_third_file_raises PASSED [ 72%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2015-0] PASSED [ 73%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2018-1] PASSED [ 75%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2021-0] PASSED [ 76%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_extra_raises PASSED [ 77%]
tests/test_step1_data.py::test_validate_dataset_assignment_row_counts_raise PASSED [ 78%]
tests/test_step1_data.py::test_validate_dataset_one_feature_missing_raises PASSED [ 80%]
tests/test_step1_data.py::test_validate_dataset_one_feature_extra_raises PASSED [ 81%]
tests/test_step1_data.py::test_validate_dataset_small_loaded_frame_raises PASSED [ 82%]
tests/test_step1_data.py::test_main_rejects_incomplete_dataset PASSED    [ 83%]
tests/test_step1_data.py::test_main_calls_validate_dataset_spy PASSED    [ 85%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[1999] PASSED [ 86%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2013] PASSED [ 87%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2022] PASSED [ 88%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2030] PASSED [ 90%]
tests/test_step1_data.py::test_load_dataset_rejects_only_out_of_range_file PASSED [ 91%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2014] PASSED [ 92%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2021] PASSED [ 93%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_first PASSED [ 95%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_any_position PASSED [ 96%]
tests/test_step1_data.py::test_get_feature_columns_raw_frame_without_metadata PASSED [ 97%]
tests/test_step1_data.py::test_get_feature_columns_keeps_order_of_other_columns PASSED [ 98%]
tests/test_step1_data.py::test_real_validate_dataset_accepts_real_data PASSED [100%]

============================= 80 passed in 30.07s =============================
```

### Failing tests

None. All 80 tests passed (the 47 tests from Run 1 and the 33 new R1–R3 tests), and none were skipped. The fixes for R1, R2 and R3 behave as required.

### Run 1: PASSED

- Time: 2026-11-01T13:12:05-06:00
- Commit: b54be49
- Result: 80 passed in 47.63s
- Files: test_step1_data.py

```
... (52 earlier lines omitted)
tests/test_step1_data.py::test_real_feature_dtypes_int32 PASSED          [ 56%]
tests/test_step1_data.py::test_real_features_non_negative PASSED         [ 57%]
tests/test_step1_data.py::test_real_summary_matches_agents_md PASSED     [ 58%]
tests/test_step1_data.py::test_validate_dataset_accepts_valid_frame PASSED [ 60%]
tests/test_step1_data.py::test_validate_dataset_does_not_modify_frame PASSED [ 61%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2014] PASSED [ 62%]
tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2021] PASSED [ 63%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[1999] PASSED [ 65%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2013] PASSED [ 66%]
tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2022] PASSED [ 67%]
tests/test_step1_data.py::test_validate_dataset_year_missing_malware_file_raises PASSED [ 68%]
tests/test_step1_data.py::test_validate_dataset_year_missing_benign_file_raises PASSED [ 70%]
tests/test_step1_data.py::test_validate_dataset_year_with_two_benign_files_raises PASSED [ 71%]
tests/test_step1_data.py::test_validate_dataset_year_with_third_file_raises PASSED [ 72%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2015-0] PASSED [ 73%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2018-1] PASSED [ 75%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2021-0] PASSED [ 76%]
tests/test_step1_data.py::test_validate_dataset_file_one_row_extra_raises PASSED [ 77%]
tests/test_step1_data.py::test_validate_dataset_assignment_row_counts_raise PASSED [ 78%]
tests/test_step1_data.py::test_validate_dataset_one_feature_missing_raises PASSED [ 80%]
tests/test_step1_data.py::test_validate_dataset_one_feature_extra_raises PASSED [ 81%]
tests/test_step1_data.py::test_validate_dataset_small_loaded_frame_raises PASSED [ 82%]
tests/test_step1_data.py::test_main_rejects_incomplete_dataset PASSED    [ 83%]
tests/test_step1_data.py::test_main_calls_validate_dataset_spy PASSED    [ 85%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[1999] PASSED [ 86%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2013] PASSED [ 87%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2022] PASSED [ 88%]
tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2030] PASSED [ 90%]
tests/test_step1_data.py::test_load_dataset_rejects_only_out_of_range_file PASSED [ 91%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2014] PASSED [ 92%]
tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2021] PASSED [ 93%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_first PASSED [ 95%]
tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_any_position PASSED [ 96%]
tests/test_step1_data.py::test_get_feature_columns_raw_frame_without_metadata PASSED [ 97%]
tests/test_step1_data.py::test_get_feature_columns_keeps_order_of_other_columns PASSED [ 98%]
tests/test_step1_data.py::test_real_validate_dataset_accepts_real_data PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step1_data.py::test_parse_file_name_malware
PASSED tests/test_step1_data.py::test_parse_file_name_benign
PASSED tests/test_step1_data.py::test_parse_file_name_full_path_and_path_object
PASSED tests/test_step1_data.py::test_parse_file_name_returns_ints
PASSED tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_unknown_api.csv]
PASSED tests/test_step1_data.py::test_parse_file_name_rejects_invalid[2017_malware.csv]
PASSED tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_17_malware_api.csv]
PASSED tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_malware_api.txt]
PASSED tests/test_step1_data.py::test_parse_file_name_rejects_invalid[sampled_2017_Malware_api.csv]
PASSED tests/test_step1_data.py::test_drop_first_column_by_position
PASSED tests/test_step1_data.py::test_drop_first_column_is_positional_not_by_name
PASSED tests/test_step1_data.py::test_drop_first_column_keeps_row_order
PASSED tests/test_step1_data.py::test_drop_first_column_returns_copy
PASSED tests/test_step1_data.py::test_drop_first_column_one_column_raises
PASSED tests/test_step1_data.py::test_load_file_shape_and_columns
PASSED tests/test_step1_data.py::test_load_file_header_not_data_and_values_unchanged
PASSED tests/test_step1_data.py::test_load_file_metadata_from_file_name
PASSED tests/test_step1_data.py::test_load_file_feature_dtypes_int32
PASSED tests/test_step1_data.py::test_load_file_first_column_not_apkname_raises
PASSED tests/test_step1_data.py::test_load_file_invalid_name_raises
PASSED tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[year]
PASSED tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[label]
PASSED tests/test_step1_data.py::test_load_file_existing_metadata_column_raises[source_file]
PASSED tests/test_step1_data.py::test_check_columns_identical_passes_for_same_columns
PASSED tests/test_step1_data.py::test_check_columns_identical_different_name_same_year_raises
PASSED tests/test_step1_data.py::test_check_columns_identical_different_order_same_year_raises
PASSED tests/test_step1_data.py::test_check_columns_identical_checks_every_file_not_only_pairs
PASSED tests/test_step1_data.py::test_list_data_files_ignores_non_csv
PASSED tests/test_step1_data.py::test_list_data_files_missing_folder_raises
PASSED tests/test_step1_data.py::test_list_data_files_empty_folder_raises
PASSED tests/test_step1_data.py::test_load_dataset_synthetic_combines_all_files
PASSED tests/test_step1_data.py::test_load_dataset_synthetic_mismatched_columns_raises
PASSED tests/test_step1_data.py::test_summarize_dataset_synthetic
PASSED tests/test_step1_data.py::test_config_random_state
PASSED tests/test_step1_data.py::test_config_data_dir_from_project_root
PASSED tests/test_step1_data.py::test_config_constants_match_agents_md
PASSED tests/test_step1_data.py::test_real_sixteen_files_two_per_year
PASSED tests/test_step1_data.py::test_real_raw_files_have_1849_columns_first_is_apkname
PASSED tests/test_step1_data.py::test_real_total_rows
PASSED tests/test_step1_data.py::test_real_rows_per_file
PASSED tests/test_step1_data.py::test_real_feature_columns_after_drop
PASSED tests/test_step1_data.py::test_real_balanced_classes_per_year
PASSED tests/test_step1_data.py::test_real_labels_and_years
PASSED tests/test_step1_data.py::test_real_columns_identical_across_files
PASSED tests/test_step1_data.py::test_real_feature_dtypes_int32
PASSED tests/test_step1_data.py::test_real_features_non_negative
PASSED tests/test_step1_data.py::test_real_summary_matches_agents_md
PASSED tests/test_step1_data.py::test_validate_dataset_accepts_valid_frame
PASSED tests/test_step1_data.py::test_validate_dataset_does_not_modify_frame
PASSED tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2014]
PASSED tests/test_step1_data.py::test_validate_dataset_missing_year_raises[2021]
PASSED tests/test_step1_data.py::test_validate_dataset_extra_year_raises[1999]
PASSED tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2013]
PASSED tests/test_step1_data.py::test_validate_dataset_extra_year_raises[2022]
PASSED tests/test_step1_data.py::test_validate_dataset_year_missing_malware_file_raises
PASSED tests/test_step1_data.py::test_validate_dataset_year_missing_benign_file_raises
PASSED tests/test_step1_data.py::test_validate_dataset_year_with_two_benign_files_raises
PASSED tests/test_step1_data.py::test_validate_dataset_year_with_third_file_raises
PASSED tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2015-0]
PASSED tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2018-1]
PASSED tests/test_step1_data.py::test_validate_dataset_file_one_row_short_raises[2021-0]
PASSED tests/test_step1_data.py::test_validate_dataset_file_one_row_extra_raises
PASSED tests/test_step1_data.py::test_validate_dataset_assignment_row_counts_raise
PASSED tests/test_step1_data.py::test_validate_dataset_one_feature_missing_raises
PASSED tests/test_step1_data.py::test_validate_dataset_one_feature_extra_raises
PASSED tests/test_step1_data.py::test_validate_dataset_small_loaded_frame_raises
PASSED tests/test_step1_data.py::test_main_rejects_incomplete_dataset
PASSED tests/test_step1_data.py::test_main_calls_validate_dataset_spy
PASSED tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[1999]
PASSED tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2013]
PASSED tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2022]
PASSED tests/test_step1_data.py::test_load_dataset_rejects_year_outside_range[2030]
PASSED tests/test_step1_data.py::test_load_dataset_rejects_only_out_of_range_file
PASSED tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2014]
PASSED tests/test_step1_data.py::test_load_dataset_accepts_boundary_years[2021]
PASSED tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_first
PASSED tests/test_step1_data.py::test_get_feature_columns_excludes_apkname_any_position
PASSED tests/test_step1_data.py::test_get_feature_columns_raw_frame_without_metadata
PASSED tests/test_step1_data.py::test_get_feature_columns_keeps_order_of_other_columns
PASSED tests/test_step1_data.py::test_real_validate_dataset_accepts_real_data
============================= 80 passed in 47.63s =============================
```
