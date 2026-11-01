# Step 6: Test Results (Test Data Prediction)

All numbers below come from real runs on the 16 CSV files in `input_data/` (2026-11-01, Python 3.12.10, pandas 3.0.5, numpy 2.5.1, scikit-learn 1.9.1, matplotlib 3.11.1):

- `python -m src.main --skip-drift` (Steps 1, 3, 4, 5 and 6) was run twice with the final code. Both runs wrote byte-identical `results/step6_per_year_metrics.csv` and `results/step6_accuracy_by_year.csv` (checked with `cmp`).
- The Step 2 numbers quoted in "Relation to the Step 2 drift results" are read from `results/step2_train_vs_test_summary.csv` and `results/step2_drift_mean_ks.csv` (from the Step 2 run on 2026-10-28) and `docs/step2_drift_analysis.md`. They are only used to describe the results; nothing from Step 2 is passed to the models.
- The derived rates (specificity, false-positive rate, share predicted malware), the unweighted means, the Spearman correlations and the per-class median app sizes in this report were computed once with short pandas/scipy snippets from the CSVs above and from the loaded data. They are not saved by the pipeline.

Code: `evaluate_per_year`, `accuracy_by_year_table` and `plot_accuracy_by_year` in `src/evaluation.py`, and `run_per_year_evaluation` in `src/main.py`.

## What was tested

- **Models:** the same two frozen pipelines as in Step 5 (`StandardScaler` + Logistic Regression, `StandardScaler` + Random Forest), trained once on 2014–2016 (54,000 rows) in Step 4. Nothing is refitted in this step.
- **Test data:** the Step 3 `test_df`, 2017–2021, **scored one year at a time**: 18,000 rows for 2017 and 2018 and 3,000 rows for 2019, 2020 and 2021 (balanced: half benign, half malware in every year).
- **Positive class:** malware = 1. Precision, recall and F1 refer to the malware class. Accuracy is the primary metric.

## Results: accuracy per test year

`results/step6_accuracy_by_year.csv`, plotted in `results/step6_accuracy_by_year.png`:

| Test year | Rows | `logistic_regression` | `random_forest` |
|-----------|-----:|----------------------:|----------------:|
| 2017 | 18,000 | 0.9013 | **0.9581** |
| 2018 | 18,000 | 0.9190 | **0.9427** |
| 2019 | 3,000 | 0.5557 | **0.5827** |
| 2020 | 3,000 | 0.5340 | **0.5617** |
| 2021 | 3,000 | 0.5373 | **0.5703** |
| Mean of 2017–2018 | | 0.9101 | 0.9504 |
| Mean of 2019–2021 | | 0.5423 | 0.5716 |
| Unweighted mean of the 5 years | | 0.6895 | 0.7231 |
| Step 5 pooled (row-weighted) | 45,000 | 0.8366 | 0.8746 |

![Accuracy per test year](../results/step6_accuracy_by_year.png)

(The figure is in `results/`, which is gitignored; `python -m src.main --skip-drift` recreates it.)

## Results: all metrics per classifier and year

`results/step6_per_year_metrics.csv`:

| Classifier | Year | Rows | **Accuracy** | Precision | Recall | F1 | TN | FP | FN | TP |
|------------|------|-----:|-------------:|----------:|-------:|---:|---:|---:|---:|---:|
| `logistic_regression` | 2017 | 18,000 | **0.9013** | 0.9839 | 0.8159 | 0.8921 | 8,880 | 120 | 1,657 | 7,343 |
| `logistic_regression` | 2018 | 18,000 | **0.9190** | 0.9578 | 0.8767 | 0.9154 | 8,652 | 348 | 1,110 | 7,890 |
| `logistic_regression` | 2019 | 3,000 | **0.5557** | 0.5298 | 0.9887 | 0.6899 | 184 | 1,316 | 17 | 1,483 |
| `logistic_regression` | 2020 | 3,000 | **0.5340** | 0.5179 | 0.9847 | 0.6788 | 125 | 1,375 | 23 | 1,477 |
| `logistic_regression` | 2021 | 3,000 | **0.5373** | 0.5201 | 0.9640 | 0.6757 | 166 | 1,334 | 54 | 1,446 |
| `random_forest` | 2017 | 18,000 | **0.9581** | 0.9975 | 0.9184 | 0.9563 | 8,979 | 21 | 734 | 8,266 |
| `random_forest` | 2018 | 18,000 | **0.9427** | 0.9716 | 0.9120 | 0.9409 | 8,760 | 240 | 792 | 8,208 |
| `random_forest` | 2019 | 3,000 | **0.5827** | 0.5456 | 0.9893 | 0.7033 | 264 | 1,236 | 16 | 1,484 |
| `random_forest` | 2020 | 3,000 | **0.5617** | 0.5331 | 0.9933 | 0.6938 | 195 | 1,305 | 10 | 1,490 |
| `random_forest` | 2021 | 3,000 | **0.5703** | 0.5385 | 0.9847 | 0.6962 | 234 | 1,266 | 23 | 1,477 |

