# Step 7: Sustainable ML Approach

All numbers below come from one real run of `python -m src.main --skip-drift` on 2026-11-01, made **after the review fixes** (see "Fixes after review" at the end), with Python 3.12.10, scikit-learn 1.9.1 and 12 CPU cores. Loading the data and running Steps 3–7 took 3 min 53 s. The tables are in `results/step7_*.csv`, and the figure is `results/step7_accuracy_by_year.png`.

## Question

Step 6 showed that a model trained once on 2014–2016 works for about two years (accuracy 0.90–0.96 in 2017–2018) and then collapses to 0.53–0.58 in 2019–2021. Step 7 asks whether a model that **keeps learning** from new labelled years stays accurate, and what that costs.

## Approaches tried

Every approach is scored on each year from 2017 to 2021 separately. **A model scored on year Y has only been trained, scaled or `partial_fit` on years before Y.** `assert_trained_before(train_years, Y)` checks this in code before every evaluation (leakage guard 8).

| Approach (`approach` column) | Classifier(s) | What happens before scoring year Y | Assignment idea |
|---|---|---|---|
| `static` | LR, RF, SGD | Nothing. The model is fitted once on 2014–2016 and never updated. This is the baseline. | – |
| `retrain_expanding` | LR, RF | A **new** pipeline (new `StandardScaler` + new model) is fitted on **every** year from 2014 to Y−1. | Periodic retraining |
| `retrain_window3` | LR, RF | A new pipeline is fitted on the **last 3 years** before Y only (Y−3 … Y−1), so old years are forgotten. | Periodic retraining |
| `incremental` | SGD | An `SGDClassifier(loss="log_loss")` is updated with `partial_fit` on year Y **after** Y has been scored. Its `StandardScaler` is fitted on 2014–2016 only and then frozen. The model is never refitted from scratch. | Adaptive / incremental training |

- LR = `logistic_regression` and RF = `random_forest`, with the same settings as in Step 4. SGD = `sgd`, the incremental learner. Its `static` row is the same SGD model frozen after the initial 2014–2016 training, so the incremental learner is compared with a never-updated model of the **same kind**.
- "Periodic" means once per year here, because a year is the smallest time unit in the data.
- For 2017, every approach is trained on 2014–2016 only, so all of them equal the static model in 2017. The approaches can only differ from 2018 on.

## Results: accuracy per eval year (primary metric)

From `results/step7_comparison.csv`. **Mean** is the unweighted mean over the 5 eval years, so each year counts once even though 2017–2018 have 18,000 rows and 2019–2021 only 3,000.

| Eval year | static LR | expanding LR | window3 LR | static RF | expanding RF | window3 RF | static SGD | incremental SGD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2017 | 0.9013 | 0.9013 | 0.9013 | 0.9581 | 0.9581 | 0.9581 | 0.8880 | 0.8880 |
| 2018 | 0.9190 | 0.9464 | 0.9558 | 0.9427 | 0.9627 | 0.9623 | 0.9043 | 0.8960 |
| 2019 | 0.5557 | 0.5617 | 0.5713 | 0.5827 | 0.5633 | 0.5637 | 0.6157 | 0.6243 |
| 2020 | 0.5340 | 0.8967 | 0.9053 | 0.5617 | 0.9320 | **0.9420** | 0.6070 | 0.9207 |
| 2021 | 0.5373 | 0.8940 | 0.9173 | 0.5703 | **0.9393** | 0.9307 | 0.6047 | 0.7293 |
| **Mean** | 0.6895 | 0.8400 | 0.8502 | 0.7231 | 0.8711 | **0.8713** | 0.7239 | 0.8117 |

The static LR and RF accuracies are exactly the Step 6 per-year accuracies. `run_sustainable` checks this (to within 1e-9) and stops with an error if they differ.

![Accuracy per eval year](../results/step7_accuracy_by_year.png)

`results/step7_accuracy_by_year.png` has one panel per classifier and one line per approach. The colors are the same in every panel, and the dashed line at 0.5 is the score of always predicting one class.

## Comparison with the never-updated model, per year

The gain is the approach's accuracy minus the static accuracy of the **same classifier** in the same year (from `results/step7_gain_vs_static.csv`). 2017 is left out because the gain is 0 by construction there.

