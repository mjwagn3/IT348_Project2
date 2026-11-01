# Step 6 Review: Test Data Prediction

- Reviewer transcript: transcripts/32_2026-11-01_reviewer_step6.md
- What was reviewed: the diff from step6-start to commit 9218aba (`.harness/diffs/step6_diff.patch`: `src/evaluation.py`, `src/main.py`), checked against `AGENTS.md` and `PLAN.md` (Step 6 and "Step 6 additions"). For context I also read the rest of `src/main.py` and the generated `results/step6_*.csv` and `results/step6_accuracy_by_year.png`.

Overall: the step does what the plan asks. Results are reported per test year **and** per classifier (`step6_per_year_metrics.csv`, long format with accuracy, precision, recall, F1 and confusion counts; `step6_accuracy_by_year.csv`, wide). Evaluation calls only `predict` on the Step 4 pipelines, which were fit on 2014-2016 only, so every predicted year (2017-2021) comes after every training year. The cross-check against the Step 5 pooled table is a good addition. The comments below are small. None of them is a leakage bug.

## Comments (reviewer)

One row per issue. Number the rows 1, 2, 3, ...

| # | Severity | Location | Issue | Suggested fix |
| --- | --- | --- | --- | --- |
| 1 | Medium | `src/main.py`, `run_per_year_evaluation` (leakage guard, about line 440; plot title, about line 460) | The guard compares the scored years with `config.TRAIN_YEARS`, and the figure title also uses `config.TRAIN_YEARS`. They do not use the years the models were actually trained on. After the Step 4 review (comment 2), `main` deliberately checks the years present in `train_df` and passes them on as `data_train_years`. Step 6 goes back to the config constant. If the split ever changes (for example `run_preprocessing` is called with other `train_years`), the guard could pass and the title could be wrong while the models were trained on different years. | Add a `train_years: Sequence[int]` parameter to `run_per_year_evaluation`. Have `main` pass `data_train_years`, and use it for both the guard and the title. Record the signature change in PLAN.md "Step 6 additions". |
| 2 | Low | `src/main.py`, `run_per_year_evaluation`, the `assert_disjoint_years` call | "Disjoint" is weaker than the temporal rule this step is meant to show: a model is only tested on years after all of its training years. For example, train {2014, 2016} and test {2015} would pass. The current data cannot trigger this, and PLAN.md only asks for guard 1, so this is optional. | Also check `max(train_years) < min(scored_years)`, or reuse Step 7's planned `assert_trained_before` for each scored year once it exists. |
| 3 | Low | `src/main.py`, `_check_per_year_against_overall` | The check loops over the classifiers in `overall` only. If `per_year` has a classifier that is not in the Step 5 table, nothing flags it. A classifier that is in `overall` but missing from `per_year` is caught only indirectly, by the `n_rows` sum being 0. | Before the loop, compare `set(per_year["classifier"])` with `set(overall["classifier"])` and raise `ValueError` with a clear message if they differ. |
| 4 | Low | `src/evaluation.py`, `plot_accuracy_by_year` (direct labels and the reference-line text) | In the real figure, the 2021 label for logistic regression ("0.537", placed 16 pt below its point) sits right on the dashed 0.5 line, just above the "always one class (0.5)" text, so it is hard to read. Points that are tied (`v >= max`) all get the "above" offset, so their labels overlap. The y-axis floor is also fixed at 0.45, so an accuracy below 0.45 would be cut off without any warning. The current accuracies are 0.534 or higher, but these are the years where drift pushes accuracy toward 0.5. | Put the reference text at the left end (`years[0]`, `ha="left"`), or place the lower label to the side. Set the lower y-limit to `min(0.45, table.min().min() - 0.03)`. Offsetting tied labels is optional. |
| 5 | Low | `src/evaluation.py`, `evaluate_per_year` | The function scores every year in `test_df`, including training years (PLAN.md says so on purpose). The only protection is the guard in `main`. This is documented in the docstring and is fine as designed. I mention it so the tester's planned check ("`main`'s output years are exactly `TEST_YEARS`") is not skipped. | No code change needed. Make sure the Step 6 test checks that the years in the saved `step6_per_year_metrics.csv` are exactly 2017-2021. |

## Decision log (student)

One row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.

| # | Decision | Reason | Fixed in commit |
| --- | --- | --- | --- |
| 1 | Accepted | Consistent with my Step 4 decision (comment 2): the leakage guard and the figure title must use the years actually present in the training data, not the config constant. | a89bd29 |
| 2 | Accepted | Against Claude's recommendation (it suggested leaving this to Step 7). The point of the experiment is train on the past, test on the future, so Step 6 should enforce that every training year comes before every scored year, not just that the sets are disjoint. | c9269b4 |
| 3 | Accepted | Cheap, and it matters if a third classifier is added (e.g. in the live check-in): the Step 5 and Step 6 tables must list the same classifiers. | 672cfd8 |
| 4 | Accepted | The per-year chart will go in the final report, so labels must be readable and low accuracies must not be cut off. | 6c3482b |
| 5 | Accepted (no code change) | Covered by the tester: the real-data test in `tests/test_step6_per_year.py` checks that the saved per-year CSV has exactly the years 2017-2021 with the expected row counts (65d1fe3). | – |