**Consistency with Step 5.** For each classifier, the per-year rows, TN, FP, FN and TP add up exactly to the Step 5 pooled values (45,000 rows; LR 18,007 / 4,493 / 2,861 / 19,639; RF 18,432 / 4,068 / 1,575 / 20,925), and the row-weighted mean of the per-year accuracies equals the pooled accuracy (0.8366 and 0.8746). `run_per_year_evaluation` checks this on every run and raises `ValueError` on a mismatch; the run logged "per-year results add up to the Step 5 pooled results".

## Error analysis per year

Derived from the confusion counts above:

| Classifier | Year | Specificity (benign recall) | False-positive rate | False-negative rate | Share predicted malware |
|------------|------|----------------------------:|--------------------:|--------------------:|------------------------:|
| `logistic_regression` | 2017 | 0.9867 | 0.0133 | 0.1841 | 0.4146 |
| `logistic_regression` | 2018 | 0.9613 | 0.0387 | 0.1233 | 0.4577 |
| `logistic_regression` | 2019 | 0.1227 | 0.8773 | 0.0113 | 0.9330 |
| `logistic_regression` | 2020 | 0.0833 | 0.9167 | 0.0153 | 0.9507 |
| `logistic_regression` | 2021 | 0.1107 | 0.8893 | 0.0360 | 0.9267 |
| `random_forest` | 2017 | 0.9977 | 0.0023 | 0.0816 | 0.4604 |
| `random_forest` | 2018 | 0.9733 | 0.0267 | 0.0880 | 0.4693 |
| `random_forest` | 2019 | 0.1760 | 0.8240 | 0.0107 | 0.9067 |
| `random_forest` | 2020 | 0.1300 | 0.8700 | 0.0067 | 0.9317 |
| `random_forest` | 2021 | 0.1560 | 0.8440 | 0.0153 | 0.9143 |

## How performance changes as the data drifts

1. **2017–2018: the models still work well.** Accuracy is 0.90–0.92 for Logistic Regression and 0.94–0.96 for Random Forest, only 4–8 points below the training-set accuracy (0.9826 / 0.9969 from Step 5). In these years both models are *cautious*: they predict malware for only 41–47% of the apps, so almost all errors are missed malware (false-negative rate 0.08–0.18) and precision is very high (0.96–1.00).
2. **2019: a sudden collapse, not a gradual slide.** Accuracy falls by about 36 points in one year (LR 0.919 → 0.556, RF 0.943 → 0.583), to just above the 0.5 that a model always predicting one class would get on these balanced years.
3. **2019–2021: almost everything is called malware.** Both models flag 91–95% of all apps as malware. Malware recall stays very high (0.96–0.99), but 82–92% of the **benign** apps are wrongly flagged (specificity 0.08–0.18). So the drop comes almost entirely from benign apps being misclassified. Precision falls to 0.52–0.55, and F1 (0.68–0.70) looks much better than accuracy only because recall stays high; accuracy shows the real problem.
4. **No recovery and no further collapse after 2019.** 2020 is the worst year for both models (LR 0.534, RF 0.562), and 2021 is about the same (0.537, 0.570). The models stay near chance level.
5. **Random Forest is better in every year**, by 2.4 to 5.7 accuracy points, but it drifts the same way as Logistic Regression. Choosing a stronger classifier does not solve the drift; both need updating (Step 7).
6. **The pooled Step 5 score hid this.** The pooled accuracy (0.84 / 0.87) is 80% 2017–2018 rows. The per-year view shows that on the three most recent years the static models are barely better than a coin flip. Step 5's hypothesis that the models "lean toward malware" holds only for 2019–2021; in 2017–2018 they lean toward benign.