| Approach | Classifier | 2018 | 2019 | 2020 | 2021 | Mean gain 2018–2021 |
|---|---|---:|---:|---:|---:|---:|
| retrain_expanding | LR | +0.0274 | +0.0060 | +0.3627 | +0.3567 | +0.188 |
| retrain_window3 | LR | +0.0368 | +0.0157 | +0.3713 | +0.3800 | **+0.201** |
| retrain_expanding | RF | +0.0201 | −0.0193 | +0.3703 | +0.3690 | +0.185 |
| retrain_window3 | RF | +0.0196 | −0.0190 | +0.3803 | +0.3603 | +0.185 |
| incremental | SGD | −0.0083 | +0.0087 | +0.3137 | +0.1247 | +0.110 |

What the numbers show:

1. **Retraining fixes the collapse, but one year late.** In 2020 and 2021 every retrained model is back at 0.89–0.94 accuracy, while the never-updated models stay at 0.53–0.61. That is a gain of 0.36–0.38 accuracy points for LR and RF.
2. **No approach saves 2019.** All models, retrained or not, score 0.56–0.62 in 2019. Recall for malware stays at 0.98–1.00, but precision drops to 0.53–0.57 (`results/step7_sustainable_results.csv`): the models call almost every 2019 app malware, including most benign apps. 2019 is the first year of the new behaviour (Step 6), and a model scored on 2019 may only learn from 2014–2018, which contain none of it. As soon as the 2019 rows are in the training data, accuracy for 2020 recovers. **Retraining can only react to drift after labelled data from the new period exists. It cannot predict it.**
3. **In 2018 retraining also helps a little** (+0.02 to +0.04), because 2017 is more similar to 2018 than 2014–2016 are.
4. **The expanding window and the 3-year window are almost tied.** For RF the means are 0.8711 vs. 0.8713, and for LR 0.8400 vs. 0.8502. Forgetting 2014–2016 does not hurt, and it helps LR a little in 2021 (0.9173 vs. 0.8940). Note that the window has fewer rows in the last two years (39,000 for 2020 and 24,000 for 2021), because 2019 and 2020 have only 3,000 rows each.
5. **The incremental learner helps, but it is unstable.** It recovers in 2020 (0.9207), but drops to 0.7293 in 2021, with malware recall falling to 0.513 (precision 0.904): after learning 2020 it misses about half of the 2021 malware. One pass of `partial_fit` over each new year moves the model a lot when the year is small (3,000 rows), and the result depends on the most recent update. Its mean (0.8117) is clearly above the frozen SGD (0.7239), but below both retraining approaches (0.84–0.87). Freezing its scaler after 2014–2016 (review comment 3) did **not** remove this instability; see "Fixes after review".
6. **Random Forest is the strongest classifier in every updated setting** (mean 0.871 with either window, against 0.840–0.850 for LR).

## Runtime and cost

Fit time summed over all fits of an approach, from `results/step7_runtime.csv`. `rows_fitted` is the total number of rows passed to `fit` / `partial_fit`.

| Approach | Classifier | Fits | Rows fitted | Fit seconds |
|---|---|---:|---:|---:|
| static | LR | 1 | 54,000 | 6.3 |
| static | RF | 1 | 54,000 | 4.9 |
| retrain_expanding | LR | 5 | 405,000 | 65.6 |
| retrain_expanding | RF | 5 | 405,000 | 45.0 |
| retrain_window3 | LR | 5 | 225,000 | 35.9 |
| retrain_window3 | RF | 5 | 225,000 | 24.4 |
| static | SGD | 1 | 54,000 | 2.5 |
| incremental | SGD | 4 (updates) | 42,000 | 1.0 |

Wall-clock time per approach for both classifiers, including predictions (from the run log): static 13.3 s, expanding 113.7 s, 3-year window 63.2 s, and incremental + static SGD 5.2 s.

The incremental learner makes 4 updates (on 2017, 2018, 2019 and 2020). There is no update on 2021, because no later year is scored with it (review comment 2). For 2017 the retraining approaches fit the same pipeline on the same 2014–2016 rows as `static`, so their 2017 row is identical to the static model by construction, and that fit is counted in their cost.

- **The expanding window grows without limit.** Each retraining uses every year seen so far (54,000 → 96,000 rows here), so time, memory and the amount of stored data keep growing every year.
- **The 3-year window has a fixed upper cost.** It never fits more than 3 years of data: here 55% of the rows and about half the fit time of the expanding window, for the same accuracy.
- **Incremental learning is by far the cheapest.** One update takes 0.1–0.5 s and only needs the new year's rows, so old data does not have to be kept. That saving comes with the lower and less stable accuracy above.
- All of these costs are small at this data size (at most about 2 minutes for a full year-by-year experiment). In a real deployment, labelling new samples would likely cost much more than the training itself.

## How it works (code)

`src/sustainable.py` (new):

