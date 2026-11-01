# Step 3: Preprocessing (Preprocess Data for Model Training)

All numbers below come from real runs on the 16 CSV files in `input_data/` (2026-11-01, Python 3.12.10, pandas 3.0.5, numpy 2.5.1, scikit-learn 1.9.1):

- `python -m src.main --skip-drift` (Steps 1 and 3; 27.6 s in total, of which Step 3 took about 1.3 s) wrote `results/step3_split_summary.csv`.
- `python -m src.main` (Steps 1–3, 145.6 s in total, of which Step 2 took 113.5 s) gave the same Step 3 output.
- The scaler statistics in "Scaling method" come from a one-off check script (not part of `src/`) that called the Step 3 functions (`split_by_year`, `split_features_target`, `make_pipeline`) and fitted the pipeline with a placeholder `DummyClassifier` on the training years. The real classifiers are trained in Step 4.

Code: `src/preprocessing.py` (new) and `run_preprocessing` in `src/main.py`.

## The train/test split (time-based, by year)

The data is split **by year only**, using the `year` column that Step 1 took from the file names. There is no random split, no shuffle and no sampling: `split_by_year` filters rows with `df["year"].isin(...)` and keeps the original row order and index.

- **Training years: 2014, 2015, 2016**
- **Test years: 2017, 2018, 2019, 2020, 2021**, each evaluated **separately** in Steps 5–7 (and pooled for the overall score in Step 5).

This is the default split from `AGENTS.md` and `PLAN.md`; it was not changed. Training on the oldest years and testing on later ones simulates deployment: the model is built once and then meets newer apps, so the drift measured in Step 2 shows up as a change in test performance.

Result (`results/step3_split_summary.csv`):

| split | level | years | rows | benign (0) | malware (1) | features |
|-------|-------|-------|-----:|-----------:|------------:|---------:|
| train | total | 2014-2016 | 54,000 | 27,000 | 27,000 | 1,848 |
| train | year | 2014 | 18,000 | 9,000 | 9,000 | 1,848 |
| train | year | 2015 | 18,000 | 9,000 | 9,000 | 1,848 |
| train | year | 2016 | 18,000 | 9,000 | 9,000 | 1,848 |
| test | total | 2017-2021 | 45,000 | 22,500 | 22,500 | 1,848 |
| test | year | 2017 | 18,000 | 9,000 | 9,000 | 1,848 |
| test | year | 2018 | 18,000 | 9,000 | 9,000 | 1,848 |
| test | year | 2019 | 3,000 | 1,500 | 1,500 | 1,848 |
| test | year | 2020 | 3,000 | 1,500 | 1,500 | 1,848 |
| test | year | 2021 | 3,000 | 1,500 | 1,500 | 1,848 |

- Train + test = 99,000 rows, i.e. every row of the dataset is used exactly once. Train is 54.5% of the rows and test 45.5%.
- Both parts, and every year in them, are exactly **class-balanced** (malware share 0.500).
- After separating features and target (`split_features_target`): `X_train` is **54,000 × 1,848** and `X_test` is **45,000 × 1,848**, both `float32` (399 MB and 333 MB); `y_train` has 54,000 labels and `y_test` 45,000.
- The test set is weighted toward 2017–2018 (36,000 of 45,000 rows), so pooled test scores mostly reflect those two years. That is why Steps 5–7 also report each test year on its own.

## Features and target

- `X` = the **1,848 API-call count columns** returned by `get_feature_columns`, in file order, cast from `int32` to **`float32`** (half the memory of `float64`; `StandardScaler` keeps `float32`, and the scaled training matrix was checked to be `float32`).
- `y` = the `label` column: **0 = benign (goodware), 1 = malware** (the positive class). `split_features_target` raises `ValueError` if `y` has any other value.
- `label`, `year`, `source_file` and `apkname` are **never** in `X` (`apkname` was dropped in Step 1; the other three are metadata). `split_features_target` checks this and raises `ValueError` otherwise.
- **All 1,848 features are kept.** No feature is dropped or selected. In particular the Step 2 drift results are not used here (guard 7). Every feature is a non-negative integer count with no missing values, so there is no imputation and no encoding (PLAN.md R17).

