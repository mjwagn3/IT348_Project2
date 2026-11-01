# Independent checks of the agents' results

These scripts were written in the lead's (student's) Claude Code session, not by the builder, to check the builder's reported numbers **without using any project code** (they read `input_data/` directly with pandas and scikit-learn). They are not part of the project pipeline. Run each from the project root, e.g. `python verification/check_step5_lr_accuracy.py`.

| Script | Builder's claim | Independent result |
|---|---|---|
| `check_step3_zero_features.py` | 755 of 1,848 features are all zero in 2014-2016 (`docs/step3_preprocessing.md`) | 755 of 1848 |
| `check_step5_lr_accuracy.py` | Logistic Regression on pooled 2017-2021: accuracy 0.8366, F1 0.8423 (`docs/step5_evaluation.md`) | accuracy 0.8366, F1 0.8423, n = 45,000 |
| `check_step6_lr_per_year.py` | LR per-year accuracy 0.9013 / 0.9190 / 0.5557 / 0.5340 / 0.5373 (`docs/step6_test_results.md`) | identical for all 5 years |
| `check_step7_expanding_lr_2020.py` | Expanding-window LR trained on 2014-2019, tested on 2020: 0.897 with 93,000 training rows (`docs/step7_sustainable_approach.md`) | 0.8967, 93,000 rows |

Earlier checks (Steps 0-2) are described in `REFLECTION.md`, question 5.
