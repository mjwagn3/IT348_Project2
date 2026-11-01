# Step 1: Data Summary (Prepare the Data)

All numbers below come from a real run of `python -m src.main` on the 16 CSV files in `input_data/` (2026-10-28, Python 3.12.10, pandas 3.0.5, numpy 2.5.1). The per-year table is also saved by the run to `results/step1_data_summary.csv`.

## What the code does

`src/data_loading.py` (called from `src/main.py`):

1. **Load the data:** `list_data_files` finds the sorted `*.csv` files in `input_data/`, and `load_file` reads each one. It reads the header first and then the data, with `apkname` as a string and all 1,848 feature columns as `int32`.
2. **Discard the first column:** `load_file` checks that the first column is named `apkname`, then `drop_first_column` drops it by position.
3. **Extract labels:** `parse_file_name` matches the base name against `^sampled_(?P<year>\d{4})_(?P<label>benign|malware)_api\.csv$`. `benign` maps to 0 (goodware) and `malware` to 1. The metadata columns `year` (`int16`), `label` (`int8`) and `source_file` are added. They are not features.
4. **Combine the files:** `check_columns_identical` checks that every file has the same 1,848 feature names in the same order, and then `pd.concat(..., ignore_index=True)` combines the files in sorted file-name order.

## Files loaded per year

| Year | Benign file (label 0) | Malware file (label 1) |
|------|-----------------------|------------------------|
| 2014 | `sampled_2014_benign_api.csv` | `sampled_2014_malware_api.csv` |
| 2015 | `sampled_2015_benign_api.csv` | `sampled_2015_malware_api.csv` |
| 2016 | `sampled_2016_benign_api.csv` | `sampled_2016_malware_api.csv` |
| 2017 | `sampled_2017_benign_api.csv` | `sampled_2017_malware_api.csv` |
| 2018 | `sampled_2018_benign_api.csv` | `sampled_2018_malware_api.csv` |
| 2019 | `sampled_2019_benign_api.csv` | `sampled_2019_malware_api.csv` |
| 2020 | `sampled_2020_benign_api.csv` | `sampled_2020_malware_api.csv` |
| 2021 | `sampled_2021_benign_api.csv` | `sampled_2021_malware_api.csv` |

That is 16 files, 2 per year.

## Rows and columns per file (after dropping the first column)

Every raw file has 1,849 columns, and the first one is `apkname` in all 16 files. After the drop, each file has **1,848 feature columns**, plus the 3 metadata columns added by the loader (1,851 columns in the loaded frame).

| File(s) | Rows per file | Columns in the raw file | Feature columns after the drop |
|---------|---------------|-------------------------|--------------------------------|
| `sampled_{2014..2018}_{benign,malware}_api.csv` (10 files) | 9,000 | 1,849 | 1,848 |
| `sampled_{2019..2021}_{benign,malware}_api.csv` (6 files) | 1,500 | 1,849 | 1,848 |

## Per year: rows, features and malware/goodware counts

Output of `summarize_dataset`, copied from the run log:

| year | n_files | n_rows | n_benign (goodware, 0) | n_malware (1) | n_features |
|------|---------|--------|------------------------|---------------|------------|
| 2014 | 2 | 18,000 | 9,000 | 9,000 | 1,848 |
| 2015 | 2 | 18,000 | 9,000 | 9,000 | 1,848 |
| 2016 | 2 | 18,000 | 9,000 | 9,000 | 1,848 |
| 2017 | 2 | 18,000 | 9,000 | 9,000 | 1,848 |
| 2018 | 2 | 18,000 | 9,000 | 9,000 | 1,848 |
| 2019 | 2 | 3,000 | 1,500 | 1,500 | 1,848 |
| 2020 | 2 | 3,000 | 1,500 | 1,500 | 1,848 |
| 2021 | 2 | 3,000 | 1,500 | 1,500 | 1,848 |
| **Total** | **16** | **99,000** | **49,500** | **49,500** | **1,848** |