## Scaling method

**`sklearn.preprocessing.StandardScaler`** (default settings: `with_mean=True`, `with_std=True`): each feature *j* is transformed to *z = (x − mean_j) / std_j*, where `mean_j` and `std_j` (population std, ddof = 0) are learned **from the training years only**. This puts all 1,848 counts on a comparable scale, which matters for the scale-sensitive model in Step 4 (Logistic Regression with L2 regularization); Random Forest is not affected by it but uses the same pipeline for consistency.

The scaler is **not** a separate preprocessing pass over the data. `make_pipeline(model)` returns

```python
Pipeline([("scaler", StandardScaler()), ("model", clone(model))])
```

with a **new, unfitted scaler and a clone of the model** on every call, so no two models share a scaler. In Step 4, `pipeline.fit(X_train, y_train)` fits the scaler on 2014–2016 and then trains the model on the scaled training rows. In Steps 5–6, `pipeline.predict(X_test)` only applies the stored training means and standard deviations to the test rows.

What the fitted training-only scaler looks like on the real data (one-off check described above):

| Quantity | Value |
|----------|-------|
| `n_samples_seen_` (rows used to fit the scaler) | **54,000** (= the training rows only) |
| `n_features_in_` | 1,848 |
| Features with zero variance in 2014–2016 | **755** (all of them are all-zero in the training years) |
| Share of zero entries in `X_train` | 93.6% |
| `mean_` (over all features) | 0 to 2,679.3; median 0.00026 |
| `scale_` (non-constant features) | 0.0043 to 2,874.0; median 0.163 |
| Scaled training columns (non-constant features) | mean within ±5.2e-8 of 0, std 0.99999976 to 1.0000002 |
| Time to fit the scaler on 54,000 × 1,848 | 2.0 s |

Two properties of this data are worth knowing for Steps 4–7:

1. **Zero-variance features.** For the 755 features that are all zero in 2014–2016, `StandardScaler` sets the scale to 1 (it never divides by zero), so they are 0 in training and carry their **raw count** in a test year. Some of these API calls do appear in later years. Number of features that are all-zero in training but non-zero in at least one app of the test year: **2017: 12, 2018: 52, 2019: 47, 2020: 36, 2021: 71**. A model trained on 2014–2016 learned nothing about them (Logistic Regression gives them weight 0 and Random Forest never splits on them), so they cannot affect predictions, but they are a direct sign of drift: new API calls the static model cannot use. They are kept, because dropping them would be a feature decision based on test data and because retrained models in Step 7 can use them.
2. **Heavy tails and drift after scaling.** The counts are sparse and heavy-tailed, so some scaled values are large: the maximum *z* is 232 in the training data and up to 7,901 in 2017. In the test years the scaled data moves away from the training distribution as the years go on, which matches the Step 2 drift analysis:

| Test year | mean \|z\| over all values | mean *z* over non-constant features | share of values with \|z\| > 10 |
|-----------|---------------------------:|------------------------------------:|--------------------------------:|
| train (2014–2016) | 0.147 | 0 (by construction) | – |
| 2017 | 0.159 | 0.026 | 0.09% |
| 2018 | 0.193 | 0.074 | 0.16% |
| 2019 | 0.245 | 0.149 | 0.27% |
| 2020 | 0.309 | 0.263 | 0.37% |
| 2021 | 0.455 | 0.542 | 0.59% |

These figures only describe the data. They were not used to change the preprocessing (which would leak test-year information), and the scaler stays as planned.

## How leakage between years is prevented

