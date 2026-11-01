# Step 1 Review

**Summary:** Reviewed `reviews/step1.diff` (new `requirements.txt`, `src/__init__.py`, `src/config.py`, `src/data_loading.py`, `src/main.py`) against `AGENTS.md` and PLAN.md "Step 1: Prepare the Data", the module layout and leakage guards 5 and 6.

## Comments (reviewer)
| # | Severity | Category | File:line | Problem | Suggested fix |
|----|----------|----------|-----------|---------|---------------|
| 1 | Low | Plan | `src/main.py:31-41`, `src/config.py:43` | Nothing in the code checks the loaded data against the verified facts. `EXPECTED_ROWS_PER_FILE`, `ALL_YEARS` and `N_FEATURES` are defined but never used. If a file were missing (e.g. no `sampled_2019_malware_api.csv`), had the wrong row count, or the folder held only part of the data, `python -m src.main` would still succeed and save a summary that looks normal. Step 1's "Done when" needs the summary to match the `AGENTS.md` table, but only the tests (outside the pipeline) check this. | In `main`, or in a small `validate_dataset(df)` helper, check that the years equal `ALL_YEARS`, that each year has exactly one benign and one malware file with `EXPECTED_ROWS_PER_FILE[year]` rows each, and that there are `N_FEATURES` feature columns. Log any mismatch as a warning, or raise `ValueError`. |
| 2 | Low | Bug | `src/data_loading.py:48-64` | `parse_file_name` accepts any 4-digit year (e.g. `sampled_1999_benign_api.csv`), and `load_dataset` accepts two files with the same year and label only if their names differ, which the regex rules out. So a stray but well-formed file for a year outside 2014–2021 would be loaded silently and could later end up in neither split. This is not wrong under the PLAN contract, which only requires the regex match. | Optional: in `load_dataset` or the R1 check, raise or warn if a parsed year is not in `ALL_YEARS`. Keep `parse_file_name` as specified so the contract tests still pass. |
| 3 | Low | Leakage (defensive) | `src/data_loading.py:147-149` | `get_feature_columns` excludes only `META_COLUMNS`. `apkname` is safe today because `load_file` checks it by name and drops it, but if a frame that still has `apkname` (e.g. a raw frame in a later step or test) is passed in, the identifier would be returned as a feature. Guard 5 lists `apkname` with the metadata columns. | Also exclude `ID_COLUMN` in `get_feature_columns`, e.g. `excluded = {*META_COLUMNS, ID_COLUMN}`. This does not change the behavior on loaded data. |
| 4 | Low | Clarity / memory | `src/data_loading.py:162-168`, `src/data_loading.py:117` | Memory peaks at about twice the dataset size: all 16 frames stay in `frames` while `pd.concat` builds the combined copy, about 0.73 GB × 2 ≈ 1.5 GB of `int32` features. Also, `source_file` is stored as an `object` column, one Python string reference per row. Both are acceptable, but they are not noted anywhere. Feature dtypes are correct (`int32`, `label` `int8`, `year` `int16`). | Optional: make `source_file` a `category` dtype (`pd.Categorical`) and clear `frames` right after concat, or add a comment noting the expected peak memory. Report the real figure from the `main` memory log in `docs/step1_data_summary.md`. |

**No problems found in these categories:**
- **Bug:** the first column is checked by name (`apkname`) and then dropped by position. The header is read with `nrows=0`, so it is never read as data. Explicit dtypes cover every column. A metadata name clash raises `ValueError`. Columns are checked for identical names and order before concat, so concat cannot add NaN columns or upcast types. `ignore_index=True` keeps file order. The error types match the plan (`FileNotFoundError` in `list_data_files`, `ValueError` in the others).
- **Leakage:** the year and label come only from the file name. `apkname` is removed before anything else happens. `label`, `year` and `source_file` sit in `META_COLUMNS` and are excluded by `get_feature_columns`. Nothing is split, fitted or shuffled in this step. Guard 6 (identical columns per file) is in place.
- **Metric:** no metrics in Step 1 (not applicable).
- **Plan:** every Step 1 function exists with the planned name and type-hinted signature (`list_data_files`, `parse_file_name`, `drop_first_column`, `load_file`, `check_columns_identical`, `get_feature_columns`, `load_dataset`, `summarize_dataset`, `main(data_dir=None, results_dir=None)`). All the `config` constants are present. Paths are function arguments, and `main` resolves its defaults at call time. There is no import-time work, `logging` is used instead of `print`, and only shapes and the 8-row summary are logged. `results/step1_data_summary.csv` is saved. `requirements.txt` has lower bounds for Python 3.12. The only gap is R1.
- **Clarity:** the module and public functions have docstrings and type hints, and the major steps in `load_file`, `load_dataset` and `main` have numbered comments. Names are `snake_case`, and there is no dead or duplicated code. (The unused `config` constants are planned for later steps; see R1.)