The classes are balanced in every year.

## Total shape

- Combined DataFrame: **(99,000, 1,851)**, made up of 1,848 `int32` feature columns plus `year`, `label` and `source_file`.
- Features only: **99,000 × 1,848**.
- There is no `apkname` column, no missing values, and the minimum feature value is 0 (all counts are non-negative).
- Memory: the feature block takes 731.8 MB as `int32` (it would be about 1.46 GB as `int64`), and the whole DataFrame takes 739.7 MB (`memory_usage(deep=True)`).

## Runtime and memory

- `python -m src.main` took **about 23 s** wall-clock (most of it CSV parsing: about 1.8 s per 9,000-row file and about 0.5 s per 1,500-row file).
- Peak memory was **about 1.5 GB** of working set (about 1.9 GB committed). It was measured with Windows `GetProcessMemoryInfo` after `load_dataset`. The peak comes during `pd.concat`, when the 16 per-file frames and the combined frame are in memory together.

## Differences from ASSIGNMENT.md

- `ASSIGNMENT.md` says "Each file has 1,500 rows and 1,849 columns." The **columns** match (1,849). The **rows do not**. Only the 2019–2021 files have 1,500 rows. The 2014–2018 files have **9,000** rows each. So there are 99,000 rows in total, not 16 × 1,500 = 24,000. This matches the verified table in `AGENTS.md`.
- These numbers match `AGENTS.md` and `config.EXPECTED_ROWS_PER_FILE` exactly.

## Fixes after review

The accepted findings in `reviews/step1_review.md` were fixed (R4 was first rejected, then accepted in the lead's decision log revision, and applied afterwards):

- **R1:** added `validate_dataset(df)` in `src/data_loading.py`, called from `main` right after loading. It raises `ValueError`, listing every mismatch, if the years differ from `ALL_YEARS`, if a year does not have exactly one benign and one malware file, if a file's row count differs from `EXPECTED_ROWS_PER_FILE[year]`, or if the feature count is not `N_FEATURES`. On the real data it passes and logs `Dataset validated: years 2014-2021, 2 files per year, expected row counts, 1848 features`.
- **R2:** `load_dataset` now raises `ValueError` for any file whose year (from its name) is not in `ALL_YEARS`, before any file is read. `parse_file_name` is unchanged.
- **R3:** `get_feature_columns` now excludes `ID_COLUMN` (`apkname`) as well as `META_COLUMNS`. This does not change the result on loaded data.
- **R4:** `load_dataset` now converts `source_file` to a `category` dtype right after `pd.concat` (16 categories for 99,000 rows). The combined DataFrame memory in the `main` log went from 739.7 MB to 732.2 MB (`memory_usage(deep=True)`); `python -m src.main` and `python -m pytest tests/ -q` (155 passed, 4 skipped) still pass.

After the fixes, `python -m src.main` succeeds (about 22 s, same per-year table as above), and `python -m pytest tests/ -q` gives 47 passed.

## How to reproduce

```bash
python -m pip install -r requirements.txt
python -m src.main
```

The per-year table is printed in the log and written to `results/step1_data_summary.csv`. From Python:

```python
from src import config
from src.data_loading import load_dataset, summarize_dataset
df = load_dataset(config.DATA_DIR)
print(df.shape)                 # (99000, 1851)
print(summarize_dataset(df))
```

## Environment note for later steps

On this machine, `scikit-learn` and `scipy` install, but `import scipy` (and therefore `import sklearn`) fails with `ImportError: DLL load failed while importing _fblas: An Application Control policy has blocked this file.` This is a Windows Application Control / Smart App Control block, not a code problem. Step 1 uses only pandas and numpy, so it is not affected. Steps 2–7 need scipy and scikit-learn, so this has to be fixed first (for example, by allowing the DLL or using a virtual environment or conda environment the policy allows).
