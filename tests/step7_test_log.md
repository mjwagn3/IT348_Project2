# Step 7 Test Log: Sustainable ML Approach

- Tester transcript: transcripts/37_2026-11-01_tester_step7.md
- Tester transcript (update for the revised incremental design): transcripts/39_2026-11-01_tester_step7.md

## Tests written (tester)

One row per test function.

| Test | What it checks (from the assignment or plan) |
| --- | --- |
| `test_assert_trained_before_rejects_same_or_later_years` | Guard 8: `ValueError` for `([2016, 2017], 2017)`, `([2018], 2017)`, `([], 2017)` and a training year after the eval year (PLAN Step 7 tests). |
| `test_assert_trained_before_accepts_earlier_years` | Guard 8 passes for `([2014, 2015, 2016], 2017)` and other strictly earlier year sets. |
| `test_result_columns_and_approach_names` | Every approach returns exactly the planned columns; approach names `static`, `retrain_expanding`, `retrain_window3`, `incremental`; one row per (approach, classifier, eval year); incremental and its static baseline use classifier `sgd`. |
| `test_every_row_trained_only_on_earlier_years` | For every output row of every approach, every year in `train_years` is less than `eval_year`; `n_train_rows` / `n_eval_rows` match those years; metrics are in [0, 1]. |
| `test_expanding_and_sliding_window_years` | Expanding window trains on `first_train_year … Y−1`; `window=3` trains on exactly the 3 years ending at `Y−1`. |
| `test_expanding_first_year_equals_static` | For `Y = 2017` the expanding window equals the static model (PLAN Step 7). |
| `test_static_spy_fits_once_per_classifier_on_train_years_only` | Spy on `Pipeline.fit`/`predict`: the static model is fitted exactly once per classifier, only on 2014–2016 rows, is never refitted after it starts scoring, and scores every eval year (baseline never updated). |
| `test_retraining_spy_never_sees_eval_year` | Spy: for expanding, `window=3` and `window=1`, every pipeline that predicts year Y was fitted only on rows of years < Y. |
| `test_retraining_uses_newer_data_with_new_pipeline_each_year` | Spy: the model for Y was fitted on exactly the planned window, which includes Y−1 (newer data used), and every eval year/classifier gets a new pipeline object. |
| `test_each_retraining_has_new_scaler_fitted_on_its_window` | Each retraining's scaler `mean_` equals the feature mean over that window's years only (new scaler per retraining, no test-year rows). |
| `test_incremental_spy_scores_year_before_updating_on_it` | Updated (session 39) to the revised PLAN Step 7 design: spy on `StandardScaler.partial_fit`/`transform` and `SGDClassifier.partial_fit`/`predict`. The scaler is (partial_)fitted only on the initial years, all before the first prediction, and never again (frozen); its `mean_` when scaling every eval year equals the initial-years mean. Both models score each Y before any SGD `partial_fit` on Y; the learner is `partial_fit` on each eval year except the last before it scores the next year; there is no update after the last eval year; initial SGD training uses exactly the initial years. |
| `test_incremental_baseline_never_updated_and_learner_updated` | Spy: exactly two SGD models score; the static SGD baseline is never `partial_fit` after it starts scoring, and the incremental SGD is `partial_fit` on each scored year. |
| `test_retraining_result_depends_on_previous_year_static_does_not` | Behaviour: flipping the labels of 2017 changes the retrained (`window=1`) model's 2018 result (newer data used) but leaves the static model's 2018 result unchanged. |
| `test_incremental_result_depends_on_previous_year_baseline_does_not` | Behaviour: flipping 2017 labels changes the incremental learner's 2018 accuracy (`partial_fit` used) but leaves the static SGD baseline's 2018 row unchanged. |
| `test_incremental_prediction_independent_of_future_years` | The incremental results for 2017–2018 are the same whether 2019 is absent, present, or replaced with drifted data. |
| `test_retraining_prediction_independent_of_future_years` | Changing 2018–2019 data does not change the retrained model's 2017 result. |
| `test_results_reproducible` | Incremental learning and retraining give identical results on repeated runs with `RANDOM_STATE`. |
| `test_retraining_rejects_eval_year_without_earlier_years` | Retraining raises `ValueError` when an eval year has no earlier training year. |
| `test_static_rejects_eval_year_inside_training_years` | Static evaluation raises `ValueError` when an eval year is not after the training years. |
| `test_incremental_rejects_eval_year_not_after_initial_years` | Incremental learning raises `ValueError` when an eval year is not after the initial years. |
| `test_incremental_rejects_gap_in_eval_years` | New (session 39): `ValueError` when eval years have a gap or do not start right after the initial years (`[2017, 2019]`, `[2018, 2019]`, `[2018]`) (PLAN Step 7 decisions, review comment 1). |
| `test_incremental_accepts_consecutive_eval_years` | New (session 39): consecutive eval years starting right after the initial years are accepted and all scored. |
| `test_sliding_window_approach_name_follows_window` | New (session 39): sliding-window retraining with `window=k` (1, 2, 3) is named `retrain_window<k>` and trains on the k years ending at Y−1; the expanding window is `retrain_expanding`. |
| `test_compare_approaches_and_gain_tables` | `compare_approaches` has index eval years + `"mean"`, one `<approach>/<classifier>` column per series, static first, unweighted mean; `accuracy_gain_vs_static` = accuracy − same-classifier static accuracy, no static rows. |
| `test_real_results_cover_all_approaches_and_years` | Real data (`results/step7_sustainable_results.csv`): static, expanding and window-3 for both classifiers plus static/incremental SGD, each with eval years 2017–2021. |
| `test_real_every_row_trained_before_eval_year` | Real data: every row's `train_years` < `eval_year`; `n_train_rows` and `n_eval_rows` match the verified per-year sizes. |
| `test_real_row_counts_per_approach` | Real data: static always 54,000 rows on 2014–2016; expanding and incremental 54,000 / 72,000 / 90,000 / 93,000 / 96,000; window-3 uses Y−3…Y−1. |
| `test_real_static_matches_step6` | Real data: static accuracies equal the Step 6 per-year accuracies for both classifiers (within 1e-9). |
| `test_real_updated_models_differ_from_static_after_first_year` | Real data: updated models equal static in 2017 and differ in at least one later year (they really use the newer data). |
| `test_real_comparison_table_matches_results` | Real data: `results/step7_comparison.csv` matches the long results and its `mean` row is the mean over 2017–2021. |

