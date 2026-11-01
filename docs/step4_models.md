# Step 4: Models (Apply Machine Learning Classifiers)

All numbers below come from real runs on the 16 CSV files in `input_data/` (2026-11-01, Python 3.12.10, pandas 3.0.5, numpy 2.5.1, scikit-learn 1.9.1, 12 logical CPU cores):

- `python -m src.main --skip-drift` (Steps 1, 3 and 4) was run three times. It wrote `results/step4_training_summary.csv`. The fit times varied by about 1 s between runs (see "Training"). Everything else was identical.
- The facts in "What the fitted models look like" come from a one-off check script (not part of `src/`). It called the Step 3 and Step 4 functions (`split_by_year`, `build_model_inputs`, `get_classifiers(include_dummy=True)`, `train_classifiers`) on the training years **only**. It never used the test years.

Code: `src/models.py` (new) and `run_training` in `src/main.py`. Evaluation on the test years (2017–2021) is **not** part of this step. It belongs to Steps 5–6.

## Classifiers chosen and why

Two real scikit-learn classifiers are used, as `PLAN.md` specifies. They are deliberately different in kind, so that Steps 5–7 can show whether drift hurts a linear model and a non-linear model in different ways.

| Name (key) | Estimator | Why it was chosen |
|------------|-----------|-------------------|
| `logistic_regression` | `sklearn.linear_model.LogisticRegression` | A fast, **linear**, interpretable baseline: one weight per API call. It is sensitive to feature scale, so it benefits from the Step 3 `StandardScaler`. It is cheap to retrain, which matters for Step 7 (periodic retraining). |
| `random_forest` | `sklearn.ensemble.RandomForestClassifier` | A **non-linear** ensemble of decision trees. It captures interactions between API calls, handles sparse, heavy-tailed counts well (93.6% of training entries are 0, see Step 3), and does not need scaling. It usually does well on tabular count data like this. |
| `dummy` (optional, off by default) | `sklearn.dummy.DummyClassifier(strategy="most_frequent")` | Only a reference floor, returned when `get_classifiers(include_dummy=True)`. It is **not** one of the two classifiers and is not trained by `main`. |

## Hyperparameters

The hyperparameters are **fixed, with no tuning**. There is no validation year, so the test years cannot influence any hyperparameter. Every estimator that uses randomness has `random_state=42` (`config.RANDOM_STATE`).

**Logistic Regression**

| Parameter | Value | Note |
|-----------|-------|------|
| `solver` | `lbfgs` | default |
| regularization | L2, `C=1.0` | default |
| `max_iter` | **1000** | set (default 100). Converged after **173** iterations, with no `ConvergenceWarning` |
| `tol` | 1e-4 | default |
| `class_weight` | **`"balanced"`** | set; see below |
| `fit_intercept` | `True` | default |
| `random_state` | **42** | set (lbfgs is deterministic; kept for consistency) |

**Random Forest**

| Parameter | Value | Note |
|-----------|-------|------|
| `n_estimators` | **100** | set (same as the default) |
| `criterion` | `gini` | default |
| `max_depth` | `None` (trees grown fully) | default |
| `max_features` | `"sqrt"` (≈ 43 of 1,848 features per split) | default |
| `min_samples_split` / `min_samples_leaf` | 2 / 1 | default |
| `bootstrap` | `True` | default |
| `class_weight` | **`"balanced"`** | set; see below |
| `n_jobs` | **-1** (all cores) | set, for speed only. It does not change the result |
| `random_state` | **42** | set |

`class_weight="balanced"` has **no effect** on the default split, because every training year is exactly 50/50 (27,000 benign and 27,000 malware). It is kept so that the models stay correct if a Step 7 training window is ever imbalanced (`PLAN.md`, R18 rejected).

## How the models are trained

1. **Inputs.** Step 3 builds `X_train` (54,000 × 1,848, `float32`) and `y_train` (54,000 labels, 0 = benign, 1 = malware) **once**, from the training years 2014, 2015 and 2016, with `build_model_inputs`. `main` re-checks that the training and test years are disjoint (`assert_disjoint_years`, guard 1) before training.
2. **One pipeline per classifier.** `train_classifiers` wraps each classifier in `make_pipeline(clf)`, which gives `Pipeline([("scaler", StandardScaler()), ("model", clone(clf))])`. Every classifier therefore gets its **own new scaler** and a **clone**, so the estimators returned by `get_classifiers` stay unfitted and no state is shared.
3. **Fit on training rows only.** `pipeline.fit(X_train, y_train)` first fits the scaler on 2014–2016 (means and standard deviations), then trains the model on the scaled training rows. The test rows are never passed to `fit` (guard 3). The check `scaler_n_samples_seen == 54000` in the summary confirms this.
4. **Keep in memory.** `run_training` returns the fitted pipelines as `{"logistic_regression": ..., "random_forest": ...}`. `main` keeps them for Steps 5–6. No model files are saved.

## Training results

`results/step4_training_summary.csv` (last run):

| classifier | estimator | train years | rows | features | scaler rows seen | fit time (s) | iterations / max_iter |
|------------|-----------|-------------|-----:|---------:|-----------------:|-------------:|----------------------:|
| logistic_regression | LogisticRegression | 2014-2016 | 54,000 | 1,848 | 54,000 | 7.44 | 173 / 1000 |
| random_forest | RandomForestClassifier | 2014-2016 | 54,000 | 1,848 | 54,000 | 5.92 | – |

