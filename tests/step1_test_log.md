# Step 1 Test Log: Prepare the Data

- **Tester session:** fresh session, 2026-10-28. Inputs: `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` (Step 1 "How it will be tested"), and `src/` signatures only.
- **Test file:** `tests/test_step1_data.py` (plus `tests/conftest.py`, which only puts the project root on `sys.path`).
- **Command:** `python -m pytest tests/ -v` from the project root.
- **Real data:** `input_data/` was present, so the real-data tests ran (none skipped). The full dataset is loaded once by a module-scoped fixture `real_df`.
- **Expected numbers** come from the verified table in `AGENTS.md` (9,000 rows per file for 2014–2018, 1,500 for 2019–2021, 99,000 total, 1,849 raw columns, 1,848 features), not the 1,500-rows statement in `ASSIGNMENT.md`.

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
