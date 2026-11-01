# Step 5: Evaluation (Evaluate Classifier Performance)

All numbers below come from real runs on the 16 CSV files in `input_data/` (2026-11-01, Python 3.12.10, pandas 3.0.5, numpy 2.5.1, scikit-learn 1.9.1):

- `python -m src.main --skip-drift` (Steps 1, 3, 4 and 5) was run twice. Both runs wrote a byte-identical `results/step5_overall_metrics.csv` (checked with `diff`).
- The training-set accuracies come from the INFO lines that `run_evaluation` logs in the same runs.
- The derived rates in "Error analysis" (specificity, false-positive rate, and so on) were computed from the confusion counts in that CSV with a short pandas one-liner. They are not saved by the pipeline.

Code: `src/metrics.py` (new), `src/evaluation.py` (new) and `run_evaluation` in `src/main.py`. This step is the **overall** evaluation, on all test years pooled (2017–2021). The per-year breakdown belongs to Step 6.

## What was evaluated

- **Models:** the two pipelines from Step 4 (`StandardScaler` + classifier), trained on 2014–2016 (54,000 rows), with no changes. Nothing is refitted in this step.
- **Test data:** all rows from 2017–2021 pooled: **45,000 rows** (22,500 benign, 22,500 malware) × 1,848 features. These are the `X_test`/`y_test` that `main` built once in Step 3.
- **Positive class:** malware = 1. Precision, recall and F1 refer to the malware class.

## Results: overall test metrics (2017–2021 pooled)

Accuracy is the primary metric (`AGENTS.md`).

| Classifier | Test rows | **Accuracy** | Precision | Recall | F1 |
|------------|----------:|-------------:|----------:|-------:|---:|
| `logistic_regression` | 45,000 | **0.8366** | 0.8138 | 0.8728 | 0.8423 |
| `random_forest` | 45,000 | **0.8746** | 0.8372 | 0.9300 | 0.8812 |

Confusion counts (rows of `results/step5_overall_metrics.csv`):

| Classifier | TN | FP | FN | TP |
|------------|---:|---:|---:|---:|
| `logistic_regression` | 18,007 | 4,493 | 2,861 | 19,639 |
| `random_forest` | 18,432 | 4,068 | 1,575 | 20,925 |

TN + FP = 22,500 benign and FN + TP = 22,500 malware for both classifiers, which matches the test split from Step 3.

For reference, a classifier that always predicts one class would get accuracy 0.5 on this balanced test set. Both models are well above that.

## Comparison with the training set

| Classifier | Training accuracy (2014–2016) | Test accuracy (2017–2021 pooled) | Drop |
|------------|------------------------------:|---------------------------------:|-----:|
| `logistic_regression` | 0.9826 | 0.8366 | 0.1460 |
| `random_forest` | 0.9969 | 0.8746 | 0.1223 |

The training accuracy is measured on the same rows the models were fitted on, so it is usually optimistic (but not guaranteed to be higher than the test accuracy). It is only logged, not saved. It is still a useful reference. Both models lose **12–15 accuracy points** on the later years. Step 2 found that the API-call distributions drift away from 2014–2016, and this drop is consistent with that, although the pooled number cannot show *which* years are hardest. That is Step 6.

## Error analysis

| Classifier | Errors (FP + FN) | Specificity (benign recall) | False-positive rate | False-negative rate | Share predicted malware |
|------------|-----------------:|----------------------------:|--------------------:|--------------------:|------------------------:|
| `logistic_regression` | 7,354 | 0.8003 | 0.1997 | 0.1272 | 0.5363 |
| `random_forest` | 5,643 | 0.8192 | 0.1808 | 0.0700 | 0.5554 |

- **Random Forest is better on every metric.** It is 3.8 points more accurate than Logistic Regression and makes 1,711 fewer errors. The biggest gain is in recall (0.930 vs. 0.873): it misses 1,575 malware apps instead of 2,861.
- **Both models lean toward "malware" on the later years.** They predict malware for 54–56% of the test rows, although exactly 50% are malware. As a result, both have more false positives than false negatives, and precision (0.81–0.84) is below recall (0.87–0.93). One possible reading is that newer benign apps use API calls that, in 2014–2016, were more typical of malware. This is a hypothesis only; Step 6 will show whether it holds year by year.
- **Why precision, recall and F1 are reported.** The assignment notes that malware detection is often imbalanced. This test set is balanced, so accuracy is not misleading here, but the extra metrics still show the trade-off above (more false alarms than missed malware), which accuracy alone hides.