## Relation to the Step 2 drift results (description only)

Step 2 measured feature drift with the KS test. Its results are compared with the accuracy here **only as a description**; no Step 2 result is used to select features, weight rows or choose models (leakage guard 7).

| Test year | Mean KS vs. 2014–2016, all 1,848 features | Max KS | Features with KS > 0.1 | LR accuracy | RF accuracy |
|-----------|------------------------------------------:|-------:|-----------------------:|------------:|------------:|
| 2017 | 0.0184 | 0.306 | 103 | 0.9013 | 0.9581 |
| 2018 | 0.0187 | 0.315 | 115 | 0.9190 | 0.9427 |
| 2019 | 0.0256 | 0.383 | 153 | 0.5557 | 0.5827 |
| 2020 | 0.0322 | 0.442 | 220 | 0.5340 | 0.5617 |
| 2021 | 0.0480 | 0.670 | 314 | 0.5373 | 0.5703 |

(Drift columns from `results/step2_train_vs_test_summary.csv`, training years pooled vs. all rows of each test year.)

- **The direction agrees.** The two least-drifted years (2017, 2018) are by far the best years, and the three more-drifted years (2019–2021) are the worst. Over the five years, the Spearman rank correlation between mean KS and accuracy is −0.80 for Logistic Regression and −0.90 for Random Forest (only 5 points, so this is a description, not a test).
- **The shape does not agree.** Feature drift grows steadily (mean KS 0.018 → 0.026 → 0.032 → 0.048), while accuracy drops in one step between 2018 and 2019 and then stays flat. 2021 is clearly the most drifted year in Step 2, yet it is not worse than 2020. In the year × year matrix (`results/step2_drift_mean_ks.csv`, 3,000 rows per year), 2019 is in fact closer to 2018 (KS 0.017) than 2018 is to the training year 2014 (0.026). So the average feature drift alone does not explain the size or timing of the drop.
- **The errors point to a change between the classes (a hypothesis, not tested here).** KS in Step 2 pooled benign and malware apps and measures only P(X), not the link between features and the label. Per class, the data shows very different trends. The median total API-call count per app (summed over the 1,848 features, from the loaded data) is:

  | Year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
  |------|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|
  | Benign | 2,419 | 3,930 | 5,071 | 4,754 | 5,019 | 6,157 | 7,799 | 9,054 |
  | Malware | 2,562 | 1,982 | 1,780 | 2,042 | 166 | 57 | 47 | 269 |

  Benign apps keep growing, while the median malware sample in 2018–2021 calls very few of these APIs. The models nonetheless call most 2019–2021 benign apps malware, so whatever the models learned to separate the classes in 2014–2016 no longer holds for the later benign apps. Step 2 found that several of the most drifting features are API calls that barely existed in 2014–2016 (the `CancellationSignal` overloads of `ContentResolver.query`/`openFileDescriptor`, which lead the 2020–2021 lists), so the `StandardScaler` fitted on 2014–2016 turns their later values into very large z-scores. That fits the picture of feature drift turning into concept drift, but this report does not prove which features cause the flips. It is also possible that the 2019–2021 samples (1,500 per file instead of 9,000) were collected differently; the data does not say.
- **Takeaway for Step 7.** A static model trained on 2014–2016 is reliable for about two years and then fails on benign apps. This is the baseline that periodic retraining (Step 7) has to beat; the per-year accuracies in `results/step6_accuracy_by_year.csv` are the static model's scores for that comparison.

## How the per-year evaluation works

