# IT348 Project 2: Project Context

All three agents (builder, reviewer and tester) read this file first. It is the shared source of truth about the project. The full assignment is in `ASSIGNMENT.md`. If this file and `PLAN.md` disagree, this file wins.

## Project goal
Classify Android apps as **malware** or **goodware** using API-call features, with at least two scikit-learn classifiers. Measure how **data drift** across 8 years (2014–2021) hurts performance, and test a **sustainable approach** (periodic retraining or incremental learning) against a model that is never updated.

The work is done in Steps 1–7 of `ASSIGNMENT.md`:
1. Prepare the data
2. Analyze drift (e.g. Kolmogorov–Smirnov test)
3. Preprocess (scaling and the split by year)
4. Train at least two classifiers
5. Evaluate them
6. Predict on the test data, with results per year
7. Try a sustainable approach

## Dataset
- **Location:** `input_data/`, with 16 CSV files. The folder is gitignored. Unzip `input_data.zip` into the project root to recreate it.
- **One row = one app.** The **first column, `apkname`** (the app's package name plus a hash), is an identifier and **must be dropped**.
- The other **1,848 columns** are API-call features: non-negative integer counts, with column names like `Landroid/accounts/AccountManager;.addAccount:(...)`. Every file has the same columns in the same order, and there are no missing values.
- Rows and columns per file, as verified by the project lead on 2026-10-28 with pandas:

| Years      | Rows per file | Rows per year (benign + malware) | Columns in the file | Feature columns after dropping `apkname` |
|------------|---------------|----------------------------------|---------------------|------------------------------------------|
| 2014–2018  | 9,000         | 18,000                           | 1,849               | 1,848                                    |
| 2019–2021  | 1,500         | 3,000                            | 1,849               | 1,848                                    |

> **Note:** `ASSIGNMENT.md` says every file has 1,500 rows. The real files for 2014–2018 have 9,000 rows. Tests must use the verified numbers in this table.

- **Memory:** the full dataset is about 99,000 rows × 1,848 features. Load the features as `int32` or `float32`, not the default `int64`/`float64`.

## Labels in file names
- File-name pattern: `sampled_<year>_<class>_api.csv`, e.g. `sampled_2017_malware_api.csv`.
- Regex: `^sampled_(?P<year>\d{4})_(?P<label>benign|malware)_api\.csv$`
- `benign` means goodware, with target **0**. `malware` has target **1**, the positive class. Each file holds exactly one class, so every year has one benign file and one malware file with the same number of rows, giving balanced classes.
- The year comes **only** from the file name. `label`, `year` and the source file name are metadata and are **never** features.

## Split by year and leakage rules
- The split is by **year**, never random, because the point is to measure drift. Default split: **train on 2014–2016, test on each of 2017–2021 separately.** `PLAN.md` may change this split, but it must record the reason.
- No test-year data may be used in training, scaling or feature selection. Fit the scaler, and anything else that is fitted, on the training years only, then apply it to the test years.
- In Step 7 (retraining or incremental learning), a model evaluated on year *Y* may only have been trained on years **before** *Y*.

## Metrics
- **Accuracy is the primary metric** (the assignment requires it). Also report precision, recall and F1 with malware (1) as the positive class.
- Report metrics per test year as well as overall.

## Folder layout
```
IT348_Project2/
├── AGENTS.md            # this file (shared project context)
├── CLAUDE.md            # pointer: imports AGENTS.md for Claude Code
├── ASSIGNMENT.md        # the assignment text
├── PLAN.md              # the plan for Steps 1–7 (builder)
├── README.md            # tool and model per agent role, workflow, how to run
├── input_data/          # the 16 CSV files (gitignored)
├── src/                 # project code (written only by the builder)
├── tests/               # pytest files + stepN_test_log.md (tester)
├── docs/                # builder reports: step1_data_summary.md ... step7_sustainable_approach.md
├── reviews/             # step0_plan_review.md, stepN_review.md (+ stepN.diff), each ending with a decision log
├── results/             # metrics tables and figures created at runtime
├── transcripts/         # NN_YYYY-MM-DD_<role>_stepN.md, one per agent session
└── .claude/agents/      # builder.md, reviewer.md, tester.md
```

### Required reports for each step
| Step | Builder (`docs/`) | Reviewer (`reviews/`) | Tester (`tests/`) |
|------|-------------------|-----------------------|-------------------|
| 0 | `PLAN.md` | `step0_plan_review.md` | – |
| 1 | `step1_data_summary.md` | `step1_review.md` | `step1_test_log.md` |
| 2 | `step2_drift_analysis.md` | `step2_review.md` | `step2_test_log.md` |
| 3 | `step3_preprocessing.md` | `step3_review.md` | `step3_test_log.md` |
| 4 | `step4_models.md` | `step4_review.md` | `step4_test_log.md` |
| 5 | `step5_evaluation.md` | `step5_review.md` | `step5_test_log.md` |
| 6 | `step6_test_results.md` | `step6_review.md` | `step6_test_log.md` |
| 7 | `step7_sustainable_approach.md` | `step7_review.md` | `step7_test_log.md` |

## Coding conventions
- Python 3.12, using pandas, numpy, scikit-learn, scipy and pytest. Dependencies go in `requirements.txt`.
- Follow PEP 8 and use `snake_case`. Put type hints and a docstring on public functions. Add a comment explaining each major step, as the assignment requires.
- Keep the code in small modules under `src/`. Never hard-code absolute paths; build paths from the project root.
- Use `RANDOM_STATE = 42` everywhere randomness is involved.
- Log shapes and summaries instead of printing large DataFrames.
- **Commits** start with the role that did the work: `[builder]`, `[reviewer]`, `[tester]` or `[student]` (the harness tag for the project lead; commits before the `harness-start` tag used `[lead]`). A commit-msg hook in `hooks/` enforces this. Never squash or rewrite history.

## How to run
```bash
pip install -r requirements.txt
python -m src.main               # runs Steps 1-7, writes results/ (add --skip-drift to skip Step 2)
python -m pytest tests/ -v  # run all tests
```