## Failures and decisions (student)

One row per failing test. Decision is "Accepted" (the test is right; the builder fixes the code) or "Rejected" (the test is wrong; the tester fixes the test). Add the commit with the fix.

| Test | Cause | Decision | Fixed in commit |
| --- | --- | --- | --- |
| `test_incremental_spy_scores_year_before_updating_on_it` (Run 2) | The test expects the incremental learner's scaler to be `partial_fit` on every eval year and the SGD model to be updated after the last eval year. Both behaviours were removed on purpose by my accepted review comments 3 (frozen scaler, 6f7f802) and 2 (no update after the last year, 8cccf11). The code matches my decisions; the test describes the old design. | Rejected (the test is wrong; the tester updates it to the new design, still checking that no year is used before it is scored) | 505d08d (test updated; Run 3 passed) |

## Runs (added by `python harness.py test N`; do not edit)

### Run 1: PASSED

- Time: 2026-11-01T15:04:31-06:00
- Commit: de29fbf
- Result: 36 passed in 5.86s
- Files: test_step7_sustainable.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 36 items

tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years0-2017] PASSED [  2%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years1-2017] PASSED [  5%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years2-2017] PASSED [  8%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years3-2019] PASSED [ 11%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years0-2017] PASSED [ 13%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years1-2017] PASSED [ 16%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years2-2019] PASSED [ 19%]
tests/test_step7_sustainable.py::test_result_columns_and_approach_names PASSED [ 22%]
tests/test_step7_sustainable.py::test_every_row_trained_only_on_earlier_years PASSED [ 25%]
tests/test_step7_sustainable.py::test_expanding_and_sliding_window_years PASSED [ 27%]
tests/test_step7_sustainable.py::test_expanding_first_year_equals_static PASSED [ 30%]
tests/test_step7_sustainable.py::test_static_spy_fits_once_per_classifier_on_train_years_only PASSED [ 33%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[None] PASSED [ 36%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[3] PASSED [ 38%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[1] PASSED [ 41%]
tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[None] PASSED [ 44%]
tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[3] PASSED [ 47%]
tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[None] PASSED [ 50%]
tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[3] PASSED [ 52%]
tests/test_step7_sustainable.py::test_incremental_spy_scores_year_before_updating_on_it PASSED [ 55%]
tests/test_step7_sustainable.py::test_incremental_baseline_never_updated_and_learner_updated PASSED [ 58%]
tests/test_step7_sustainable.py::test_retraining_result_depends_on_previous_year_static_does_not PASSED [ 61%]
tests/test_step7_sustainable.py::test_incremental_result_depends_on_previous_year_baseline_does_not PASSED [ 63%]
tests/test_step7_sustainable.py::test_incremental_prediction_independent_of_future_years PASSED [ 66%]
tests/test_step7_sustainable.py::test_retraining_prediction_independent_of_future_years PASSED [ 69%]
tests/test_step7_sustainable.py::test_results_reproducible PASSED        [ 72%]
tests/test_step7_sustainable.py::test_retraining_rejects_eval_year_without_earlier_years PASSED [ 75%]
tests/test_step7_sustainable.py::test_static_rejects_eval_year_inside_training_years PASSED [ 77%]
tests/test_step7_sustainable.py::test_incremental_rejects_eval_year_not_after_initial_years PASSED [ 80%]
tests/test_step7_sustainable.py::test_compare_approaches_and_gain_tables PASSED [ 83%]
tests/test_step7_sustainable.py::test_real_results_cover_all_approaches_and_years PASSED [ 86%]
tests/test_step7_sustainable.py::test_real_every_row_trained_before_eval_year PASSED [ 88%]
tests/test_step7_sustainable.py::test_real_row_counts_per_approach PASSED [ 91%]
tests/test_step7_sustainable.py::test_real_static_matches_step6 PASSED   [ 94%]
tests/test_step7_sustainable.py::test_real_updated_models_differ_from_static_after_first_year PASSED [ 97%]
tests/test_step7_sustainable.py::test_real_comparison_table_matches_results PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years0-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years1-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years2-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years3-2019]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years0-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years1-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years2-2019]
PASSED tests/test_step7_sustainable.py::test_result_columns_and_approach_names
PASSED tests/test_step7_sustainable.py::test_every_row_trained_only_on_earlier_years
PASSED tests/test_step7_sustainable.py::test_expanding_and_sliding_window_years
PASSED tests/test_step7_sustainable.py::test_expanding_first_year_equals_static
PASSED tests/test_step7_sustainable.py::test_static_spy_fits_once_per_classifier_on_train_years_only
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[None]
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[3]
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[1]
PASSED tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[None]
PASSED tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[3]
PASSED tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[None]
PASSED tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[3]
PASSED tests/test_step7_sustainable.py::test_incremental_spy_scores_year_before_updating_on_it
PASSED tests/test_step7_sustainable.py::test_incremental_baseline_never_updated_and_learner_updated
PASSED tests/test_step7_sustainable.py::test_retraining_result_depends_on_previous_year_static_does_not
PASSED tests/test_step7_sustainable.py::test_incremental_result_depends_on_previous_year_baseline_does_not
PASSED tests/test_step7_sustainable.py::test_incremental_prediction_independent_of_future_years
PASSED tests/test_step7_sustainable.py::test_retraining_prediction_independent_of_future_years
PASSED tests/test_step7_sustainable.py::test_results_reproducible
PASSED tests/test_step7_sustainable.py::test_retraining_rejects_eval_year_without_earlier_years
PASSED tests/test_step7_sustainable.py::test_static_rejects_eval_year_inside_training_years
PASSED tests/test_step7_sustainable.py::test_incremental_rejects_eval_year_not_after_initial_years
PASSED tests/test_step7_sustainable.py::test_compare_approaches_and_gain_tables
PASSED tests/test_step7_sustainable.py::test_real_results_cover_all_approaches_and_years
PASSED tests/test_step7_sustainable.py::test_real_every_row_trained_before_eval_year
PASSED tests/test_step7_sustainable.py::test_real_row_counts_per_approach
PASSED tests/test_step7_sustainable.py::test_real_static_matches_step6
PASSED tests/test_step7_sustainable.py::test_real_updated_models_differ_from_static_after_first_year
PASSED tests/test_step7_sustainable.py::test_real_comparison_table_matches_results
============================= 36 passed in 5.86s ==============================
```

### Run 2: FAILED

- Time: 2026-11-01T15:20:55-06:00
- Commit: 39be68d
- Result: 1 failed, 35 passed in 6.31s
- Files: test_step7_sustainable.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 36 items

tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years0-2017] PASSED [  2%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years1-2017] PASSED [  5%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years2-2017] PASSED [  8%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years3-2019] PASSED [ 11%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years0-2017] PASSED [ 13%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years1-2017] PASSED [ 16%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years2-2019] PASSED [ 19%]
tests/test_step7_sustainable.py::test_result_columns_and_approach_names PASSED [ 22%]
tests/test_step7_sustainable.py::test_every_row_trained_only_on_earlier_years PASSED [ 25%]
tests/test_step7_sustainable.py::test_expanding_and_sliding_window_years PASSED [ 27%]
tests/test_step7_sustainable.py::test_expanding_first_year_equals_static PASSED [ 30%]
tests/test_step7_sustainable.py::test_static_spy_fits_once_per_classifier_on_train_years_only PASSED [ 33%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[None] PASSED [ 36%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[3] PASSED [ 38%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[1] PASSED [ 41%]
tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[None] PASSED [ 44%]
tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[3] PASSED [ 47%]
tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[None] PASSED [ 50%]
tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[3] PASSED [ 52%]
tests/test_step7_sustainable.py::test_incremental_spy_scores_year_before_updating_on_it FAILED [ 55%]
tests/test_step7_sustainable.py::test_incremental_baseline_never_updated_and_learner_updated PASSED [ 58%]
tests/test_step7_sustainable.py::test_retraining_result_depends_on_previous_year_static_does_not PASSED [ 61%]
tests/test_step7_sustainable.py::test_incremental_result_depends_on_previous_year_baseline_does_not PASSED [ 63%]
tests/test_step7_sustainable.py::test_incremental_prediction_independent_of_future_years PASSED [ 66%]
tests/test_step7_sustainable.py::test_retraining_prediction_independent_of_future_years PASSED [ 69%]
tests/test_step7_sustainable.py::test_results_reproducible PASSED        [ 72%]
tests/test_step7_sustainable.py::test_retraining_rejects_eval_year_without_earlier_years PASSED [ 75%]
tests/test_step7_sustainable.py::test_static_rejects_eval_year_inside_training_years PASSED [ 77%]
tests/test_step7_sustainable.py::test_incremental_rejects_eval_year_not_after_initial_years PASSED [ 80%]
tests/test_step7_sustainable.py::test_compare_approaches_and_gain_tables PASSED [ 83%]
tests/test_step7_sustainable.py::test_real_results_cover_all_approaches_and_years PASSED [ 86%]
tests/test_step7_sustainable.py::test_real_every_row_trained_before_eval_year PASSED [ 88%]
tests/test_step7_sustainable.py::test_real_row_counts_per_approach PASSED [ 91%]
tests/test_step7_sustainable.py::test_real_static_matches_step6 PASSED   [ 94%]
tests/test_step7_sustainable.py::test_real_updated_models_differ_from_static_after_first_year PASSED [ 97%]
tests/test_step7_sustainable.py::test_real_comparison_table_matches_results PASSED [100%]

================================== FAILURES ===================================
___________ test_incremental_spy_scores_year_before_updating_on_it ____________

incremental_spy = [('scaler_partial_fit', StandardScaler(), {2014}), ('scaler_partial_fit', StandardScaler(), {2015}), ('scaler_partial_...al_fit', SGDClassifier(loss='log_loss', random_state=42), {2014}), ('scaler_transform', StandardScaler(), {2015}), ...]

    def test_incremental_spy_scores_year_before_updating_on_it(incremental_spy):
        df = make_df()
        incremental_learning(df, TRAIN_YEARS, EVAL_YEARS)
        events = incremental_spy
        # Scaler: the first partial_fit containing Y comes after Y was transformed
        # for scoring by both models, and partial_fit never mixes in later years.
        for Y in EVAL_YEARS:
            pf_idx = [i for i, (k, _, ys) in enumerate(events) if k == "scaler_partial_fit" and Y in ys]
            tr_idx = [i for i, (k, _, ys) in enumerate(events) if k == "scaler_transform" and Y in ys]
>           assert pf_idx, f"scaler never partial_fit on {Y}"
E           AssertionError: scaler never partial_fit on 2017
E           assert []

tests\test_step7_sustainable.py:362: AssertionError
=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years0-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years1-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years2-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years3-2019]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years0-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years1-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years2-2019]
PASSED tests/test_step7_sustainable.py::test_result_columns_and_approach_names
PASSED tests/test_step7_sustainable.py::test_every_row_trained_only_on_earlier_years
PASSED tests/test_step7_sustainable.py::test_expanding_and_sliding_window_years
PASSED tests/test_step7_sustainable.py::test_expanding_first_year_equals_static
PASSED tests/test_step7_sustainable.py::test_static_spy_fits_once_per_classifier_on_train_years_only
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[None]
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[3]
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[1]
PASSED tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[None]
PASSED tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[3]
PASSED tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[None]
PASSED tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[3]
PASSED tests/test_step7_sustainable.py::test_incremental_baseline_never_updated_and_learner_updated
PASSED tests/test_step7_sustainable.py::test_retraining_result_depends_on_previous_year_static_does_not
PASSED tests/test_step7_sustainable.py::test_incremental_result_depends_on_previous_year_baseline_does_not
PASSED tests/test_step7_sustainable.py::test_incremental_prediction_independent_of_future_years
PASSED tests/test_step7_sustainable.py::test_retraining_prediction_independent_of_future_years
PASSED tests/test_step7_sustainable.py::test_results_reproducible
PASSED tests/test_step7_sustainable.py::test_retraining_rejects_eval_year_without_earlier_years
PASSED tests/test_step7_sustainable.py::test_static_rejects_eval_year_inside_training_years
PASSED tests/test_step7_sustainable.py::test_incremental_rejects_eval_year_not_after_initial_years
PASSED tests/test_step7_sustainable.py::test_compare_approaches_and_gain_tables
PASSED tests/test_step7_sustainable.py::test_real_results_cover_all_approaches_and_years
PASSED tests/test_step7_sustainable.py::test_real_every_row_trained_before_eval_year
PASSED tests/test_step7_sustainable.py::test_real_row_counts_per_approach
PASSED tests/test_step7_sustainable.py::test_real_static_matches_step6
PASSED tests/test_step7_sustainable.py::test_real_updated_models_differ_from_static_after_first_year
PASSED tests/test_step7_sustainable.py::test_real_comparison_table_matches_results
FAILED tests/test_step7_sustainable.py::test_incremental_spy_scores_year_before_updating_on_it
======================== 1 failed, 35 passed in 6.31s =========================
```

### Run 3: PASSED

- Time: 2026-11-01T15:23:52-06:00
- Commit: d1b908e
- Result: 43 passed in 6.54s
- Files: test_step7_sustainable.py

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\micha\AppData\Local\Programs\Python\Python312\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\micha\IT348_Project2
configfile: pytest.ini
plugins: anyio-4.15.1
collecting ... collected 43 items

tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years0-2017] PASSED [  2%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years1-2017] PASSED [  4%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years2-2017] PASSED [  6%]
tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years3-2019] PASSED [  9%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years0-2017] PASSED [ 11%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years1-2017] PASSED [ 13%]
tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years2-2019] PASSED [ 16%]
tests/test_step7_sustainable.py::test_result_columns_and_approach_names PASSED [ 18%]
tests/test_step7_sustainable.py::test_every_row_trained_only_on_earlier_years PASSED [ 20%]
tests/test_step7_sustainable.py::test_expanding_and_sliding_window_years PASSED [ 23%]
tests/test_step7_sustainable.py::test_expanding_first_year_equals_static PASSED [ 25%]
tests/test_step7_sustainable.py::test_static_spy_fits_once_per_classifier_on_train_years_only PASSED [ 27%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[None] PASSED [ 30%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[3] PASSED [ 32%]
tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[1] PASSED [ 34%]
tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[None] PASSED [ 37%]
tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[3] PASSED [ 39%]
tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[None] PASSED [ 41%]
tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[3] PASSED [ 44%]
tests/test_step7_sustainable.py::test_incremental_spy_scores_year_before_updating_on_it PASSED [ 46%]
tests/test_step7_sustainable.py::test_incremental_baseline_never_updated_and_learner_updated PASSED [ 48%]
tests/test_step7_sustainable.py::test_retraining_result_depends_on_previous_year_static_does_not PASSED [ 51%]
tests/test_step7_sustainable.py::test_incremental_result_depends_on_previous_year_baseline_does_not PASSED [ 53%]
tests/test_step7_sustainable.py::test_incremental_prediction_independent_of_future_years PASSED [ 55%]
tests/test_step7_sustainable.py::test_retraining_prediction_independent_of_future_years PASSED [ 58%]
tests/test_step7_sustainable.py::test_results_reproducible PASSED        [ 60%]
tests/test_step7_sustainable.py::test_retraining_rejects_eval_year_without_earlier_years PASSED [ 62%]
tests/test_step7_sustainable.py::test_static_rejects_eval_year_inside_training_years PASSED [ 65%]
tests/test_step7_sustainable.py::test_incremental_rejects_eval_year_not_after_initial_years PASSED [ 67%]
tests/test_step7_sustainable.py::test_incremental_rejects_gap_in_eval_years[eval_years0] PASSED [ 69%]
tests/test_step7_sustainable.py::test_incremental_rejects_gap_in_eval_years[eval_years1] PASSED [ 72%]
tests/test_step7_sustainable.py::test_incremental_rejects_gap_in_eval_years[eval_years2] PASSED [ 74%]
tests/test_step7_sustainable.py::test_incremental_accepts_consecutive_eval_years PASSED [ 76%]
tests/test_step7_sustainable.py::test_sliding_window_approach_name_follows_window[1] PASSED [ 79%]
tests/test_step7_sustainable.py::test_sliding_window_approach_name_follows_window[2] PASSED [ 81%]
tests/test_step7_sustainable.py::test_sliding_window_approach_name_follows_window[3] PASSED [ 83%]
tests/test_step7_sustainable.py::test_compare_approaches_and_gain_tables PASSED [ 86%]
tests/test_step7_sustainable.py::test_real_results_cover_all_approaches_and_years PASSED [ 88%]
tests/test_step7_sustainable.py::test_real_every_row_trained_before_eval_year PASSED [ 90%]
tests/test_step7_sustainable.py::test_real_row_counts_per_approach PASSED [ 93%]
tests/test_step7_sustainable.py::test_real_static_matches_step6 PASSED   [ 95%]
tests/test_step7_sustainable.py::test_real_updated_models_differ_from_static_after_first_year PASSED [ 97%]
tests/test_step7_sustainable.py::test_real_comparison_table_matches_results PASSED [100%]

=================================== PASSES ====================================
=========================== short test summary info ===========================
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years0-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years1-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years2-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_rejects_same_or_later_years[train_years3-2019]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years0-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years1-2017]
PASSED tests/test_step7_sustainable.py::test_assert_trained_before_accepts_earlier_years[train_years2-2019]
PASSED tests/test_step7_sustainable.py::test_result_columns_and_approach_names
PASSED tests/test_step7_sustainable.py::test_every_row_trained_only_on_earlier_years
PASSED tests/test_step7_sustainable.py::test_expanding_and_sliding_window_years
PASSED tests/test_step7_sustainable.py::test_expanding_first_year_equals_static
PASSED tests/test_step7_sustainable.py::test_static_spy_fits_once_per_classifier_on_train_years_only
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[None]
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[3]
PASSED tests/test_step7_sustainable.py::test_retraining_spy_never_sees_eval_year[1]
PASSED tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[None]
PASSED tests/test_step7_sustainable.py::test_retraining_uses_newer_data_with_new_pipeline_each_year[3]
PASSED tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[None]
PASSED tests/test_step7_sustainable.py::test_each_retraining_has_new_scaler_fitted_on_its_window[3]
PASSED tests/test_step7_sustainable.py::test_incremental_spy_scores_year_before_updating_on_it
PASSED tests/test_step7_sustainable.py::test_incremental_baseline_never_updated_and_learner_updated
PASSED tests/test_step7_sustainable.py::test_retraining_result_depends_on_previous_year_static_does_not
PASSED tests/test_step7_sustainable.py::test_incremental_result_depends_on_previous_year_baseline_does_not
PASSED tests/test_step7_sustainable.py::test_incremental_prediction_independent_of_future_years
PASSED tests/test_step7_sustainable.py::test_retraining_prediction_independent_of_future_years
PASSED tests/test_step7_sustainable.py::test_results_reproducible
PASSED tests/test_step7_sustainable.py::test_retraining_rejects_eval_year_without_earlier_years
PASSED tests/test_step7_sustainable.py::test_static_rejects_eval_year_inside_training_years
PASSED tests/test_step7_sustainable.py::test_incremental_rejects_eval_year_not_after_initial_years
PASSED tests/test_step7_sustainable.py::test_incremental_rejects_gap_in_eval_years[eval_years0]
PASSED tests/test_step7_sustainable.py::test_incremental_rejects_gap_in_eval_years[eval_years1]
PASSED tests/test_step7_sustainable.py::test_incremental_rejects_gap_in_eval_years[eval_years2]
PASSED tests/test_step7_sustainable.py::test_incremental_accepts_consecutive_eval_years
PASSED tests/test_step7_sustainable.py::test_sliding_window_approach_name_follows_window[1]
PASSED tests/test_step7_sustainable.py::test_sliding_window_approach_name_follows_window[2]
PASSED tests/test_step7_sustainable.py::test_sliding_window_approach_name_follows_window[3]
PASSED tests/test_step7_sustainable.py::test_compare_approaches_and_gain_tables
PASSED tests/test_step7_sustainable.py::test_real_results_cover_all_approaches_and_years
PASSED tests/test_step7_sustainable.py::test_real_every_row_trained_before_eval_year
PASSED tests/test_step7_sustainable.py::test_real_row_counts_per_approach
PASSED tests/test_step7_sustainable.py::test_real_static_matches_step6
PASSED tests/test_step7_sustainable.py::test_real_updated_models_differ_from_static_after_first_year
PASSED tests/test_step7_sustainable.py::test_real_comparison_table_matches_results
============================= 43 passed in 6.54s ==============================
```