- `assert_trained_before(train_years, eval_year)` raises `ValueError` if `train_years` is empty or `max(train_years) >= eval_year` (guard 8).
- `static_evaluation(df, classifiers, train_years, eval_years)`: one `make_pipeline(clf).fit` per classifier on `train_years`, then only `predict` on each eval year.
- `periodic_retraining(df, classifiers, eval_years, first_train_year=2014, window=None)`: for each Y, a new `make_pipeline(clf)` (new scaler + clone of the model) is fitted on `first_train_year … Y−1` (`window=None`, approach `retrain_expanding`) or on the last `window` years (approach `retrain_window<window>`). Then it scores Y.
- `incremental_learning(df, initial_train_years, eval_years, random_state=42)`: the scaler is `partial_fit` on 2014–2016 and then **frozen**, and the SGD model is `partial_fit` on each initial year. Each file holds one class, so the rows of a year are shuffled **within that year** with `np.random.default_rng(42)` before `partial_fit`. Years are never mixed. A deep copy of the SGD model is the static SGD baseline; both use the same frozen scaler. For each Y, both models are scored first; only then is the incremental SGD model updated on Y (no update after the last eval year). The initial and eval years must be one consecutive sequence, otherwise `ValueError` (`check_consecutive_years`). `class_weight` is not used, because `partial_fit` does not support `"balanced"` (every year is balanced anyway).
- Every function returns rows with the columns `approach, classifier, eval_year, train_years, n_train_rows, n_eval_rows, accuracy, precision, recall, f1`. Metrics come from `compute_metrics` (`src/metrics.py`), with malware = 1 as the positive class. Each function also takes an optional `timings` list and adds one record per fit to it.
- `compare_approaches(results)` builds the wide accuracy table plus the `mean` row. `accuracy_gain_vs_static(results)` builds the gain table. `summarize_timings(timings)` builds the cost table. `plot_sustainable_accuracy(results, path, title)` draws the figure with an explicit `Figure` and the Agg canvas, like the Step 2 and Step 6 figures, so the global matplotlib backend is not changed.

`src/main.py`: `run_sustainable(df, results_dir, step6_per_year=None)` checks that the training and eval years are consecutive, runs all four approaches with both classifiers, logs the runtime of each approach, saves `step7_sustainable_results.csv`, checks the static accuracies against Step 6, and saves the other outputs. The window size `RETRAIN_WINDOW = 3` is defined once in `src/sustainable.py`, and the approach name comes from `retrain_window_name(k)`. `main` frees the Step 3–6 matrices and models before Step 7, because Step 7 builds its own per-year inputs.

It reuses `make_pipeline`, `split_features_target`, `format_years`, `assert_disjoint_years` and `assert_train_before_test` (`src/preprocessing.py`), `compute_metrics` (`src/metrics.py`), `save_table` (`src/evaluation.py`) and `get_classifiers` (`src/models.py`).

## Leakage check

- `assert_trained_before` runs before **every** single evaluation, in every approach. `run_sustainable` also checks up front that the initial training years (2014–2016) are disjoint from, and earlier than, the eval years (2017–2021).
- Each retrained model has its own new scaler, fitted only on its own training years. The incremental learner's scaler is fitted on 2014–2016 only and never sees an eval year; its SGD model is `partial_fit` on Y only after Y has been scored.
- The `train_years` column lists the years each scored model has seen. In every row, every one of these years is before `eval_year`.
- The only shuffle is the within-year permutation of rows that are already allowed for training (the exception to guard 4 written in `PLAN.md`). No test result is fed back into the features or hyperparameters, which are the same as in Step 4.

## Output files

All in `results/` (gitignored; recreated by `python -m src.main --skip-drift`):

- `step7_sustainable_results.csv`: 40 rows (8 approach/classifier pairs × 5 years), with the columns listed above.
- `step7_comparison.csv`: accuracy, eval year (2017–2021 and `mean`) × `approach/classifier`.
- `step7_gain_vs_static.csv`: `approach, classifier, eval_year, accuracy, static_accuracy, gain`.
- `step7_runtime.csv`: `approach, classifier, n_fits, rows_fitted, fit_seconds`.
- `step7_accuracy_by_year.png`: the figure above.

## Recommendation (for the one-page report)

**Use periodic retraining of the Random Forest on a sliding 3-year window, repeated every time a new year of labelled samples is available.** On 2017–2021 it has the highest mean accuracy (0.871, against 0.723 for the same model never updated). In 2020–2021 it stays at 0.93–0.94, where the never-updated model is at 0.56–0.57. It matches the expanding window (0.871) with about half the training rows and fit time, and its cost does not grow over time. Logistic regression gains in the same way (+0.20 mean gain with the 3-year window), but it stays about 0.02 below RF.