1. **`evaluate_per_year(models, test_df)`** (`src/evaluation.py`) groups `test_df` by `year`, builds `X`/`y` for each year once with `split_features_target` (float32 features; metadata never in `X`), and calls only `predict` on each fitted pipeline. For every (classifier, year) it records `n_rows`, `compute_metrics` (accuracy, precision, recall, F1 with malware = 1, `zero_division=0`) and `confusion_counts`. It returns a long table with the columns `classifier, year, n_rows, accuracy, precision, recall, f1, tn, fp, fn, tp` (`PER_YEAR_COLUMNS`). It raises `ValueError` if `models` or `test_df` is empty or `test_df` has no `year` column.
2. **`accuracy_by_year_table(per_year)`** pivots that table to one row per year and one column per classifier (accuracy only).
3. **`plot_accuracy_by_year(table, path, title)`** draws the line chart (one line per classifier, different colors and markers, values labelled on the first and last year, a dashed 0.5 reference line). Like Step 2's heatmap it uses an explicit `Figure` with the Agg canvas, so it does not change the global matplotlib backend.
4. **`run_per_year_evaluation(models, test_df, results_dir, overall, train_years)`** (`src/main.py`) checks that the scored years do not overlap the training years and that every training year comes before every scored year, runs the three functions above, checks the per-year results against the Step 5 table, logs both tables and saves the outputs.

## Leakage check

- The models are the Step 4 pipelines fitted on 2014–2016 only. Each test year goes only through `predict`; the scaler applies the training-year means and standard deviations. No year in 2017–2021 is used to fit anything.
- `main` passes only the Step 3 `test_df` (2017–2021), and `run_per_year_evaluation` re-checks with `assert_disjoint_years` that no scored year is a training year and with `assert_train_before_test` that every training year (the years actually present in `train_df`) comes before every scored year. The output years are exactly 2017–2021 for both classifiers.
- No per-year result and no Step 2 result is fed back into the models, the features or the hyperparameters.

## Output files

All in `results/` (gitignored; recreated by `python -m src.main --skip-drift`, about 40 s):

- `step6_per_year_metrics.csv`: 10 rows (2 classifiers × 5 years), columns `classifier, year, n_rows, accuracy, precision, recall, f1, tn, fp, fn, tp`.
- `step6_accuracy_by_year.csv`: 5 rows, columns `year, logistic_regression, random_forest`.
- `step6_accuracy_by_year.png`: the accuracy-by-year line chart (added at the student's request for the submission's "performance across years" figure; recorded in `PLAN.md`).

## Tests

The existing test suite (`python -m pytest tests/ -q`) passed after this step was first built: 237 passed, 1 skipped. After the review fixes below (and with the tester's Step 6 tests added) it passes with 262 passed, 1 skipped (the skip is a Step 7 test for `src/sustainable.py`, which does not exist yet). The Step 6 tests themselves are written separately by the tester (`tests/test_step6_per_year.py`, `tests/step6_test_log.md`).

## Fixes after review

The reviewer's comments 1–4 in `reviews/step6_review.md` were accepted and fixed (comment 5 needed no code change). None of them changes a result: the rerun (`python -m src.main --skip-drift`) gives the same per-year numbers as above, and the CSV columns are unchanged.

| # | Fix |
| --- | --- |
| 1 | `run_per_year_evaluation` has a new `train_years` parameter (default `config.TRAIN_YEARS`). `main` passes the years actually present in the training rows, and the leakage guard and the figure title use them instead of the config constant. |
| 2 | New guard `assert_train_before_test` (`src/preprocessing.py`): every training year must come before every scored year (`max(train) < min(test)`), not just be a different year. |
| 3 | The cross-check against Step 5 first checks that both tables list the same classifiers and raises `ValueError` naming any that appear in only one. |
| 4 | The figure is easier to read: the "always one class (0.5)" text is at the left end, the lower label of a year sits beside its point (so logistic regression's 0.537 in 2021 no longer sits on the 0.5 line), tied points no longer share the "above" position, and the y-axis floor drops below 0.45 if an accuracy is below 0.48. |

The signature change and the new guard are recorded in `PLAN.md` ("Step 6 additions").
