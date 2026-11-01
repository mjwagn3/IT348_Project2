# Report: A Sustainable Malware Detection System (one page)

Written by the student, using the results in docs/. Claude (the lead session's assistant) drafted it from those results, and I reviewed and edited it.

## Problem

The dataset holds API-call counts (1,848 features) for balanced benign and malware Android apps from 2014 to 2021. It drifts strongly over time (`docs/step2_drift_analysis.md`). A Kolmogorov–Smirnov test per feature shows that the gap between the 2014–2016 training data and each later year grows every year. The mean KS statistic over tested features rises from 0.031 (2017) to 0.076 (2021), and the number of features with KS > 0.1 triples (103 → 314). The drifting features also change over the years. New Android APIs (e.g. the `CancellationSignal` overloads of `ContentResolver.query`) appear from 2019 on, and apps call generic APIs far more often (e.g. `String.valueOf` averages 77 calls per app in 2014–2016 and 579 in 2021). 755 of the 1,848 features are never used in the training years at all, so a model trained on 2014–2016 cannot learn from them.

## What we tried

- **Classifiers** (`docs/step4_models.md`): Logistic Regression and Random Forest (100 trees), each in a `StandardScaler` pipeline fitted on the training years only, with `random_state = 42`.
- **Static baseline** (`docs/step5_evaluation.md`, `docs/step6_test_results.md`): trained once on 2014–2016 and never updated, then tested on each year from 2017 to 2021.
- **Sustainable approaches** (`docs/step7_sustainable_approach.md`): before testing year *Y*, (1) retrain on all years before *Y* (expanding window), (2) retrain on only the last 3 years (sliding window), or (3) update an `SGDClassifier` incrementally with `partial_fit` on each new year. Each approach is compared with its own never-updated model. A model tested on year *Y* has only seen years before *Y*, and the code checks this before every evaluation.

## Results

Accuracy per test year (`results/step7_comparison.csv`; chart in `results/step7_accuracy_by_year.png`):

| Year | Static RF | Expanding RF | 3-year window RF | Static SGD | Incremental SGD |
|---|---|---|---|---|---|
| 2017 | 0.958 | 0.958 | 0.958 | 0.888 | 0.888 |
| 2018 | 0.943 | 0.963 | 0.962 | 0.904 | 0.896 |
| 2019 | 0.583 | 0.563 | 0.564 | 0.616 | 0.624 |
| 2020 | 0.562 | 0.932 | **0.942** | 0.607 | 0.921 |
| 2021 | 0.570 | **0.939** | 0.931 | 0.605 | 0.729 |
| **Mean** | 0.723 | 0.871 | **0.871** | 0.724 | 0.812 |

- **The never-updated model fails suddenly.** It drops from about 0.95 to about 0.57 in 2019 and stays there. From 2019 on it labels over 90% of apps as malware, so almost every benign app is misclassified (Logistic Regression behaves the same way: 0.90 to 0.54).
- **Yearly retraining recovers almost all of the loss** in 2020–2021 (+0.36 to +0.38). The 3-year window matches the expanding window for Random Forest while fitting 225,000 rows instead of 405,000 (24 s vs. 45 s of fit time).
- **No approach saves 2019.** It is the first year after the shift, and every model was trained before the shift happened. Retraining fixes the problem one year late.
- **Incremental learning is the cheapest** (about 1 s for four updates), but it is unstable and falls to 0.729 in 2021. Freezing its scaler (my review decision, Step 7 comment 3) did not fix this. The drop comes from the update on the small 2020 year (3,000 rows).

## Recommendation

Deploy a **Random Forest retrained once a year on a sliding 3-year window**. It ties for the best mean accuracy (0.871 vs. 0.723 for the static model), costs about half as much as keeping all history, and forgets apps that no longer look like current ones. Because retraining only reacts a year late (2019), add **drift monitoring** between retrainings:
1. Run the KS test from Step 2 on the incoming apps each month against the current training window.
2. Track the share of apps predicted as malware. A jump far above the expected rate is the 2019 warning sign.
3. Retrain early, with a small set of freshly labeled recent apps, when either signal crosses a threshold.

Incremental learning is not recommended on its own, because it is too unstable on small yearly batches.
