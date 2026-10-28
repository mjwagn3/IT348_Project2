# IT348 Project 2: Plan (Steps 1–7)

This plan is read by all three agents. The Builder implements it, the Reviewer checks diffs against it, and the Tester derives tests from it. It follows `AGENTS.md`, which is the source of truth. **If `AGENTS.md` and this plan disagree, `AGENTS.md` wins** and this plan is updated.

`AGENTS.md` still has TODO sections (data path, years, row/column counts, file-name pattern, label values, metrics, Python version, entry point). This plan does **not** invent those facts. Anything not yet known is either marked **Assumption Ax**, with an ID so it can be confirmed or replaced later, or listed under [Open questions](#open-questions). The code must read every such value from one place (`src/config.py`), so confirming an assumption means changing one constant, not the logic.

---

## Overview

The goal is a supervised classifier that is trained on some years of data and evaluated on held-out later year(s). The pipeline:

1. **Load** every per-year data file from `data/` and drop the first column (index/ID).
2. **Label** every row from its file's name, which encodes the year and the class label.
3. **Validate** each year: shape, column consistency, dtypes, missing values, class balance.
4. **Split by year** into train / validation / test, with assertions that the year sets don't overlap.
5. **Preprocess** (impute, scale, encode) with transformers fitted on the training years only.
6. **Train** a baseline and at least one stronger model, with `RANDOM_STATE = 42`, and choose a model on the validation year(s).
7. **Evaluate** the chosen model once on the test year(s), and write the metrics and a results report.

The single entry point is `python -m src.main` (**Assumption A1**, which matches the example in `AGENTS.md`). It runs Steps 1–7 in order.

### Assumptions used throughout

| ID  | Assumption | Where it matters |
|-----|------------|------------------|
| A1  | The entry point is `python -m src.main`. | All steps |
| A2  | Python 3.10 or newer, so `list[str]` and `X \| None` type hints work. Dependencies: `pandas`, `numpy`, `scikit-learn`, `joblib`, `pytest`. | Step 1 |
| A3  | Data files are CSVs with a header row, stored directly in `data/` (no subfolders), and found with the glob `*.csv`. | Step 1 |
| A4  | The file name has the form `<year>_<label>.csv` (the example in `AGENTS.md`). It is parsed with the regex `^(?P<year>\d{4})_(?P<label>[A-Za-z0-9-]+)\.csv$`. | Step 2 |
| A5  | Every row in a file has the label from that file's name. A year may have one file per label value. | Steps 2, 3 |
| A6  | The task is **binary** classification. The set of valid labels is `VALID_LABELS` in `config.py`, to be filled in from `AGENTS.md`, and one label is the positive class (`POSITIVE_LABEL`). | Steps 2, 6, 7 |
| A7  | The first column is dropped **by position**, whatever its name. All other columns are candidate features. | Step 1 |
| A8  | All years have the same feature columns, with the same names in the same order, after the first column is dropped. | Step 3 |
| A9  | The year split is chronological: the most recent year is **test**, the year before it is **validation**, and all earlier years are **train**. See [Data split by year](#data-split-by-year). | Steps 4–7 |
| A10 | Metrics (until `AGENTS.md` says otherwise): accuracy, precision, recall and F1 for the positive class, macro-F1, ROC-AUC and the confusion matrix. **Primary metric:** F1 for the positive class, because the classes may be imbalanced. | Steps 6, 7 |
| A11 | Outputs go to `results/` (metrics, report, saved model). This folder is created at runtime and is not committed. | Step 7 |

---

## Data split by year

### Which years

The concrete years are **unknown** (they are TODO in `AGENTS.md`). Until they are filled in, the split follows **Assumption A9**:

| Split      | Years (Assumption A9)               | Purpose |
|------------|-------------------------------------|---------|
| Train      | Every year before the validation year | Fit the preprocessing and the models |
| Validation | The second most recent year          | Choose the model and hyperparameters |
| Test       | The most recent year                 | Final evaluation, used **once** |

In `src/config.py` this is: `TRAIN_YEARS`, `VAL_YEARS` and `TEST_YEARS`, each a `tuple[int, ...] | None`. When they are `None`, `chronological_year_split(available_years)` applies rule A9. Once `AGENTS.md` lists the years, they are written into these constants and the rule is no longer used. If there are fewer than 3 years in total, the validation set is empty and model selection falls back to the training years only (see Step 6). With fewer than 2 years the pipeline raises an error, because there is no held-out test year.

### Why by year and not random

- **It matches how the model will be used:** a model is trained on the past and used on a future year it has never seen. A random split would mix rows from the test year into training, so the test score would measure how well the model interpolates within known years, not how well it generalizes to a new year.
- **Rows within a year are not independent.** They share that year's conditions (economy, data-collection rules, distribution shift). A random split lets the model learn year-specific patterns that "leak" into the test rows from the same year, which inflates the score.
- **Labels come from files, and the files are per year** (A4, A5). A random split would put rows from the same test-year file on both sides of the split.
- The assignment requires that test-year data is never used in training (`AGENTS.md`).

### Leakage guards (every one is required)

1. **Disjoint years, checked in code.** `assert_disjoint_years(train_years, val_years, test_years)` raises `ValueError` if any year is in more than one split or if a split that should have years is empty. It runs inside `split_by_year` and again in `main.py` before training.
2. **Rows checked, not just year lists.** After splitting, `split_by_year` checks that the `year` column of each subset contains only that split's years, and that the three subsets add up to all rows (no row lost or duplicated).
3. **Transformers fitted on train only.** The imputer, scaler and encoder are inside one scikit-learn `Pipeline` (`ColumnTransformer` + model). `.fit` is only ever called with training rows (or train + validation when the final model is refitted, see Step 6). Validation and test rows only go through `.transform` or `.predict`. No `fit_transform` is called on the full dataset anywhere.
4. **No feature selection, column dropping or outlier rules based on non-training data.** For example, "drop columns that are more than 50 % missing" is decided from the training years only and then applied to the others.
5. **Never shuffle across years.** No `train_test_split`, `KFold(shuffle=True)` or any random split over the combined data. Hyperparameter search uses the fixed validation year(s) (`PredefinedSplit`), not random cross-validation.
6. **No target-derived features.** The `label` column and anything computed from it (e.g. target encoding, per-label statistics) are never features. The `year` column and the source file name are **not** features either, because together they identify the file and so the label (A5). The dropped first column (ID) is never re-added. `split_features_target` removes `label`, `year` and `source_file` and asserts none of them remain in `X`.
7. **The test year is used once.** Test data is first touched in Step 7, after the model has been chosen and frozen. Its results are never fed back into model choice. Exploratory statistics in Step 3 are computed per year and logged, but no decision in Steps 5–6 may depend on test-year statistics.
8. **Cross-year duplicate check.** Step 3 logs how many feature rows in the test year are exact duplicates of rows in the training years (it does not remove them; see Open questions).

---

## Module layout (`src/`)

```
src/
├── __init__.py
├── config.py          # paths (relative to project root), RANDOM_STATE, file-name regex,
│                      # VALID_LABELS, POSITIVE_LABEL, TRAIN/VAL/TEST_YEARS, EXPECTED_SHAPES, metric names
├── data_loading.py    # Step 1: find files, read CSV, drop first column, combine years
├── labels.py          # Step 2: parse <year>_<label> from file names, attach label/year columns
├── validation.py      # Step 3: per-year checks and summary (shape, dtypes, NaNs, class balance)
├── splitting.py       # Step 4: year split, disjointness assertions, X/y separation
├── preprocessing.py   # Step 5: ColumnTransformer (impute + scale numeric, impute + one-hot categorical)
├── models.py          # Step 6: baseline + stronger models, training, validation-based selection
├── evaluation.py      # Step 7: metrics on the test year, report writing
└── main.py            # runs Steps 1–7 in order (python -m src.main)

requirements.txt       # Step 1
results/               # created at runtime (Step 7), not committed
    ├── metrics.json
    ├── evaluation_report.md
    └── model.joblib
```

Dependency direction (no cycles): `config` ← `data_loading` ← `labels` ← `validation`, `splitting` ← `preprocessing` ← `models` ← `evaluation` ← `main`. Every module except `main.py` only defines functions and constants; none of them do any work at import time.

Shared column names (defined in `config.py`): `LABEL_COLUMN = "label"`, `YEAR_COLUMN = "year"`, `SOURCE_FILE_COLUMN = "source_file"`. Together they are `META_COLUMNS`.

---

## Step 1: Project setup and data loading

**Goal:** Create the package skeleton and configuration, then load every per-year data file into a DataFrame with the first (index/ID) column removed.

**Approach:**
- `src/config.py`:
  - `PROJECT_ROOT = Path(__file__).resolve().parent.parent`, `DATA_DIR = PROJECT_ROOT / "data"`, `RESULTS_DIR = PROJECT_ROOT / "results"`. No absolute paths.
  - `RANDOM_STATE = 42`.
  - `DATA_FILE_GLOB = "*.csv"` (A3).
  - Placeholders that are filled in from `AGENTS.md` later, each with a `# TODO: from AGENTS.md` comment: `FILE_NAME_PATTERN` (A4), `VALID_LABELS: frozenset[str]`, `POSITIVE_LABEL: str | None`, `TRAIN_YEARS`, `VAL_YEARS`, `TEST_YEARS` (A9), `EXPECTED_SHAPES: dict[int, tuple[int, int]]` (year → (rows, columns after the drop)).
  - `LABEL_COLUMN`, `YEAR_COLUMN`, `SOURCE_FILE_COLUMN`, `META_COLUMNS`.
- `src/data_loading.py`:
  - `list_data_files(data_dir: Path = DATA_DIR) -> list[Path]`: the sorted list of files matching `DATA_FILE_GLOB`. Raises `FileNotFoundError` if the folder doesn't exist or has no matching files.
  - `drop_first_column(df: pd.DataFrame) -> pd.DataFrame`: returns `df.iloc[:, 1:]` as a copy (by position, A7). Raises `ValueError` if `df` has fewer than 2 columns.
  - `load_file(path: Path) -> pd.DataFrame`: `pd.read_csv(path)` (with header, and **not** `index_col=0`, so the drop is explicit and done in one place), then `drop_first_column`. Logs the file name and shape.
  - `load_raw_files(data_dir: Path = DATA_DIR) -> dict[Path, pd.DataFrame]`: loads every file and returns them keyed by path. Labels are attached in Step 2, so this function doesn't combine the files.
- `requirements.txt` with the packages in A2 (with lower-bound versions).
- `src/__init__.py` (empty) and a minimal `src/main.py` with `main() -> None` that so far only loads and logs shapes, under `if __name__ == "__main__":`.
- Use the `logging` module, not `print`. Log shapes, never whole DataFrames.

**Files created/changed:** `src/__init__.py`, `src/config.py`, `src/data_loading.py`, `src/main.py`, `requirements.txt`. If the Builder needs to add `results/` (and possibly `data/`) to `.gitignore`, that is a change the project lead must approve first.

**Data split / leakage notes:** Nothing is split here. Every year is loaded, but each file is kept separate so the year and label from the file name can be attached in Step 2. The ID column is removed here so that it can never become a feature (it could encode row order or the file, and so the year or label).

**How it will be tested** (`tests/test_step1_loading.py`, using small synthetic CSVs written to pytest's `tmp_path`, so the tests don't depend on the real data):
- `drop_first_column` removes exactly the first column, by position, even when it has no name (`Unnamed: 0`) or a normal name such as `id`. Every other column and all rows are kept, in the same order.
- `load_file` on a CSV with *k* columns returns *k − 1* columns and the same number of rows. The header row is not read as data.
- `load_file` does not modify the values in the remaining columns.
- `drop_first_column` raises `ValueError` on a one-column frame.
- `list_data_files` returns only matching files, sorted. Non-CSV files in the folder are ignored. It raises `FileNotFoundError` for a missing or empty folder.
- `load_raw_files` returns one DataFrame per file.
- `config.RANDOM_STATE == 42`, and `config.DATA_DIR` is built from the project root (it isn't a hard-coded absolute path string).
- (Optional, skipped if `data/` is missing) the real files load without error.

**Done when:** `python -m src.main` loads every file in `data/` and logs one shape per file. Every file has lost exactly its first column. The Step 1 tests pass, and there are no absolute paths or `print` calls of DataFrames.

---

## Step 2: Label extraction from file names

**Goal:** Parse the year and class label from each file name, attach them to every row of that file, and combine all files into one DataFrame.

**Approach** (`src/labels.py`):
- `parse_file_name(path: Path | str) -> tuple[int, str]`: matches the **base name** (not the full path) against `config.FILE_NAME_PATTERN` (A4). Returns `(year, label)`. The label is normalized by stripping whitespace and making it lower case. Raises `ValueError` with the offending name if the name doesn't match or if the label is not in `VALID_LABELS` (unless `VALID_LABELS` is still empty, in which case a warning is logged).
- `extract_year(path) -> int` and `extract_label(path) -> str`: thin wrappers around `parse_file_name`.
- `attach_labels(df: pd.DataFrame, path: Path) -> pd.DataFrame`: returns a copy with `year`, `label` and `source_file` (base name) columns added. Raises `ValueError` if `df` already has a column with any of those names, so a real feature is never overwritten (see Open questions).
- `load_labeled_dataset(data_dir: Path = DATA_DIR) -> pd.DataFrame`: `load_raw_files` → `attach_labels` for each file → `pd.concat(..., ignore_index=True)`. Logs the row count per (year, label).
- `main.py` now calls `load_labeled_dataset`.

**Files created/changed:** `src/labels.py` (new), `src/main.py`, `src/config.py` (only if a constant is missing).

**Data split / leakage notes:** The year from the file name is the **only** source of the year used for splitting in Step 4. `label`, `year` and `source_file` are metadata. They are added as separate columns and are excluded from the features in Step 4 (guard 6). Because the label is constant within a file (A5), any column that identifies the file would give away the label. This is why `source_file` must never become a feature.

**How it will be tested** (`tests/test_step2_labels.py`):
- `parse_file_name("2019_bankrupt.csv")` returns `(2019, "bankrupt")`. The same holds for a full path (`data/2019_bankrupt.csv`) and for a `Path` object. (The example names come from `AGENTS.md`. The tester sets `VALID_LABELS` for the test with `monkeypatch` if it's still empty.)
- Upper-case or padded labels are normalized.
- Invalid names raise `ValueError`: no year (`bankrupt.csv`), a year that isn't 4 digits (`19_bankrupt.csv`), no label (`2019_.csv`), the wrong extension (`2019_bankrupt.txt`), an extra part (`2019_bankrupt_v2.csv`), and an unknown label when `VALID_LABELS` is set.
- `attach_labels` adds the three columns with the correct constant values on every row, doesn't change the row count, doesn't change the feature columns, and raises an error if a column called `label` already exists.
- `load_labeled_dataset` on a `tmp_path` with e.g. `2018_a.csv`, `2018_b.csv` and `2019_a.csv` returns the total number of rows, has the correct (year, label) counts, and has no first/ID column.

**Done when:** Every row in the combined DataFrame has a valid `year` and `label` that match its source file. Bad file names fail loudly with a clear message. The Step 2 tests pass.

---

## Step 3: Data validation per year

**Goal:** Check each year against the expectations in `AGENTS.md` and produce a per-year summary, so that bad or inconsistent data is caught before modeling.

**Approach** (`src/validation.py`):
- `@dataclass ValidationResult`: `year: int`, `n_rows: int`, `n_columns: int` (feature columns, excluding `META_COLUMNS`), `missing_by_column: dict[str, int]`, `dtypes: dict[str, str]`, `class_counts: dict[str, int]`, `errors: list[str]`, `warnings: list[str]`, and a property `ok -> bool` (true when `errors` is empty).
- `validate_year(df_year: pd.DataFrame, year: int, expected_shape: tuple[int, int] | None = None) -> ValidationResult`. Checks:
  - **Shape:** the row and feature-column counts equal `expected_shape` if one is given. A mismatch is an **error**. If `expected_shape` is `None`, a **warning** says that the expectation is TODO.
  - **Dtypes:** the dtype of each column is recorded. A column with dtype `object` whose values are almost all numeric (e.g. numbers stored as strings, or `"?"` used for missing values) gets a **warning**.
  - **Missing values:** NaN counts per column. A column that is entirely NaN gets a warning.
  - **Class balance:** label counts. Only one class in a year gets a **warning**; for the test year this is an **error** later (Step 7 needs both classes for ROC-AUC).
  - **Empty data:** zero rows is an error.
- `check_column_consistency(df: pd.DataFrame) -> list[str]`: errors if the feature columns (names, order and broad dtype: numeric vs. non-numeric) differ between years (A8).
- `find_cross_year_duplicates(df: pd.DataFrame, train_years, test_years) -> int`: the number of test-year feature rows that are exact copies of a training-year row. It only logs the count (guard 8).
- `validate_dataset(df: pd.DataFrame, expected_shapes: dict[int, tuple[int, int]] = EXPECTED_SHAPES, strict: bool = True) -> dict[int, ValidationResult]`: runs all of the checks above, logs a compact table (one line per year), and raises `DataValidationError` (a custom exception defined in this module) if `strict` and any year has errors.
- `main.py` calls `validate_dataset` after loading.

**Files created/changed:** `src/validation.py` (new), `src/main.py`, and `src/config.py` (`EXPECTED_SHAPES` is filled in once `AGENTS.md` has the table).

**Data split / leakage notes:** Validation only **reads** the data. It changes no values and fits nothing. Statistics are computed **per year** and are only for reporting. No preprocessing choice in Step 5 may be based on test-year statistics from this step (guard 7). The duplicate check reports possible leakage through the data itself without changing the split.

**How it will be tested** (`tests/test_step3_validation.py`, with synthetic frames, plus optional real-data tests):
- A frame with the expected shape passes. One row too many or too few, or one column too many or too few, gives an error, and `validate_dataset(strict=True)` raises `DataValidationError`.
- Shape is counted **after** the first column is dropped and **excluding** `label`, `year` and `source_file`.
- Missing-value counts match a frame with known NaNs.
- Class counts match. A year with one class gets a warning.
- Two years with different column names or order make `check_column_consistency` return an error.
- A numeric column stored as strings gets a dtype warning.
- `find_cross_year_duplicates` counts a planted duplicate correctly.
- **Real data** (skipped until `AGENTS.md` has the table and `data/` exists): each year has exactly the rows and columns in the `AGENTS.md` table.

**Done when:** `python -m src.main` logs one validation line per year, fails clearly on shape or column-consistency errors, and the Step 3 tests pass. If the `AGENTS.md` table is filled in, every real year matches it.

---

## Step 4: Splitting by year into train / validation / test

**Goal:** Split the combined labeled data into train, validation and test sets by year only, and separate the features from the target, with assertions that make leakage between years impossible to miss.

**Approach** (`src/splitting.py`):
- `chronological_year_split(years: Iterable[int]) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]`: applies rule A9 to the sorted unique years. Raises `ValueError` if there are fewer than 2 years.
- `resolve_year_split(available_years: Iterable[int]) -> tuple[...]`: uses `TRAIN_YEARS`, `VAL_YEARS` and `TEST_YEARS` from `config.py` if they are set, otherwise `chronological_year_split`. Raises an error if a configured year isn't in the data.
- `assert_disjoint_years(train_years, val_years, test_years) -> None`: raises `ValueError` if any two sets overlap, or if train or test is empty (guard 1). Also logs a warning (it doesn't raise) if any test year is **earlier** than a training year.
- `@dataclass DataSplit`: `train`, `val` and `test` (DataFrames, where `val` may be empty) and `train_years`, `val_years`, `test_years`.
- `split_by_year(df: pd.DataFrame, train_years, val_years, test_years) -> DataSplit`: calls `assert_disjoint_years`, filters on `YEAR_COLUMN` with `isin` (**no shuffling, no random sampling**), then checks guard 2: each subset contains only its own years, and `len(train) + len(val) + len(test) == len(df)`. Rows from years not in any split raise an error, so no data is silently dropped.
- `split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]`: `X` is every column except `META_COLUMNS`, and `y` is `label` mapped to `1` for `POSITIVE_LABEL` and `0` otherwise. Asserts that no meta column is in `X` (guard 6).
- `main.py` resolves the split, logs the years and row counts of each part, and builds `X_train, y_train, X_val, y_val, X_test, y_test`.

**Files created/changed:** `src/splitting.py` (new), `src/main.py`, `src/config.py` (the year constants, once known).

**Data split / leakage notes:** This step **is** the leakage boundary. The split depends only on the `year` column from the file names. `train_test_split` and every other random splitter are banned (guard 5). The guards are assertions in the code, not only comments, so a wrong config fails immediately.

**How it will be tested** (`tests/test_step4_split.py`):
- With years {2015, …, 2019}, `chronological_year_split` gives train = 2015–2017, val = 2018, test = 2019. With 2 years, val is empty. With 1 year, it raises `ValueError`.
- `assert_disjoint_years` raises when a year is in both train and test, in both train and val, or in both val and test, and when train or test is empty.
- `split_by_year`: every row in `train` has a train year, and likewise for `val` and `test`. The sizes add up to the total. A year that isn't in any split raises an error. The row order inside each year is preserved (no shuffle).
- Running `split_by_year` twice gives identical results (it's deterministic).
- `split_features_target`: `X` has no `label`, `year` or `source_file` column. `y` is 0/1, with 1 exactly for `POSITIVE_LABEL`. `len(X) == len(y)`.
- No test-year row appears in `train` (checked by `year` and by index).
- (Static check) `src/` doesn't use `train_test_split` or `shuffle=True`. This can be a `grep`-style test over the source files.

**Done when:** The split is resolved from config or rule A9, logged, and checked by the assertions. All the leakage assertions are in the code and covered by tests, and the Step 4 tests pass.

---

## Step 5: Preprocessing fitted only on the training years

**Goal:** Build one reusable preprocessing transformer (imputation, scaling, encoding) that is fitted on the training years only and then applied unchanged to the validation and test years.

**Approach** (`src/preprocessing.py`):
- `get_feature_types(X_train: pd.DataFrame) -> tuple[list[str], list[str]]`: numeric and categorical column names, decided from the **training** frame's dtypes only.
- `build_preprocessor(numeric_cols: list[str], categorical_cols: list[str]) -> ColumnTransformer`:
  - numeric: `SimpleImputer(strategy="median")` → `StandardScaler()`
  - categorical: `SimpleImputer(strategy="most_frequent")` → `OneHotEncoder(handle_unknown="ignore")` (so a category that only appears in the test year doesn't crash and doesn't leak)
  - `remainder="drop"`, so an unexpected column can never slip through.
- `drop_unusable_columns(X_train: pd.DataFrame, max_missing_fraction: float = 0.5) -> list[str]`: the columns to drop (entirely or mostly missing, or constant), **decided on the training data only** and then applied to all splits (guard 4). The 0.5 threshold is **Assumption A12**.
- The preprocessor is **not** fitted on its own in `main.py`. It becomes the first stage of each model's `Pipeline` in Step 6, so `pipeline.fit(X_train, y_train)` fits it on the training data only and `pipeline.predict(X_test)` only transforms. For debugging, `fit_preprocessor(preprocessor, X_train) -> ColumnTransformer` is provided. It only takes training data.

**Files created/changed:** `src/preprocessing.py` (new), and `src/main.py` (the column drop is applied to all splits).

**Data split / leakage notes:** Every statistic (medians, means and standard deviations, most frequent categories, the set of one-hot categories, which columns to drop) comes from the training years only (guards 3 and 4). There is no `fit` or `fit_transform` call on `X_val`, `X_test` or the combined data. With `handle_unknown="ignore"`, categories that only appear in later years become all-zero vectors and don't add columns.

**How it will be tested** (`tests/test_step5_preprocessing.py`):
- **Fit on train only, numeric:** fit on a train frame where a column has median 1 and mean 0 / std 1, then transform a test frame with very different values. The learned `SimpleImputer.statistics_` and `StandardScaler.mean_`/`scale_` equal the training-only values (computed by hand), **not** the train + test values.
- A NaN in the test frame is filled with the **training** median.
- **Encoding:** a category seen only in the test frame doesn't raise an error and gives an all-zero one-hot block. The number of output columns is the same for train and test.
- `get_feature_types` and `drop_unusable_columns` give the same result whatever is in the test frame (e.g. adding NaNs to the test frame doesn't change which columns are dropped).
- The output has no NaNs, and its column count is the same for train, val and test.
- Fitting is deterministic: two fits on the same data give identical outputs.

**Done when:** The preprocessor transforms all three splits without errors, every fitted statistic matches the training-only values, and the Step 5 tests pass.

---

## Step 6: Model training (baseline + stronger model, fixed seed)

**Goal:** Train a trivial baseline and at least one stronger model inside leak-free pipelines, choose the best model on the validation year(s), and save the final model.

**Approach** (`src/models.py`):
- `get_candidate_models(random_state: int = RANDOM_STATE) -> dict[str, BaseEstimator]`:
  - `"baseline"`: `DummyClassifier(strategy="most_frequent")`. This is the floor any real model must beat.
  - `"logistic_regression"`: `LogisticRegression(max_iter=1000, class_weight="balanced", random_state=random_state)`.
  - `"random_forest"`: `RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=random_state, n_jobs=-1)`.
  - (Optional) `"hist_gradient_boosting"`: `HistGradientBoostingClassifier(random_state=random_state)`.
- `build_pipeline(preprocessor: ColumnTransformer, model: BaseEstimator) -> Pipeline`: `Pipeline([("preprocess", clone(preprocessor)), ("model", model)])`. Each candidate gets its own clone, so nothing fitted is shared between candidates.
- `train_model(pipeline: Pipeline, X_train: pd.DataFrame, y_train: pd.Series) -> Pipeline`: fits it and returns it.
- `score_on_validation(pipeline, X_val, y_val) -> dict[str, float]`: uses `compute_metrics` from `evaluation.py` (written in this step, so that Steps 6 and 7 use the same metric code).
- `select_best_model(results: dict[str, dict[str, float]], metric: str = PRIMARY_METRIC) -> str`: the name with the highest validation score. Ties go to the simpler model (the order in `get_candidate_models`).
- `refit_final_model(name, preprocessor, X_train_val, y_train_val) -> Pipeline`: refits the chosen model on **train + validation** years (**Assumption A13**). The test year is still not used.
- `save_model(pipeline: Pipeline, path: Path = RESULTS_DIR / "model.joblib") -> None`.
- If the validation set is empty (only 2 years), selection uses `TimeSeriesSplit`-style folds over the training **years** in chronological order (train on earlier years, score on the next). It never shuffles. If there is only one training year, the stronger model is chosen by default and a warning is logged.
- Hyperparameter tuning is optional and small (e.g. `C` for logistic regression, `max_depth` for the forest). If it's done, it uses `GridSearchCV(..., cv=PredefinedSplit(...))` with the validation year as the only fold, never random CV.
- `main.py` trains every candidate, logs a validation table (model × metrics), selects and refits the best model, and saves it.

**Files created/changed:** `src/models.py` (new), `src/evaluation.py` (new: `compute_metrics` only), `src/main.py`, `src/config.py` (`PRIMARY_METRIC`).

**Data split / leakage notes:** Each pipeline is fitted with training rows only (or train + validation for the final refit), so the preprocessing is refitted together with the model and never sees the test year (guard 3). The model is chosen on validation only, and test metrics are **not** computed in this step (guard 7). Every randomized estimator gets `random_state=RANDOM_STATE`.

**How it will be tested** (`tests/test_step6_models.py`, on a small synthetic dataset spread over 3–4 years with a learnable signal):
- `get_candidate_models` includes a `DummyClassifier` baseline and at least one non-dummy model. Every estimator that has a `random_state` parameter has it set to 42.
- Training the same pipeline twice gives identical predictions (reproducible).
- After `train_model`, the fitted preprocessor's statistics equal the training-only statistics. A spy or mock (e.g. wrapping `fit`) shows that no test-year rows were passed to any `fit` call.
- On data with a clear signal, the stronger model beats the baseline on the validation primary metric.
- `select_best_model` picks the highest score and handles ties as specified.
- `refit_final_model` is fitted on train + val rows only (the row count is checked), and never on test rows.
- `save_model` writes a file that can be loaded with `joblib.load` and gives the same predictions.

**Done when:** At least two models (baseline + stronger) are trained with a fixed seed, the validation results are logged, one model is chosen by the primary metric on validation, the final model is saved, and the Step 6 tests pass.

---

## Step 7: Evaluation on the held-out test year(s) and results report

**Goal:** Evaluate the frozen final model, and the baseline for comparison, exactly once on the test year(s), and write the metrics and a readable report.

**Approach** (`src/evaluation.py`):
- `compute_metrics(y_true: pd.Series, y_pred: np.ndarray, y_score: np.ndarray | None = None) -> dict[str, float]`: accuracy, precision / recall / F1 for the positive class (`zero_division=0`), macro-F1 and ROC-AUC (only when `y_score` is given and both classes are in `y_true`; otherwise `NaN` with a warning) (A10).
- `confusion(y_true, y_pred) -> pd.DataFrame`: a confusion matrix labeled with class names.
- `evaluate_on_test(pipeline: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> dict[str, float]`: calls `predict` and `predict_proba` only (no fitting).
- `evaluate_per_year(pipeline, test_df: pd.DataFrame) -> dict[int, dict[str, float]]`: metrics for each test year when there's more than one.
- `write_results(results: dict, path: Path = RESULTS_DIR / "metrics.json") -> None` and `write_report(results: dict, path: Path = RESULTS_DIR / "evaluation_report.md") -> None`. The report contains the years in each split, the row counts and class balance per split, the validation table from Step 6, the chosen model, the test metrics for the chosen model **and** the baseline, the confusion matrix, `RANDOM_STATE`, and a short note on limitations (e.g. a single test year).
- `main.py` finishes by evaluating the saved final model and the baseline on the test split, writing both files and logging a one-line summary. `RESULTS_DIR` is created with `mkdir(parents=True, exist_ok=True)`.

**Files created/changed:** `src/evaluation.py` (completed), `src/main.py`, and the runtime outputs `results/metrics.json`, `results/evaluation_report.md` and `results/model.joblib` (not committed).

**Data split / leakage notes:** This is the **only** step that uses test-year rows, and only through `predict` / `predict_proba` on an already-fitted pipeline. Test metrics are reported but never used to change the model, the features or the hyperparameters (guard 7). If the model is changed after seeing these results, that must be recorded in the process reflection as a threat to validity.

**How it will be tested** (`tests/test_step7_evaluation.py`):
- `compute_metrics` matches a hand calculation on a tiny example (e.g. `y_true = [1, 0, 1, 1, 0]`, `y_pred = [1, 0, 0, 1, 1]` → accuracy 0.6, precision 2/3, recall 2/3, F1 2/3), and matches the matching `sklearn.metrics` functions.
- ROC-AUC is computed from scores or probabilities, not hard predictions. When `y_true` has only one class, it is `NaN` (with a warning), not a crash.
- The confusion-matrix counts are correct, and the rows and columns are labeled.
- `evaluate_on_test` doesn't fit anything: a pipeline whose `fit` is mocked to raise an error can still be evaluated.
- The metrics are computed on the **test** split: using a frame that mixes in training years gives a different result, and `main` passes only test-year rows. For example, check that the years in `metrics.json` equal `TEST_YEARS`.
- `write_results` and `write_report` create the files. The JSON has the metric names from A10 for both the chosen model and the baseline. The report names the train, val and test years, and they don't overlap.
- (Integration, `tests/test_pipeline_end_to_end.py`) `main()` on a synthetic `tmp_path` data folder (with `DATA_DIR` and `RESULTS_DIR` monkeypatched) runs from start to finish and writes all three output files.

**Done when:** `python -m src.main` runs Steps 1–7 from start to finish, the test-year metrics for the chosen model and the baseline are in `results/metrics.json` and `results/evaluation_report.md`, and the Step 7 tests (and the end-to-end test) pass.

---

## Workflow: build → review → test → decide → fix

Each cycle follows `README.md`:

1. **Build:** a fresh `builder` session does the step(s) in this plan and commits.
2. **Review:** `git diff <commit before the step> HEAD > reviews/stepN.diff`, then a fresh `reviewer` session writes `reviews/stepN_review.md` (it reads only `AGENTS.md`, `PLAN.md` and the diff, so everything the reviewer needs to judge must be in this plan).
3. **Test:** a fresh `tester` session writes `tests/test_stepN_*.py` from `ASSIGNMENT.md`, `AGENTS.md` and `PLAN.md` (it reads `src/` only for signatures, so the **function names and signatures in this plan are a contract**), runs them, and saves `tests/output/stepN_test_output.txt`.
4. **Decide:** the project lead records accepted or rejected, with a reason, for every review finding and every failing test in the Decision log of `reviews/stepN_review.md`.
5. **Fix:** a `builder` session gets only the accepted items, fixes them and commits. The builder never edits `tests/`.
6. **Re-test:** save to `tests/output/stepN_rerun_test_output.txt`. Repeat steps 5–6 until the tests pass or the remaining failures are logged as rejected.

If a signature has to change during building, the Builder notes this in the commit message and the project lead updates this plan **before** the tester session, so the plan and the code stay in sync.

### Grouping steps into cycles

| Cycle | Steps | Why grouped / not grouped | File names (N) |
|-------|-------|---------------------------|----------------|
| A | 1 + 2 | Both small, and both about reading files. Labels can't be tested end to end without loading. | `step1_2.diff`, `step1_2_review.md`, `step1_2_test_output.txt` |
| B | 3 | Separate: validation depends on the `AGENTS.md` table and has its own failure modes. | `step3` |
| C | 4 + 5 | Together they form the leakage boundary (year split + train-only fitting). Reviewing them in one diff makes it easier to check the guards end to end. | `step4_5` |
| D | 6 | Separate: model choice and seeds need a focused review. | `step6` |
| E | 7 | Separate: metric correctness and the end-to-end run. | `step7` |

The `stepA_B` naming for grouped cycles is a proposal (**Assumption A14**). The tests keep one file per step (`tests/test_step1_loading.py`, `tests/test_step2_labels.py`, and so on), even when the steps are grouped. Steps 4 and 5 may instead be done as separate cycles if the Step 4 diff turns out to be large.

---

## Open questions

These must be answered (preferably in `AGENTS.md`) before or during the step named. Each answer replaces the matching assumption.

1. **Data location and format (Step 1, A3):** Is the path `data/`? Are the files CSV, with a header row? Are they in subfolders? Is the data committed or gitignored? What is the source, and what does one row represent?
2. **Years (Steps 3–4, A9):** Which years exist? Which are train, validation and test? Is a validation year wanted at all, or should model selection use time-ordered folds within the training years?
3. **Expected rows and columns per year (Step 3):** The `AGENTS.md` table is TODO. Is the column count before or after dropping the ID column? (This plan assumes **after**, as the `AGENTS.md` table header says.)
4. **File-name pattern (Step 2, A4):** What is the exact pattern? Is `<year>_<label>.csv` correct, or is it e.g. `<label>_<year>`, or does it have extra parts? Is the label case-sensitive?
5. **Label values (Steps 2, 6, A5, A6):** What is the full list of valid labels? Which one is the positive class? Is the task binary or multiclass? Does each file hold exactly one class, or can a file hold rows of several classes (in which case the label would also be inside the file)?
6. **Metrics (Steps 6–7, A10):** Which metrics does the assignment require, and which is primary? If the task is multiclass, which averaging (macro or weighted)?
7. **First column (Step 1, A7):** Is it always the first column in every year's file, and does it have a consistent name? Could any other column also be an ID or a row number that should be dropped?
8. **Column consistency across years (Step 3, A8):** If the columns differ between years (added, removed or renamed), should we use only the shared columns, or fail?
9. **Name clashes (Step 2):** Can a data file already contain a column called `label`, `year` or `source_file`? If yes, what should be renamed?
10. **Cross-year duplicates (Step 3, guard 8):** If test-year rows are exact copies of training rows, should they be removed, or only reported?
11. **Final refit (Step 6, A13):** Should the final model be refitted on train + validation, or trained on the training years only?
12. **Missing-column threshold (Step 5, A12):** Is dropping columns that are more than 50 % missing (decided on train) acceptable?
13. **Environment (A1, A2):** Which Python version? Is `python -m src.main` the confirmed entry point? Are there any required or banned libraries (e.g. only scikit-learn)?
14. **Outputs (Step 7, A11):** Is `results/` the right place for outputs, and should it be added to `.gitignore`? (This needs approval, because this task may only edit `PLAN.md`.) Is a specific report format required by `ASSIGNMENT.md`? (`ASSIGNMENT.md` doesn't exist in the repository yet.)
15. **Cycle file naming (A14):** Is `stepA_B` acceptable for the diff, review and test-output files of grouped cycles?