| Guard (PLAN.md) | Where in the code | What it does |
|-----------------|-------------------|--------------|
| 1. Disjoint years | `assert_disjoint_years`, called inside `split_by_year` **and** again in `run_preprocessing` (`src/main.py`) | `ValueError` if a year is in both the train and test sets or if either set is empty |
| 2. Rows checked, not only year lists | `split_by_year` | after filtering, checks that the `year` column of each part holds only that part's years, that the two parts share no index label, and that every requested year has rows |
| 3. Scaler fitted on training years only | `make_pipeline` | the scaler exists only inside a `Pipeline`; nothing in `src/` calls `fit`/`fit_transform` on test rows or on the combined data. Verified on the real data: `n_samples_seen_ = 54,000`, and the training-only means differ from the train + test means for 1,196 features, so fitting on all rows would have leaked test-year statistics |
| 4. No random split or shuffle | whole of `src/` | the split is a filter on `year`; `src/` has no `train_test_split`, `KFold(shuffle=True)` or `shuffle=True` |
| 5. Metadata is never a feature | `get_feature_columns` (exclusion) and `split_features_target` (double check) | `get_feature_columns` leaves out `label`, `year` and `source_file` (`apkname` is dropped in Step 1); `split_features_target` re-checks this and also raises `ValueError` if any feature column is not numeric |

The checks raise `ValueError` explicitly rather than using `assert`, so they also run under `python -O`. The year itself comes only from the file name (Step 1), and the drift results of Step 2 are not used here (guard 7).

## How to run

```bash
python -m src.main               # Steps 1-3 (includes the Step 2 drift analysis, about 2 min)
python -m src.main --skip-drift  # Steps 1 and 3 only (Step 2 is reporting-only)
```

`--skip-drift` is new in this step and is recorded in PLAN.md ("Step 3 additions"), together with the helpers `run_preprocessing`, `format_years` and `summarize_split`.

## Fixes after review

The accepted comments of `reviews/step3_review.md` (1, 2, 3 and 5) were fixed, one commit each. Comment 4 was rejected and not applied. The split, the shapes and every number above are unchanged.

| Comment | Fix |
|---------|-----|
| 1 (memory) | `run_preprocessing` no longer casts `X`/`y` to `float32` just to log their shapes and then discards them; it logs rows, feature count and malware share from the split frames. The new `build_model_inputs(train_df, test_df)` builds `X_train, y_train, X_test, y_test` **once**, and `main` keeps them for Step 4. `split_by_year` no longer makes an extra `.copy()` after boolean indexing (which already returns new frames). `run_preprocessing` still returns `(train_df, test_df)`. |
| 2 (guard 5 could never fail) | The comment now says the metadata/`apkname` exclusion is done by `get_feature_columns` and the check in `split_features_target` is only a double check. A check that can fail was added: every feature column must have a numeric dtype, otherwise `ValueError` names the columns. |
| 3 (same columns, same order) | New `assert_same_columns(X_train, X_test)` raises `ValueError` (with the column counts and the first differing position) if the names or order differ. `build_model_inputs` calls it, so it runs on the real split in `main`. |
| 5 (non-unique index) | `split_by_year` raises `ValueError("df index must be unique ...")` before the shared-index check, so duplicate index labels are no longer reported as shared train/test rows. |

`PLAN.md` ("Step 3 additions") was updated in its own commit to record the new helpers and checks.

Re-run after the fixes (2026-11-01):

- `python -m src.main --skip-drift` finished without errors in about 28 s and wrote the same `results/step3_split_summary.csv` as above. The log shows `Step 3: train 54000 rows x 1848 features, malware share 0.500; test 45000 rows x 1848 features, malware share 0.500` and `Model inputs: X_train (54000, 1848) (float32), y_train (54000,); X_test (45000, 1848) (float32), y_test (45000,)`, so the column check passed on the real data.
- `python -m pytest tests/ -q`: **190 passed, 3 skipped** (the 3 skips are Step 2 static checks for `src/models.py`, `src/evaluation.py` and `src/sustainable.py`, which do not exist yet). All 34 Step 3 tests pass.