- **Fit time** over the three runs: Logistic Regression 6.8 s, 6.5 s and 7.4 s; Random Forest 5.4 s, 5.5 s and 5.9 s. That includes fitting the scaler (about 2 s, see Step 3). Training both models takes **about 13 s**, so retraining them several times in Step 7 is affordable without fewer trees or subsampling.
- **Logistic Regression converged** (173 of 1,000 iterations, no `ConvergenceWarning` when run with `python -W always`).
- The whole `python -m src.main --skip-drift` run (loading 16 CSVs + Steps 3–4) took about 46 s.

## What the fitted models look like (training years only)

From the one-off check script (training data only):

| Check | Logistic Regression | Random Forest | Dummy (reference) |
|-------|--------------------:|--------------:|------------------:|
| Accuracy on the **training** rows (2014–2016) | 0.9826 | 0.9969 | 0.5000 |
| Identical predictions when trained a second time | yes | yes | yes |

- **These are training-set accuracies**, given only as a sanity check that both models learned the training data and beat the 0.5 floor. They are **not** a measure of performance on new data. The Random Forest's fully grown trees almost memorize the training set. Test-year accuracy (the real measure, with drift) is computed in Steps 5–6.
- **Logistic Regression** has **1,093 non-zero weights of 1,848**. The other 755 are exactly the features that are all-zero in 2014–2016 (Step 3). After scaling they are 0 in every training row, so lbfgs leaves their weights at 0. The largest absolute weight is 24.2.
- **Random Forest:** tree depth ranges from 39 to 76 (median 56), and the median tree has 2,452 leaves. **912** features have non-zero importance. None of the 755 all-zero features can be used, because a tree cannot split on a constant.
- So, as noted in Step 3, API calls that first appear after 2016 are **invisible** to both static models. Step 7 tests whether retraining on newer years recovers them.

## Leakage notes

- `fit` is called only with the 2014–2016 rows (`X_train`, `y_train`). The scaler of each pipeline has seen exactly 54,000 rows.
- No hyperparameter was chosen from test data: all values are fixed in `get_classifiers`.
- No random split or shuffle is used. The only randomness is the Random Forest's bootstrap and feature sampling, seeded with `random_state=42`. Training twice gives identical predictions.
- The Step 2 drift results are not used (guard 7). All 1,848 features go into both models.

## Fixes after review

`reviews/step4_review.md` accepted comments 1, 2 and 3 (comment 4 was rejected and not applied). Each fix is in its own commit. No function signature changed, and the columns of `step4_training_summary.csv` are unchanged.

| # | Fix |
|---|-----|
| 1 | After each fit, `run_training` compares Logistic Regression's `n_iter` with `max_iter`. It logs a **WARNING** if `n_iter >= max_iter` (lbfgs stopped before converging) and an INFO line otherwise. This makes non-convergence visible in Step 7, where the model is retrained on other windows. The decision log also mentioned a `converged` CSV column. It was **not** added, because `tests/test_step4_models.py` checks the exact column list. The `n_iter`/`max_iter` columns already hold the same information. |
| 2 | `main` now runs the guard-1 check (`assert_disjoint_years`) on the `year` values **actually present** in `train_df` and `test_df`, not on the two config constants. It also passes the train years derived from `train_df` to `run_training`, so the `train_years` entry in the CSV always describes the rows in `X_train`. |
| 3 | `train_classifiers` times each fit **once** and attaches it to the pipeline as `fit_seconds_` (constant `FIT_SECONDS_ATTR` in `src/models.py`). `run_training` calls `train_classifiers` once with all classifiers and writes that value to `fit_seconds`, so the log and the CSV report the same number. |

Re-run after the fixes (`python -m src.main --skip-drift`, 2026-11-01):

- The log shows `Step 4: logistic_regression converged (n_iter=173 < max_iter=1000)`, and there was no warning.
- The guard-1 check on the data passed: train years 2014–2016 and test years 2017–2021 do not overlap.
- `results/step4_training_summary.csv`: Logistic Regression 7.42 s, Random Forest 5.47 s. The log lines from `train_classifiers` show the same times, rounded (7.4 s and 5.5 s). Every other value (rows, features, scaler rows seen, 173/1000 iterations) is unchanged.
- `python -m pytest tests/ -q`: **213 passed, 2 skipped**. The 2 skipped tests are waiting for `src/evaluation.py` and `src/sustainable.py`, which belong to later steps.

## Files

- `src/models.py` (new): `get_classifiers(random_state=42, include_dummy=False)`, `train_classifiers(classifiers, X_train, y_train)`, the name constants `LOGISTIC_REGRESSION`, `RANDOM_FOREST` and `DUMMY`, and `FIT_SECONDS_ATTR` (added after review).
- `src/main.py`: Step 4 block in `main`, and the new `run_training(X_train, y_train, results_dir, train_years)`.
- `results/step4_training_summary.csv` (runtime output, gitignored).
- `PLAN.md`: a "Step 4 additions" note (additive; no signature changed).