Limits that the report should state:

- **Retraining reacts, it does not predict.** No approach handled 2019, the first year after the shift (0.56–0.62 for every model). A sustainable system therefore also needs **drift monitoring**: Step 2's KS statistics, or a sudden change in the share of apps flagged as malware (in 2019 almost every app was flagged). That would trigger retraining, or fast labelling of new samples, as soon as a shift appears instead of a year later.
- **Incremental learning (SGD `partial_fit`) is the cheapest way to update** (about 1 s for all four updates, and old data does not need to be kept). But in this experiment it was less accurate (mean 0.812) and unstable (0.729 in 2021), with or without a frozen scaler. It is only a good choice when retraining from scratch is too expensive.
- Retraining needs **correct labels for new samples**. These results assume each year's labels are available before the next year is scored.
- The evidence is one dataset with 5 eval years and a single seed (42), and 2019–2021 have only 3,000 samples each. Differences below about 0.01–0.02 (e.g. expanding vs. 3-year window) should not be over-read.

## Tests

After the review fixes, `python -m pytest tests/ -q` gives **298 passed, 1 failed**. The failing test is `tests/test_step7_sustainable.py::test_incremental_spy_scores_year_before_updating_on_it`. It asserts that the incremental learner's scaler is `partial_fit` on every eval year, and that the SGD model is `partial_fit` on every eval year including the last one. Both describe the old design, which the accepted review comments 3 and 2 changed on purpose (`PLAN.md`, "Step 7 decisions"). The builder did not edit the test; the tester needs to update it. The Step 7 tests are written separately by the tester (`tests/test_step7_sustainable.py`, `tests/step7_test_log.md`).

## Fixes after review

The student accepted review comments 1, 2, 3, 4, 5 and 8 (`reviews/step7_review.md`) and rejected 6, 7 and 9. Each accepted comment was fixed in its own commit:

| # | Fix |
|---|---|
| 1 | `incremental_learning` raises `ValueError` unless the initial years and the eval years form one consecutive sequence (`check_consecutive_years`). `run_sustainable` checks the same for its training and eval years, so a gap can no longer make the incremental learner see less data than the retrained models. |
| 2 | No `partial_fit` after the last eval year (2021), because no later year is scored with it. `step7_runtime.csv` now shows 4 incremental updates on 42,000 rows (before: 5 on 45,000). |
| 3 | The incremental learner's scaler is fitted on 2014–2016 and then frozen; only the SGD model keeps learning (recorded in `PLAN.md`). The static SGD twin uses the same scaler, so the two differ only by the SGD updates. |
| 4 | `step7_sustainable_results.csv` is saved before the Step 6 consistency check, so a failed check no longer throws the run away. |
| 5 | `RETRAIN_WINDOW` is defined once in `src/sustainable.py` and imported by `main.py`. The approach name comes from `retrain_window_name(k)`, and any `retrain_window<k>` is sorted and drawn like the sliding window, so changing the size no longer breaks the figure. |
| 8 | In the figure each end-of-line label has its line's color, and the labels are kept inside the y-axis range. |

**Is the incremental learner more stable with a frozen scaler? Not really.** Only the incremental SGD changed. The static LR, RF and SGD rows and all retraining rows are identical to the first run.

| Eval year | Incremental SGD before (scaler `partial_fit` each year) | Incremental SGD after (frozen scaler) | Change |
|---|---:|---:|---:|
| 2017 | 0.8880 | 0.8880 | 0 (no update yet) |
| 2018 | 0.9382 | 0.8960 | −0.0422 |
| 2019 | 0.5857 | 0.6243 | +0.0386 |
| 2020 | 0.9017 | 0.9207 | +0.0190 |
| 2021 | 0.7253 | 0.7293 | +0.0040 |
| **Mean** | 0.8078 | 0.8117 | +0.0039 |

The mean is almost the same (+0.004), and the pattern is the same: a recovery in 2020, then a drop of about 0.19 in 2021, where malware recall falls to 0.513 (0.539 before). So the 2021 drop was **not** caused by re-scaling old weights. It comes from the SGD updates themselves: after one `partial_fit` pass over the small 2020 year (3,000 rows), the model does not carry over to 2021. 2018 got worse (−0.04) and 2019 better (+0.04). One possible reason is that the frozen scaler keeps the 2014–2016 means and variances, so features whose use grew later are not rescaled. With one seed and 5 eval years, these per-year differences should not be over-read. The recommendation (periodic retraining of the Random Forest on a 3-year window) does not change.
