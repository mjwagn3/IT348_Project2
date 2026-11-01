# Step 4 Review: Apply Machine Learning Classifiers

- Reviewer transcript: transcripts/24_2026-11-01_reviewer_step4.md
- What was reviewed: the diff from step4-start to commit 4464889 (`.harness/diffs/step4_diff.patch`: `src/models.py` (new), `src/main.py`), checked against `AGENTS.md` and `PLAN.md` (Step 4 and "Step 4 additions").

Summary of the requested checks:
- **At least two scikit-learn classifiers:** yes. `get_classifiers` returns `LogisticRegression` and `RandomForestClassifier`; the `DummyClassifier` is only added with `include_dummy=True` and is not used by `main`. Matches PLAN Step 4 exactly.
- **random_state:** both estimators get `random_state=random_state` (default `RANDOM_STATE = 42`). `RandomForestClassifier` results do not depend on `n_jobs=-1`, so the fit is reproducible. (`random_state` has no effect on `LogisticRegression` with lbfgs, but setting it is harmless.)
- **Hyperparameters and class imbalance:** fixed hyperparameters, no tuning, no use of test years, as PLAN requires. `class_weight="balanced"` is a no-op on the balanced 2014-2016 split and was explicitly kept in PLAN (R18 rejected); it is sensible for the Step 7 windows. Each classifier gets its own `StandardScaler` + clone via `make_pipeline`, and `fit` is only called on `X_train`/`y_train` (guard 3).

No High-severity problems were found. The issues below are small.

## Comments (reviewer)

One row per issue. Number the rows 1, 2, 3, ...

| # | Severity | Location | Issue | Suggested fix |
| --- | --- | --- | --- | --- |
| 1 | Low | `src/main.py`, `run_training` (n_iter / max_iter block) | Logistic Regression convergence is recorded (`n_iter`, `max_iter` in the CSV) but never checked in code. If lbfgs stops at `max_iter=1000`, the only signal is a sklearn `ConvergenceWarning` that may be lost in the log, and Steps 5-7 would silently use a non-converged model. | After fitting, compare `n_iter` with `max_iter` and `logger.warning(...)` (or add a boolean `converged` column to `step4_training_summary.csv`) when `n_iter >= max_iter`. |
| 2 | Low | `src/main.py`, `main` (Step 4 block, `assert_disjoint_years(config.TRAIN_YEARS, config.TEST_YEARS)`) and `run_training(train_years=...)` | The guard-1 re-check before training only compares two config constants, so it can never fail unless `config.py` itself is wrong; it does not check the data actually passed to `fit`. Likewise `train_years` in `run_training` is a free label written to the CSV and is not tied to `X_train` (which no longer has a `year` column), so a caller that passes a different split would get a wrong `train_years` entry. Not a leak today, because `run_preprocessing` uses the same constants, but the check gives less protection than it appears to. | Re-check on the data instead: e.g. `assert_disjoint_years(sorted(train_df["year"].unique()), sorted(test_df["year"].unique()))`, and derive `train_years` for the summary from `train_df["year"].unique()` (or check that it equals the passed `train_years`). |
| 3 | Low | `src/main.py`, `run_training` loop; `src/models.py`, `train_classifiers` | `run_training` calls `train_classifiers` once per classifier with a one-item dict only to time each fit, while `train_classifiers` already times and logs every fit itself. The fit is therefore timed twice (two slightly different numbers in the log vs. the CSV), and the batch API of `train_classifiers` is bypassed. Not a bug, but the duplication is unclear. | Either have `train_classifiers` also return (or attach) the fit times so `run_training` calls it once with all classifiers, or note in the `run_training` docstring that the CSV `fit_seconds` includes the pipeline clone and is the value to report. |
| 4 | Low | `src/main.py`, lines 125-127 (after the end of `main`) | Three blank lines between the end of `main` and the `MATRIX_ROWS_PER_YEAR` comment block; PEP 8 (required by `AGENTS.md`) asks for two. | Remove one blank line. |

## Decision log (student)

One row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.

| # | Decision | Reason | Fixed in commit |
| --- | --- | --- | --- |
| 1 | Accepted | Step 7 retrains Logistic Regression on other year windows where it might not converge; a warning plus a `converged` column in the summary CSV makes that visible. | 63ffe2f |
| 2 | Accepted | Leakage is the core risk in this project, so the overlap check must use the `year` column of the actual train and test data, not two config constants. | 62cf5c7 |
| 3 | Accepted | Time each fit once so the log and the summary CSV report the same number. | 345c1d5 |
| 4 | Rejected | Style nit only (same as Step 3 comment 4); `src/main.py` is edited again in Step 5. | – |

_Note on comment 1 (student, 2026-11-01): the builder implemented the logged warning but not the extra `converged` CSV column, because `test_run_training_writes_summary` checks the exact column list. Accepted as is: the warning plus the existing `n_iter` and `max_iter` columns already show convergence._