## Caveat: the pooled score is weighted toward 2017–2018

2017 and 2018 have 18,000 test rows each, and 2019, 2020 and 2021 have 3,000 each. So **80% of the pooled test rows (36,000 of 45,000) come from 2017–2018**, the years closest to the training data. The pooled accuracy is therefore mostly a 2017–2018 number and can hide a larger drop in 2019–2021. Step 6 reports the metrics per year.

## How the evaluation works

1. **Metrics (`src/metrics.py`).** `compute_metrics(y_true, y_pred)` returns `accuracy`, `precision`, `recall` and `f1` with `pos_label=1` and `zero_division=0`, so a model that never predicts malware gets 0 instead of a crash. `confusion_counts(y_true, y_pred)` returns `tn`, `fp`, `fn`, `tp` with `labels=[0, 1]`, so the matrix is always 2 × 2. Both raise `ValueError` on empty or mismatched inputs. The module imports nothing from `src` (P2), so Steps 6 and 7 can reuse the same definitions.
2. **Evaluation (`src/evaluation.py`).** `evaluate_overall(models, X_test, y_test)` calls only `predict` on each fitted pipeline and returns one row per classifier with the columns `classifier`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`. `save_table(df, path)` writes the CSV and creates the folder.
3. **Pipeline (`run_evaluation` in `src/main.py`).** Logs each model's training-set accuracy, calls `evaluate_overall` on the pooled test rows, logs the table and saves `results/step5_overall_metrics.csv`.

## Leakage check

- The test rows only go through `predict` on pipelines that were already fitted on 2014–2016. The `StandardScaler` inside each pipeline applies the **training-year** means and standard deviations to the test rows; it is never refitted.
- No test result is fed back into the models, the features or the hyperparameters, which were fixed in Step 4 before any test score existed.
- `main` re-checks that the training and test years are disjoint (guard 1) before Step 4, and Step 5 uses the same `X_test`/`y_test` built from the Step 3 split.

## Output files

- `results/step5_overall_metrics.csv`: one row per classifier, columns `classifier, n_rows, accuracy, precision, recall, f1, tn, fp, fn, tp` (`results/` is gitignored and recreated by `python -m src.main --skip-drift`).

## Tests

The existing test suite (`python -m pytest tests/ -q`) passes after this step: 214 passed, 1 skipped. The Step 5 tests themselves are written separately by the tester (`tests/test_step5_evaluation.py`, `tests/step5_test_log.md`).

## Fixes after review

`reviews/step5_review.md` had four Low comments. The student accepted 1, 2 and 4 and rejected 3 (a blank-line style nit), so 3 was not applied. Each accepted fix has its own commit:

| Comment | Fix | Commit |
|---------|-----|--------|
| 1 | `src/metrics.py`: new `_check_labels`, called by `compute_metrics` and `confusion_counts`. It raises `ValueError` if `y_true` or `y_pred` holds a label outside {0, 1}, instead of letting `confusion_matrix(labels=[0, 1])` silently drop those rows. | `68a3a3d` |
| 2 | `src/main.py`, `run_evaluation`: the training accuracy is now `compute_metrics(y_train, pipeline.predict(X_train))["accuracy"]`, so it gets the same length and label checks. The comment (and this report) no longer call it an upper bound. | `2d7a4e6` |
| 4 | `src/main.py`, `run_evaluation`: `models` is typed `Mapping[str, Pipeline]`, matching `evaluate_overall` and PLAN.md. | `9934ef8` |

No function signature (other than the type hint in comment 4) or output CSV column changed. After the fixes, `python -m src.main --skip-drift` gives the same numbers as above (training accuracy 0.9826 / 0.9969; test accuracy 0.8366 / 0.8746), and `python -m pytest tests/ -q` gives 237 passed, 1 skipped.
