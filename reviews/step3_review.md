# Step 3 Review: Preprocess Data for Model Training

- Reviewer transcript: transcripts/20_2026-11-01_reviewer_step3.md
- What was reviewed: the diff from step3-start to commit b417c35 (`.harness/diffs/step3_diff.patch`: `src/preprocessing.py` new, `src/main.py` changed), checked against `AGENTS.md` and `PLAN.md` (Step 3 and leakage guards 1-5).

Summary of the three focus checks:
- **Scaler fit on training years only:** yes, by design. Step 3 does not fit anything. `make_pipeline` returns a new `StandardScaler` and a `clone` of the model in a `Pipeline`, so fitting happens in Step 4 on whatever rows are passed to `fit`. Nothing in this diff calls `fit` or `fit_transform`, and there is no `train_test_split` or `shuffle`. Whether Step 4 really passes only training rows can only be checked in the Step 4 diff.
- **Train and test share no years:** yes. `assert_disjoint_years` runs in `run_preprocessing` and again in `split_by_year`, the rows of each part are checked against their own years (guard 2), and missing years raise. I found no leakage path.
- **Same feature columns, same order:** yes in the current run, because both parts come from the same `df` and `get_feature_columns` keeps column order. Nothing checks this explicitly, though (see comment 3).

## Comments (reviewer)

One row per issue. Number the rows 1, 2, 3, ...

| # | Severity | Location | Issue | Suggested fix |
| --- | --- | --- | --- | --- |
| 1 | Medium | `src/main.py` `run_preprocessing` (lines 231-248) and `src/preprocessing.py` `split_by_year` (lines 269-270) | High peak memory, against the `AGENTS.md` memory note. `split_by_year` makes `.copy()` of both parts, so with `df` still alive in `main` the full feature matrix (99,000 x 1,848 int32, about 730 MB) is held twice. `run_preprocessing` then builds float32 `X_train` and `X_test` (another ~730 MB) only to log their shapes, deletes them, and the comment says they are rebuilt later anyway. Peak is roughly 2.2 GB for Step 3 alone, and the cast is done twice over the whole run. I did not measure this; the numbers are from the shapes. | Do not build `X`/`y` just for logging: log `len(train_df)`, `len(get_feature_columns(train_df))` and `train_df[LABEL_COLUMN].mean()` instead, or return `X_train, y_train, X_test, y_test` from `run_preprocessing` so they are built once and reused in Step 4-6. Consider `del df` in `main` after the split (if later steps do not need it; Step 7 does, so check first), or document why the copies are needed. |
| 2 | Low | `src/preprocessing.py` `split_features_target`, lines 311-315 | The guard 5 check can never fail. `feature_columns` comes from `get_feature_columns`, which already removes `META_COLUMNS` and `ID_COLUMN` (`src/data_loading.py` line 156), so `leaked` is always empty. The comment presents it as a real guard, which overstates what is checked. | Either check something independent (e.g. that every column in `X` is a numeric dtype, or that `X.shape[1] == config.N_FEATURES` when running on the real data), or reword the comment to say the exclusion is done by `get_feature_columns` and this line is only a double check. |
| 3 | Low | `src/main.py` `run_preprocessing`; `src/preprocessing.py` `summarize_split` | No explicit check that `X_train` and `X_test` have the same columns in the same order. It holds today because both parts come from one `df`, and scikit-learn will complain at `predict` if names differ, but Step 6/7 will call `split_features_target` on different slices, and an explicit check would make the guarantee visible and fail early with a clear message. `summarize_split` also computes `n_features` per part without comparing them. | In `run_preprocessing` (or a small helper), raise `ValueError` if `list(X_train.columns) != list(X_test.columns)`. |
| 4 | Low | `src/main.py` `main`, lines 102-105 | `train_df, test_df` are assigned but never used, and there are three blank lines after the call (PEP 8 E303). Fine as a placeholder for Step 4, but linters will flag it. | Remove the extra blank line; either use the values in Step 4 or add a short comment that they are consumed by Step 4. |
| 5 | Low | `src/preprocessing.py` `split_by_year`, lines 275-276 | The shared-index check raises "Train and test parts share row index labels" whenever `df` has a non-unique index, even if the years are disjoint and no row is actually shared. With `load_dataset` (`ignore_index=True`) this cannot happen, so it is only a problem for callers that pass other frames (e.g. tests or Step 7 concatenations); the error would then be misleading. | Check `df.index.is_unique` first and raise a clear error ("df index must be unique") before the overlap check, or document that `df` must have a unique index. |

## Decision log (student)

One row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.

| # | Decision | Reason | Fixed in commit |
| --- | --- | --- | --- |
| 1 | Accepted | Building float32 X/y only to log shapes and then rebuilding them doubles a ~730 MB cast and raises peak memory, against the AGENTS.md memory note. Build X/y once in Step 3 and return them for Step 4. | db8dfa2 |
| 2 | Accepted | A guard that can never fail overstates what is checked. Reword the comment (exclusion happens in `get_feature_columns`) and add a check that can fail: every feature column must be numeric. | 6b31fe9 |
| 3 | Accepted | One line that makes the "same columns, same order" guarantee explicit and fails early with a clear message before Steps 6-7 use other slices. | fdb8c90 |
| 4 | Rejected | `train_df`/`test_df` are placeholders that Step 4 will consume, and the blank lines are a style nit; changing them now would be rewritten in Step 4 anyway. | – |
| 5 | Accepted | Cheap: check `df.index.is_unique` first and raise a clear "index must be unique" error, so a non-unique index is not reported as leakage. | 5039a9f |