**Verdict:** Approve

## Decision log (student)

> **Reformatted by the student on 2026-11-01** to the harness template (`templates/review_report.md`), because the harness arrived after this review was written. The reviewer's comments are unchanged except that IDs R1, R2, ... are now numbered 1, 2, .... The original decision log tables are kept below the new one.

| # | Decision | Reason | Fixed in commit |
| --- | --- | --- | --- |
| 1 | Accepted | Verified: `EXPECTED_ROWS_PER_FILE`, `ALL_YEARS` and `N_FEATURES` are defined in src/config.py but never used. A missing or truncated file would go unnoticed, so `main` should validate the dataset against them. | ab1bc6c |
| 2 | Accepted | Cheap and related to R1. `load_dataset` should reject files for years outside `ALL_YEARS`; `parse_file_name` stays as the plan says. | ab1bc6c |
| 3 | Accepted | Verified: `get_feature_columns` excludes only META_COLUMNS. It is safe today, but leakage guard 5 says apkname must never be a feature, so exclude ID_COLUMN too (defense in depth). | ab1bc6c |
| 4 | Accepted (changed from Rejected) | On reflection I prefer to take the reviewer's suggestion: store `source_file` as a `category` dtype. The memory saving is small, but the change is low-risk and keeps the data compact. This supersedes the earlier rejection (see the revision table below). | e122fae |

### Original decision log (as written on 2026-10-28)
_Filled in by the project lead, not the reviewer._
| ID | Source | Decision | Reason |
|----|--------|----------|--------|
| R1 | Review | Accepted | Verified: `EXPECTED_ROWS_PER_FILE`, `ALL_YEARS` and `N_FEATURES` are defined in src/config.py but never used. A missing or truncated file would go unnoticed, so `main` should validate the dataset against them. |
| R2 | Review | Accepted | Cheap and related to R1. `load_dataset` should reject files for years outside `ALL_YEARS`; `parse_file_name` stays as the plan says. |
| R3 | Review | Accepted | Verified: `get_feature_columns` excludes only META_COLUMNS. It is safe today, but leakage guard 5 says apkname must never be a feature, so exclude ID_COLUMN too (defense in depth). |
| R4 | Review | **Rejected** | The ~1.5 GB peak is already documented in docs/step1_data_summary.md (Runtime and memory), and it comes from `pd.concat`, not `source_file`. A category dtype for ~99k short strings would save only a few MB, which is not worth a change. |
| Tests | Tester (tests/step1_test_log.md) | No failures | The lead re-ran `python -m pytest tests/ -q`: 47 passed in 26.0 s, matching the tester's log. |

### Decision log revision (2026-10-28, by the lead after reviewing every comment personally)
| ID | Source | Decision | Reason |
|----|--------|----------|--------|
| R1 | Review | Accepted (confirmed) | Re-reviewed: a missing or short file would otherwise go unnoticed. |
| R2 | Review | Accepted (confirmed) | Re-reviewed: unexpected years should stop the run. |
| R3 | Review | Accepted (confirmed) | Re-reviewed: an explicit apkname exclusion guards against leakage. |
| R4 | Review | **Accepted (changed from Rejected)** | On reflection I prefer to take the reviewer's suggestion: store `source_file` as a `category` dtype. The memory saving is small, but the change is low-risk and keeps the data compact. This supersedes the earlier rejection above. |
