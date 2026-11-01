# Step 5 Review: Evaluate Classifier Performance

- Reviewer transcript: transcripts/28_2026-11-01_reviewer_step5.md
- What was reviewed: Step 5: the diff from step5-start to commit 44b8580 (`.harness/diffs/step5_diff.patch`: `src/metrics.py`, `src/evaluation.py`, `src/main.py`), checked against `AGENTS.md` and `PLAN.md` (Step 5 and "Step 5 additions").

Summary of the focus questions:
- **Held-out data:** yes. `main` passes the `X_test`/`y_test` built once in Step 3 from `test_df` (2017-2021), and `evaluate_overall` only calls `pipeline.predict`. There is no `fit`, `fit_transform` or `partial_fit` on test rows anywhere in the diff.
- **Positive class:** consistent. `POSITIVE_LABEL = 1` is passed as `pos_label` to precision, recall and F1, and `confusion_matrix(..., labels=[0, 1]).ravel()` gives `tn, fp, fn, tp` with malware as the positive class.
- **Metric calls:** correct. They use the default `average="binary"` with `pos_label=1` and `zero_division=0`, which matches PLAN.md (R5). The columns and their order match the PLAN.md contract.

I found no High or Medium issues. The comments below are all Low.

## Comments (reviewer)

One row per issue. Number the rows 1, 2, 3, ...

| # | Severity | Location | Issue | Suggested fix |
| --- | --- | --- | --- | --- |
| 1 | Low | `src/metrics.py`, `compute_metrics` / `confusion_counts` / `_check_lengths` | Only the lengths of the labels are checked, not their values. If a label outside {0, 1} gets in (for example the strings `"benign"`/`"malware"`, or a model that predicts something else), `confusion_matrix(labels=[0, 1])` quietly drops those rows, so `tn+fp+fn+tp` no longer equals `n_rows`, while the precision and recall calls fail with a less obvious sklearn error. In the current pipeline `y` is already checked to be 0/1 in Step 3, so this cannot happen today. It is a robustness gap in a module that Steps 6 and 7 will reuse. | In `_check_lengths` (or a new `_check_labels`), raise `ValueError` if the union of `np.unique(y_true)` and `np.unique(y_pred)` is not a subset of `LABELS`. Alternatively, assert in `confusion_counts` that the four counts add up to `len(y_true)`. |
| 2 | Low | `src/main.py`, `run_evaluation`, the training-accuracy loop | The training accuracy is computed by hand as `(pipeline.predict(X_train) == y_train.to_numpy()).mean()` instead of through `compute_metrics`, which PLAN.md (P2) says is the one shared place where metrics are computed. This bypasses the length check: if `X_train` and `y_train` ever had different lengths, numpy would raise a shape error or, for a length-1 array, broadcast silently. The comment also calls the training score "an optimistic upper bound", but it is not guaranteed to be an upper bound on the test accuracy. It is only usually higher. | Use `compute_metrics(y_train, pipeline.predict(X_train))["accuracy"]`, and change the comment to "usually optimistic (rows the model was fitted on)". |
| 3 | Low | `src/main.py`, end of `main()` (after the `run_evaluation(...)` call) | The diff leaves three blank lines between the end of `main()` and the `MATRIX_ROWS_PER_YEAR` comment. PEP 8 (pycodestyle E303) allows at most two, and AGENTS.md requires PEP 8. | Remove one blank line. |
| 4 | Low | `src/main.py`, `run_evaluation` signature | `run_evaluation` is typed as `models: dict[str, Pipeline]`, but `evaluate_overall` (and the PLAN.md contract) accept `Mapping[str, Pipeline]`. This is only a small inconsistency in the type hints, with no runtime effect. | Use `Mapping[str, Pipeline]` in `run_evaluation` too. |

## Decision log (student)

One row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.

| # | Decision | Reason | Fixed in commit |
| --- | --- | --- | --- |
| 1 | Accepted | Steps 6 and 7 reuse `metrics.py` on many year slices; a label outside {0, 1} must raise a clear error instead of silently dropping out of the confusion counts. | 68a3a3d |
| 2 | Accepted | Compute training accuracy through `compute_metrics` so it gets the same checks, and reword the "optimistic upper bound" comment, which is not guaranteed. | 2d7a4e6 |
| 3 | Rejected | Style nit only (same as Step 3 and Step 4 comment 4); `src/main.py` changes again in Steps 6 and 7. | – |
| 4 | Accepted | One-word change that makes the type hint match PLAN.md and `evaluate_overall` (`Mapping[str, Pipeline]`). | 9934ef8 |
