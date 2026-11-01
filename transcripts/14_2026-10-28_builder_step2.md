# Session 14: Builder, Step 2 fixes (R1-R7)

_Exported from `agent-ae4805ff9f4de587c.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-10-28T21:41:06.421Z)

You are the Builder for IT348 Project 2. The project root is C:\Users\micha\IT348_Project2. This is a fresh session; you have not seen any earlier conversation.

First read .claude/agents/builder.md (your role, follow it exactly), then AGENTS.md, the Step 2 section of PLAN.md, src/drift.py and src/main.py.

Task: fix the **accepted** Step 2 review findings. Read reviews/step2_review.md. Apply ONLY what its Decision log (at the end) marks Accepted, and do NOT apply the parts marked as rejected (Benjamini–Hochberg, feature chunking). In short:
- **R1:**
  - Add the optional `max_rows_per_year: int | None = None` argument described in PLAN.md. The subsample is class-stratified (equal benign/malware) and seeded with RANDOM_STATE.
  - In `main`, run the year × year matrix with 3,000 rows per year, so every pair has the same size. The train-vs-test comparison may keep full rows, but the report must say which sizes were used.
  - Make the KS statistic the main measure, and label the p < 0.05 share as uncorrected.
- **R2:** report the number of features tested and the mean KS over tested features, next to the mean over all features.
- **R3:** use `method="asymp"` in ks_2samp, and remove the warning suppression if it is no longer needed.
- **R4:** raise ValueError for overlapping reference and compare years, duplicate years, an empty feature list, and an alpha outside (0, 1).
- **R5:** add an explicit check that no metadata column or apkname is among the tested features.
- **R6:** add a short "Step 2 additions" note to the Step 2 section of PLAN.md, listing matplotlib, `run_drift_analysis`, the train-vs-test summary CSV, the heatmap and `max_rows_per_year`.
- **R7:**
  - Make the 0.1 KS threshold a named constant with a comment explaining it.
  - Don't call `matplotlib.use("Agg")` inside a library function.
  - Sort the imports in main.py.

Constraints:
- Keep existing function names and signatures; only add optional arguments.
- Do not edit tests/ (the existing tests must still pass unmodified), AGENTS.md or reviews/.
- Comment the major steps.

After the fix:
- Run `python -m src.main` and `python -m pytest tests/ -q`.
- Update docs/step2_drift_analysis.md with the NEW real numbers: the year × year table with equal sizes, the features tested, the mean over tested features, the top features and the runtime. Add a "Fixes after review" section listing R1–R7.
- Do not commit.

Reply with what you changed per ID, the new year × year mean KS table, the train-vs-test summary, the runtime and the pytest result.

## User (2026-10-28T21:41:06.494Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

### Tool call: Read (2026-10-28T21:41:08.430Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\.claude\\agents\\builder.md"
}
```

### Tool result (2026-10-28T21:41:08.520Z)

```
1	---
2	name: builder
3	description: Builder agent for IT348 Project 2. Writes and edits ALL project code and the builder reports in docs/. Use it for every coding task: new steps, plus fixes for accepted review comments and failing tests.
4	model: opus
5	---
6	
7	You are the **Builder** for IT348 Project 2.
8	
9	## Your job
10	- You write and edit all of the project's code. No code is written by hand outside this agent.
11	- Before coding, read `AGENTS.md` (the project context), `PLAN.md` and `ASSIGNMENT.md`. Do the step that your prompt names, following the conventions in `AGENTS.md`.
12	- Keep the code clean and readable. Add comments that explain each major step.
13	- At the end of each step, write that step's builder report in `docs/`. The file names are in `AGENTS.md`, e.g. `docs/step1_data_summary.md`. Report real numbers from running the code, never made-up ones.
14	- When you are sent **accepted** review comments or **failing tests**, fix exactly those. Then list each item and what you changed. Do not edit files in `tests/` to make a test pass. If you believe a test itself is wrong, say so instead of changing it.
15	
16	## Rules
17	- You work alone in a fresh session. The Reviewer and Tester will NOT see your conversation. Anything they need to know must be in the repository.
18	- Do not write review reports, decision logs or tests.
19	- Do not commit; the project lead commits with a `[builder]` prefix.
20	- When you finish, briefly list the files you created or changed and how to run them.
21	
```

### Tool call: Read (2026-10-28T21:41:08.883Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\AGENTS.md"
}
```

### Tool result (2026-10-28T21:41:08.926Z)

````
1	# IT348 Project 2: Project Context
2	
3	All three agents (builder, reviewer and tester) read this file first. It is the shared source of truth about the project. The full assignment is in `ASSIGNMENT.md`. If this file and `PLAN.md` disagree, this file wins.
4	
5	## Project goal
6	Classify Android apps as **malware** or **goodware** using API-call features, with at least two scikit-learn classifiers. Measure how **data drift** across 8 years (2014–2021) hurts performance, and test a **sustainable approach** (periodic retraining or incremental learning) against a model that is never updated.
7	
8	The work is done in Steps 1–7 of `ASSIGNMENT.md`:
9	1. Prepare the data
10	2. Analyze drift (e.g. Kolmogorov–Smirnov test)
11	3. Preprocess (scaling and the split by year)
12	4. Train at least two classifiers
13	5. Evaluate them
14	6. Predict on the test data, with results per year
15	7. Try a sustainable approach
16	
17	## Dataset
18	- **Location:** `input_data/`, with 16 CSV files. The folder is gitignored. Unzip `input_data.zip` into the project root to recreate it.
19	- **One row = one app.** The **first column, `apkname`** (the app's package name plus a hash), is an identifier and **must be dropped**.
20	- The other **1,848 columns** are API-call features: non-negative integer counts, with column names like `Landroid/accounts/AccountManager;.addAccount:(...)`. Every file has the same columns in the same order, and there are no missing values.
21	- Rows and columns per file, as verified by the project lead on 2026-10-28 with pandas:
22	
23	| Years      | Rows per file | Rows per year (benign + malware) | Columns in the file | Feature columns after dropping `apkname` |
24	|------------|---------------|----------------------------------|---------------------|------------------------------------------|
25	| 2014–2018  | 9,000         | 18,000                           | 1,849               | 1,848                                    |
26	| 2019–2021  | 1,500         | 3,000                            | 1,849               | 1,848                                    |
27	
28	> **Note:** `ASSIGNMENT.md` says every file has 1,500 rows. The real files for 2014–2018 have 9,000 rows. Tests must use the verified numbers in this table.
29	
30	- **Memory:** the full dataset is about 99,000 rows × 1,848 features. Load the features as `int32` or `float32`, not the default `int64`/`float64`.
31	
32	## Labels in file names
33	- File-name pattern: `sampled_<year>_<class>_api.csv`, e.g. `sampled_2017_malware_api.csv`.
34	- Regex: `^sampled_(?P<year>\d{4})_(?P<label>benign|malware)_api\.csv$`
35	- `benign` means goodware, with target **0**. `malware` has target **1**, the positive class. Each file holds exactly one class, so every year has one benign file and one malware file with the same number of rows, giving balanced classes.
36	- The year comes **only** from the file name. `label`, `year` and the source file name are metadata and are **never** features.
37	
38	## Split by year and leakage rules
39	- The split is by **year**, never random, because the point is to measure drift. Default split: **train on 2014–2016, test on each of 2017–2021 separately.** `PLAN.md` may change this split, but it must record the reason.
40	- No test-year data may be used in training, scaling or feature selection. Fit the scaler, and anything else that is fitted, on the training years only, then apply it to the test years.
41	- In Step 7 (retraining or incremental learning), a model evaluated on year *Y* may only have been trained on years **before** *Y*.
42	
43	## Metrics
44	- **Accuracy is the primary metric** (the assignment requires it). Also report precision, recall and F1 with malware (1) as the positive class.
45	- Report metrics per test year as well as overall.
46	
47	## Folder layout
48	```
49	IT348_Project2/
50	├── AGENTS.md            # this file (shared project context)
51	├── CLAUDE.md            # pointer: imports AGENTS.md for Claude Code
52	├── ASSIGNMENT.md        # the assignment text
53	├── PLAN.md              # the plan for Steps 1–7 (builder)
54	├── README.md            # tool and model per agent role, workflow, how to run
55	├── input_data/          # the 16 CSV files (gitignored)
56	├── src/                 # project code (written only by the builder)
57	├── tests/               # pytest files + stepN_test_log.md (tester)
58	├── docs/                # builder reports: step1_data_summary.md ... step7_sustainable_approach.md
59	├── reviews/             # step0_plan_review.md, stepN_review.md (+ stepN.diff), each ending with a decision log
60	├── results/             # metrics tables and figures created at runtime
61	├── transcripts/         # NN_YYYY-MM-DD_<role>_stepN.md, one per agent session
62	└── .claude/agents/      # builder.md, reviewer.md, tester.md
63	```
64	
65	### Required reports for each step
66	| Step | Builder (`docs/`) | Reviewer (`reviews/`) | Tester (`tests/`) |
67	|------|-------------------|-----------------------|-------------------|
68	| 0 | `PLAN.md` | `step0_plan_review.md` | – |
69	| 1 | `step1_data_summary.md` | `step1_review.md` | `step1_test_log.md` |
70	| 2 | `step2_drift_analysis.md` | `step2_review.md` | `step2_test_log.md` |
71	| 3 | `step3_preprocessing.md` | `step3_review.md` | `step3_test_log.md` |
72	| 4 | `step4_models.md` | `step4_review.md` | `step4_test_log.md` |
73	| 5 | `step5_evaluation.md` | `step5_review.md` | `step5_test_log.md` |
74	| 6 | `step6_test_results.md` | `step6_review.md` | `step6_test_log.md` |
75	| 7 | `step7_sustainable_approach.md` | `step7_review.md` | `step7_test_log.md` |
76	
77	## Coding conventions
78	- Python 3.12, using pandas, numpy, scikit-learn, scipy and pytest. Dependencies go in `requirements.txt`.
79	- Follow PEP 8 and use `snake_case`. Put type hints and a docstring on public functions. Add a comment explaining each major step, as the assignment requires.
80	- Keep the code in small modules under `src/`. Never hard-code absolute paths; build paths from the project root.
81	- Use `RANDOM_STATE = 42` everywhere randomness is involved.
82	- Log shapes and summaries instead of printing large DataFrames.
83	- **Commits** start with the role that did the work: `[builder]`, `[reviewer]`, `[tester]` or `[lead]`. Never squash or rewrite history.
84	
85	## How to run
86	```bash
87	pip install -r requirements.txt
88	python -m src.main          # entry point (to be confirmed in PLAN.md)
89	python -m pytest tests/ -v  # run all tests
90	```
91	
````

### Tool call: Read (2026-10-28T21:41:09.640Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step2_review.md"
}
```

### Tool result (2026-10-28T21:41:09.679Z)

```
1	# Step 2 Review
2	
3	**Summary:** Reviewed `reviews/step2.diff` (new `src/drift.py`, Step 2 additions to `src/main.py`, `matplotlib` in `requirements.txt`) against `AGENTS.md` and the PLAN.md Step 2 spec, leakage guards and module layout.
4	
5	## Findings
6	| ID | Severity | Category | File:line | Problem | Suggested fix |
7	|----|----------|----------|-----------|---------|---------------|
8	| R1 | Medium | Metric (statistics) | `src/drift.py` `drift_matrix` (`share = (table["p_value"] < alpha).mean()`); `src/main.py` `run_drift_analysis` (`share_p_below_alpha`) | The "share of features with p < 0.05" is not comparable across cells. (a) Statistical power depends on sample size: pairs of 2014–2018 years have 18,000 rows per side (and train vs. test pools 54,000 rows), while pairs involving 2019–2021 have 3,000 rows. With n = 18,000 even negligible differences become significant, so the share mostly reflects sample size, not how much drift there is. (b) 1,848 uncorrected tests per pair: about 5% of the tested features are expected to be "significant" under no drift at all, and nothing says so. (c) KS p-values assume continuous data. On these heavily tied, mostly-zero counts they are conservative, so they are not exact. A reader of the report could easily take a high share for 2014 vs. 2017 and a lower share for 2019 vs. 2020 as "more drift", when it is mostly power. | Treat the KS statistic (effect size) as the main drift measure and describe the share as secondary. Either apply a multiple-testing correction (e.g. Benjamini–Hochberg with `scipy.stats.false_discovery_control`, or Bonferroni) before taking the share, or state clearly in the docstring and in `docs/step2_drift_analysis.md` that the values are uncorrected, depend on n, and are conservative for discrete data. For comparable cells, use the planned `max_rows_per_year` option to subsample every year to the same size (e.g. 3,000) with `RANDOM_STATE`. |
9	| R2 | Medium | Metric (statistics) | `src/drift.py` `drift_matrix` (`mean_stat = table["ks_statistic"].mean()`) | The mean KS statistic is averaged over all 1,848 features, including features that are constant and equal (never-used API calls), which are set to 0. Most features are probably all zero in a given pair, so the mean is pulled toward 0, and it also depends on how many features happen to be unused in that pair, not only on drift. The KS statistic also has a sample-size-dependent noise floor (about 1/sqrt(n)), so pairs of 3,000-row years start with higher values than pairs of 18,000-row years. The heatmap title "Mean KS statistic over 1,848 features" presents this as a clean measure. | Also report the number of features actually tested per pair and the mean (or median) KS over those tested features only. At least document both effects in the docstring and the report. Subsampling to equal sizes (R1) also fixes the noise-floor difference. |
10	| R3 | Medium | Performance / memory | `src/drift.py` `_year_rows` (`df.loc[mask, features].to_numpy()`), `drift_matrix` (`per_year = {...}`), `_ks_arrays` (`a[:, to_test]`, `ks_2samp(..., axis=0)`), `top_drifting_features` (`reference = ...`) | Peak memory is high. `drift_matrix` keeps a copy of all eight years in `per_year`, which duplicates the whole feature matrix (99,000 × 1,848 int32, about 730 MB) on top of `df`. Each pair then makes more fancy-indexed copies (`a[:, to_test]`, `b[:, to_test]`), and the vectorized `ks_2samp` concatenates and sorts both samples, possibly as float64. In `top_drifting_features`, the pooled reference is 54,000 × 1,848, and with an 18,000-row compare year the temporary arrays inside scipy can reach about 1 GB. Separately, `method="auto"` picks the exact p-value whenever max(n1, n2) ≤ 10,000, so the three 2019–2021 pairs (3,000 vs. 3,000) run the slow exact computation for every non-constant feature. That is probably why the "Exact calculation unsuccessful" warning occurs and is silenced. | Run the KS test on feature chunks (e.g. 100–200 columns at a time) instead of all tested columns at once, and extract per-year arrays lazily, or one pair at a time, rather than caching all years. Consider `method="asymp"` (the p-values are only approximate for discrete data anyway, see R1), which removes the slow exact path and the need to silence the warning. Log the runtime and peak memory in the Step 2 report. |
11	| R4 | Low | Bug (edge case) | `src/drift.py` `drift_matrix`, `top_drifting_features` | No input checks: (a) duplicate years in `years` (e.g. `[2014, 2014, 2015]`) produce a matrix with a duplicate index, and the `.loc` writes then hit several cells and break the zero diagonal; (b) `top_drifting_features` does not check that `compare_years` are disjoint from `reference_years`, so a compare year inside the reference pool would be tested against itself (the plan says "each later year"); (c) `alpha` is not validated to be in (0, 1); (d) if `df` has no feature columns, the logger's `table["feature"].iloc[0]` raises `IndexError`. | Raise `ValueError` on duplicate years, on overlap between reference and compare years, and on `alpha` outside (0, 1). Guard the log line, or require at least one feature. |
12	| R5 | Low | Leakage (defensive) | `src/drift.py` `ks_drift` docstring and `_year_rows` | The docstring says `apkname` is never tested, but the code relies only on `get_feature_columns` excluding `META_COLUMNS` (which does not include `apkname`). That is safe only if the frame comes from `load_dataset`. A frame that still has `apkname` would give an object array and a scipy error or meaningless results. No actual leakage: metadata is excluded, and the drift output is not passed to any later step (guard 7 is respected; only `main.py` imports `drift`). | Add an explicit check (`assert`/`ValueError`) that none of `label`, `year`, `source_file` or `apkname` is in `features`, matching guard 5. |
13	| R6 | Low | Plan | `requirements.txt` (+`matplotlib>=3.8`); `src/main.py` `run_drift_analysis`; `src/drift.py` `plot_drift_heatmap` | These go beyond the Step 2 spec: a new dependency (`matplotlib`, not in the `AGENTS.md` and PLAN.md dependency lists), a new public function `run_drift_analysis`, and two extra outputs (`step2_train_vs_test_summary.csv`, `step2_drift_mean_ks.png`). `top_drifting_features` is called with `n=n_features` (the full ranking) rather than the planned top 20, and is then truncated in `main`. These are reasonable additions, but they are not in the contract the tester derives tests from. | Have the lead record these additions in PLAN.md (Step 2 outputs, dependencies, `run_drift_analysis` signature), or drop them. |
14	| R7 | Low | Clarity | `src/main.py` `run_drift_analysis` (`n_ks_above_0_1 = ... s > 0.1`); `src/drift.py` `plot_drift_heatmap` (`matplotlib.use("Agg")`); `src/main.py` imports | (a) The 0.1 KS threshold is a magic number with no comment or parameter. (b) `matplotlib.use("Agg")` inside a library function silently switches the global backend for the whole process. (c) `from src.drift import ...` comes before `from src.data_loading import ...`, which is not the usual sorted import order. | (a) Make the threshold a named parameter or constant, with a comment saying why 0.1. (b) Set the backend once in `main` or leave it to the caller; `Figure`/`FigureCanvasAgg` can be used without `pyplot` and without changing global state. (c) Sort the imports. |
15	
16	Categories with no problems found:
17	- **KS usage / matrix correctness:** `ks_2samp` is used correctly (two-sided, two-sample; vectorized over `axis=0` gives the same result as per-column calls). Constant-and-equal features get 0.0 / 1.0 without calling scipy, as planned. Features that are constant but differ between the samples are still tested correctly. Both matrices are filled symmetrically with a 0.0 diagonal and are indexed by year. Results are sorted by statistic in descending order, with ties broken by name.
18	- **Leakage between years:** none. The drift statistics are written only to `results/` and logged. Nothing is returned to later steps, and the comment in `main` restates guard 7.
19	- **Plan signatures:** `ks_drift`, `drift_matrix` and `top_drifting_features` match the PLAN.md names, signatures, return columns and output file names.
20	
21	**Verdict:** Approve with fixes
22	
23	## Decision log
24	_Filled in by the project lead, not the reviewer._
25	| ID | Source | Decision | Reason |
26	|----|--------|----------|--------|
27	| R1 | Review | Accepted (partly) | Correct: the year pairs have 18,000 vs 3,000 rows per side, so the p < 0.05 share mostly reflects sample size. Fix: (a) the KS statistic is the main drift measure in the report; (b) add the planned `max_rows_per_year` option (class-stratified, RANDOM_STATE) and run the year × year matrix with 3,000 rows per year (the smallest year), so every pair has equal size; (c) label the share as uncorrected. **Rejected part:** a Benjamini–Hochberg correction. With equal sizes and the statistic as the main measure, the share is only a secondary, clearly labelled number, so it is not worth the added complexity. |
28	| R2 | Review | Accepted | Averaging in the never-used, constant features hides real drift. Report the number of features tested and the mean KS over tested features, next to the mean over all features. |
29	| R3 | Review | Accepted (partly) | Use `method="asymp"`. This removes the silenced "exact calculation" warning and speeds up the 3,000-row pairs. **Rejected part:** chunking over features. The real run finished in ~205 s within ~1.5 GB, and the equal-size subsample from R1 shrinks the matrix work further, so chunking is not needed. |
30	| R4 | Review | Accepted (partly) | Raise an error for overlapping reference and compare years in `top_drifting_features`, for duplicate years, and for an empty feature list. Checking `alpha` is in (0, 1) is also accepted because it is one line. |
31	| R5 | Review | Accepted | This matches leakage guard 5. Add an explicit check that no metadata column or `apkname` is among the tested features. |
32	| R6 | Review | Accepted | The extra outputs are useful (the heatmap feeds the report) but must be recorded. The builder adds a short "Step 2 additions" note to PLAN.md listing matplotlib, `run_drift_analysis`, the summary CSV, the heatmap and `max_rows_per_year`. |
33	| R7 | Review | Accepted | Explain the 0.1 KS threshold as a named constant with a comment. Move `matplotlib.use("Agg")` out of the library function (or drop it and use an explicit Agg figure). Sort the imports. |
34	| Tests | Tester (tests/step2_test_log.md) | No failures | The lead re-ran pytest: 109 passed, 4 skipped. The skips are static checks for Step 3–7 modules that don't exist yet, which is expected. |
35	
```

### Tool call: Read (2026-10-28T21:41:09.719Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\drift.py"
}
```

### Tool result (2026-10-28T21:41:09.760Z)

```
1	"""Step 2: Handle Data Drift.
2	
3	Measures feature drift across the years with the two-sample
4	Kolmogorov-Smirnov (KS) test (``scipy.stats.ks_2samp``):
5	
6	- ``ks_drift``: KS test of every feature between two groups of years.
7	- ``drift_matrix``: year x year matrices of the mean KS statistic and of the
8	  share of features whose KS p-value is below ``alpha``.
9	- ``top_drifting_features``: the features that drift most between the
10	  reference (training) years and each later year.
11	- ``plot_drift_heatmap``: optional figure of a year x year matrix.
12	
13	Leakage guard 7 (PLAN.md, R14): these results are for analysis and reporting
14	only. They read every year, including the test years, so they must never be
15	used to select, drop or weight features or to choose models. Only
16	``src/main.py`` imports this module.
17	"""
18	
19	from __future__ import annotations
20	
21	import logging
22	import warnings
23	from collections.abc import Sequence
24	from itertools import combinations
25	from pathlib import Path
26	
27	import numpy as np
28	import pandas as pd
29	from scipy.stats import ks_2samp
30	
31	from src.config import YEAR_COLUMN
32	from src.data_loading import get_feature_columns
33	
34	logger = logging.getLogger(__name__)
35	
36	KS_COLUMNS = ["feature", "ks_statistic", "p_value"]
37	TOP_COLUMNS = [
38	    "compare_year",
39	    "feature",
40	    "ks_statistic",
41	    "p_value",
42	    "mean_reference",
43	    "mean_compare",
44	]
45	
46	
47	def _year_rows(df: pd.DataFrame, years: Sequence[int], features: list[str]) -> np.ndarray:
48	    """Return the feature values of the rows whose year is in ``years``.
49	
50	    Raises:
51	        ValueError: if ``years`` is empty or no row has one of those years.
52	    """
53	    years = [int(y) for y in years]
54	    if not years:
55	        raise ValueError("An empty list of years was given")
56	    mask = df[YEAR_COLUMN].isin(years).to_numpy()
57	    if not mask.any():
58	        raise ValueError(f"No rows found for years {years}")
59	    return df.loc[mask, features].to_numpy()
60	
61	
62	def _ks_arrays(a: np.ndarray, b: np.ndarray, features: list[str]) -> pd.DataFrame:
63	    """Run the KS test column by column on two 2-D arrays (rows x features).
64	
65	    Columns that are constant **and equal** in both samples (for these count
66	    features, mostly API calls that are never used, i.e. all zero) cannot
67	    drift: they get statistic 0.0 and p-value 1.0 without calling scipy.
68	    Every other column is tested with ``scipy.stats.ks_2samp`` (default
69	    two-sided test and ``method="auto"``).
70	    """
71	    n_features = len(features)
72	    stats = np.zeros(n_features, dtype=np.float64)
73	    pvals = np.ones(n_features, dtype=np.float64)
74	
75	    # 1. Find the columns that are constant and equal in both samples.
76	    a_min, a_max = a.min(axis=0), a.max(axis=0)
77	    b_min, b_max = b.min(axis=0), b.max(axis=0)
78	    constant_equal = (a_min == a_max) & (b_min == b_max) & (a_min == b_min)
79	    to_test = np.flatnonzero(~constant_equal)
80	
81	    # 2. Run the KS test on the remaining columns. scipy vectorizes over
82	    #    axis=0, giving the same result as one call per column. For mid-size
83	    #    samples, method="auto" tries the exact p-value first and falls back
84	    #    to the asymptotic one with a RuntimeWarning; that fallback is
85	    #    expected here, so the warning is silenced.
86	    if to_test.size:
87	        with warnings.catch_warnings():
88	            warnings.filterwarnings(
89	                "ignore", message=".*Exact calculation unsuccessful.*",
90	                category=RuntimeWarning,
91	            )
92	            result = ks_2samp(a[:, to_test], b[:, to_test], axis=0)
93	        stats[to_test] = np.atleast_1d(result.statistic)
94	        pvals[to_test] = np.atleast_1d(result.pvalue)
95	
96	    return pd.DataFrame({"feature": features, "ks_statistic": stats, "p_value": pvals})
97	
98	
99	def _sort_by_statistic(table: pd.DataFrame) -> pd.DataFrame:
100	    """Sort by KS statistic (descending), ties broken by feature name."""
101	    return table.sort_values(
102	        ["ks_statistic", "feature"], ascending=[False, True], kind="mergesort"
103	    ).reset_index(drop=True)
104	
105	
106	def ks_drift(
107	    df: pd.DataFrame, years_a: Sequence[int], years_b: Sequence[int]
108	) -> pd.DataFrame:
109	    """Two-sample KS test of every feature between ``years_a`` and ``years_b``.
110	
111	    Metadata columns (``label``, ``year``, ``source_file``) and ``apkname``
112	    are never tested.
113	
114	    Returns:
115	        Columns ``feature``, ``ks_statistic``, ``p_value``, sorted by
116	        ``ks_statistic`` (descending).
117	
118	    Raises:
119	        ValueError: if either list of years is empty or has no rows.
120	    """
121	    features = get_feature_columns(df)
122	    a = _year_rows(df, years_a, features)
123	    b = _year_rows(df, years_b, features)
124	    return _sort_by_statistic(_ks_arrays(a, b, features))
125	
126	
127	def drift_matrix(
128	    df: pd.DataFrame, years: Sequence[int], alpha: float = 0.05
129	) -> tuple[pd.DataFrame, pd.DataFrame]:
130	    """Year x year drift matrices over every pair of ``years``.
131	
132	    For each pair of years, every feature is KS-tested (one year's rows
133	    against the other's). Two summaries are kept:
134	
135	    - the **mean KS statistic** over all features, and
136	    - the **share of features with p < alpha**.
137	
138	    Constant-and-equal features count as statistic 0 / not significant.
139	
140	    Returns:
141	        ``(mean_ks, share_significant)``: both symmetric, indexed and
142	        columned by year, with a 0.0 diagonal.
143	    """
144	    years = [int(y) for y in years]
145	    features = get_feature_columns(df)
146	
147	    # 1. Extract each year's feature values once, instead of once per pair.
148	    per_year = {year: _year_rows(df, [year], features) for year in years}
149	
150	    mean_ks = pd.DataFrame(0.0, index=years, columns=years)
151	    share_sig = pd.DataFrame(0.0, index=years, columns=years)
152	    for matrix in (mean_ks, share_sig):
153	        matrix.index.name = YEAR_COLUMN
154	        matrix.columns.name = YEAR_COLUMN
155	
156	    # 2. KS-test every pair once and fill both halves (the test is symmetric).
157	    for year_a, year_b in combinations(years, 2):
158	        table = _ks_arrays(per_year[year_a], per_year[year_b], features)
159	        mean_stat = float(table["ks_statistic"].mean())
160	        share = float((table["p_value"] < alpha).mean())
161	        mean_ks.loc[year_a, year_b] = mean_ks.loc[year_b, year_a] = mean_stat
162	        share_sig.loc[year_a, year_b] = share_sig.loc[year_b, year_a] = share
163	        logger.info(
164	            "KS %d vs %d: mean statistic %.4f, share p<%.2f %.3f",
165	            year_a, year_b, mean_stat, alpha, share,
166	        )
167	    return mean_ks, share_sig
168	
169	
170	def top_drifting_features(
171	    df: pd.DataFrame,
172	    reference_years: Sequence[int],
173	    compare_years: Sequence[int],
174	    n: int = 20,
175	) -> pd.DataFrame:
176	    """The ``n`` most-drifting features between the reference years and each compare year.
177	
178	    The rows of all ``reference_years`` (pooled, e.g. the training years
179	    2014-2016) are KS-tested against the rows of each compare year on its own.
180	
181	    Returns:
182	        Columns ``compare_year``, ``feature``, ``ks_statistic``, ``p_value``,
183	        ``mean_reference``, ``mean_compare``; at most ``n`` rows per compare
184	        year, sorted by ``ks_statistic`` (descending) within each year.
185	    """
186	    if n < 1:
187	        raise ValueError(f"n must be at least 1, got {n}")
188	    features = get_feature_columns(df)
189	
190	    # 1. The pooled reference sample and its per-feature means.
191	    reference = _year_rows(df, reference_years, features)
192	    reference_means = pd.Series(reference.mean(axis=0), index=features)
193	
194	    parts = []
195	    for year in compare_years:
196	        # 2. KS-test the reference against this one year and keep the top n.
197	        compare = _year_rows(df, [year], features)
198	        table = _sort_by_statistic(_ks_arrays(reference, compare, features)).head(n)
199	        compare_means = pd.Series(compare.mean(axis=0), index=features)
200	
201	        # 3. Add the mean count in each sample, to show the direction of drift.
202	        table.insert(0, "compare_year", int(year))
203	        table["mean_reference"] = reference_means.loc[table["feature"]].to_numpy()
204	        table["mean_compare"] = compare_means.loc[table["feature"]].to_numpy()
205	        parts.append(table)
206	        logger.info(
207	            "Top drifting feature vs %d: %s (KS %.4f)",
208	            year, table["feature"].iloc[0], table["ks_statistic"].iloc[0],
209	        )
210	
211	    if not parts:
212	        return pd.DataFrame(columns=TOP_COLUMNS)
213	    return pd.concat(parts, ignore_index=True)[TOP_COLUMNS]
214	
215	
216	def plot_drift_heatmap(matrix: pd.DataFrame, path: Path, title: str) -> None:
217	    """Save a heatmap of a year x year drift matrix as a PNG at ``path``.
218	
219	    matplotlib is imported here (not at module import time) and uses the
220	    non-interactive ``Agg`` backend, so no display is needed.
221	    """
222	    import matplotlib
223	
224	    matplotlib.use("Agg")
225	    import matplotlib.pyplot as plt
226	
227	    path = Path(path)
228	    path.parent.mkdir(parents=True, exist_ok=True)
229	    values = matrix.to_numpy(dtype=float)
230	    labels = [str(y) for y in matrix.index]
231	
232	    fig, ax = plt.subplots(figsize=(7, 6))
233	    image = ax.imshow(values, cmap="viridis")
234	    ax.set_xticks(range(len(labels)), labels=labels)
235	    ax.set_yticks(range(len(labels)), labels=labels)
236	    # Write each value in its cell; dark text on light cells, light on dark.
237	    threshold = values.max() / 2 if values.size else 0
238	    for i in range(values.shape[0]):
239	        for j in range(values.shape[1]):
240	            ax.text(
241	                j, i, f"{values[i, j]:.3f}", ha="center", va="center", fontsize=8,
242	                color="black" if values[i, j] > threshold else "white",
243	            )
244	    fig.colorbar(image, ax=ax)
245	    ax.set_title(title)
246	    fig.tight_layout()
247	    fig.savefig(path, dpi=120)
248	    plt.close(fig)
249	
```

### Tool call: Read (2026-10-28T21:41:10.040Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\main.py"
}
```

### Tool result (2026-10-28T21:41:10.084Z)

```
1	"""Entry point: ``python -m src.main``.
2	
3	Runs the project steps in order. So far Step 1 (Prepare the Data) and
4	Step 2 (Handle Data Drift) are implemented.
5	"""
6	
7	from __future__ import annotations
8	
9	import logging
10	import time
11	from pathlib import Path
12	
13	import pandas as pd
14	
15	from src import config
16	from src.drift import drift_matrix, plot_drift_heatmap, top_drifting_features
17	from src.data_loading import (
18	    get_feature_columns,
19	    load_dataset,
20	    summarize_dataset,
21	    validate_dataset,
22	)
23	
24	logger = logging.getLogger(__name__)
25	
26	
27	def main(data_dir: Path | None = None, results_dir: Path | None = None) -> None:
28	    """Run the pipeline.
29	
30	    Args:
31	        data_dir: folder with the CSV files (default: ``config.DATA_DIR``).
32	        results_dir: folder for output tables (default: ``config.RESULTS_DIR``).
33	    """
34	    # Resolve the default paths at call time, so tests can pass tmp paths.
35	    data_dir = Path(data_dir) if data_dir is not None else config.DATA_DIR
36	    results_dir = Path(results_dir) if results_dir is not None else config.RESULTS_DIR
37	
38	    # --- Step 1: Prepare the Data --------------------------------------------
39	    # Load all files, drop apkname, add the labels from the file names, combine.
40	    df = load_dataset(data_dir)
41	    logger.info(
42	        "Step 1: %d rows, %d feature columns (+ %d metadata columns), %.1f MB",
43	        len(df),
44	        len(get_feature_columns(df)),
45	        len(config.META_COLUMNS),
46	        df.memory_usage(deep=True).sum() / 1e6,
47	    )
48	
49	    # Check the loaded data against the verified facts (years, files per
50	    # year, rows per file, feature count); stop with ValueError on a mismatch.
51	    validate_dataset(df)
52	
53	    # Summarize per year and save the table used by docs/step1_data_summary.md.
54	    summary = summarize_dataset(df)
55	    logger.info("Step 1 per-year summary:\n%s", summary.to_string(index=False))
56	    results_dir.mkdir(parents=True, exist_ok=True)
57	    summary_path = results_dir / "step1_data_summary.csv"
58	    summary.to_csv(summary_path, index=False)
59	    logger.info("Saved %s", summary_path)
60	
61	    # --- Step 2: Handle Data Drift -------------------------------------------
62	    # Leakage guard 7: the drift results below use every year, including the
63	    # test years, and are for analysis/reporting only. Nothing here is passed
64	    # on to the later steps, which always use all feature columns.
65	    run_drift_analysis(df, results_dir)
66	
67	
68	def run_drift_analysis(
69	    df: pd.DataFrame, results_dir: Path, alpha: float = 0.05, n_top: int = 20
70	) -> None:
71	    """Step 2: KS drift analysis over all years; saves tables and figures.
72	
73	    Writes ``step2_drift_mean_ks.csv``, ``step2_drift_share_significant.csv``,
74	    ``step2_top_drifting_features.csv``, ``step2_train_vs_test_summary.csv``
75	    and ``step2_drift_mean_ks.png`` to ``results_dir``.
76	    """
77	    start = time.perf_counter()
78	    results_dir.mkdir(parents=True, exist_ok=True)
79	
80	    # 1. Year x year matrices over 2014-2021 (mean KS statistic and share of
81	    #    features with p < alpha), plus a heatmap of the mean KS matrix.
82	    mean_ks, share_sig = drift_matrix(df, config.ALL_YEARS, alpha=alpha)
83	    logger.info("Step 2 mean KS statistic (year x year):\n%s", mean_ks.round(4))
84	    logger.info(
85	        "Step 2 share of features with p < %.2f (year x year):\n%s",
86	        alpha, share_sig.round(3),
87	    )
88	    mean_ks.to_csv(results_dir / "step2_drift_mean_ks.csv")
89	    share_sig.to_csv(results_dir / "step2_drift_share_significant.csv")
90	    plot_drift_heatmap(
91	        mean_ks,
92	        results_dir / "step2_drift_mean_ks.png",
93	        "Mean KS statistic over 1,848 features (year x year)",
94	    )
95	
96	    # 2. Training years (pooled) vs. each test year, for every feature. The
97	    #    full ranking gives a per-year summary; the top n are saved per year.
98	    n_features = len(get_feature_columns(df))
99	    ranked = top_drifting_features(
100	        df, config.TRAIN_YEARS, config.TEST_YEARS, n=n_features
101	    )
102	    top = ranked.groupby("compare_year", sort=True).head(n_top).reset_index(drop=True)
103	    top.to_csv(results_dir / "step2_top_drifting_features.csv", index=False)
104	
105	    train_label = f"{config.TRAIN_YEARS[0]}-{config.TRAIN_YEARS[-1]}"
106	    summary = (
107	        ranked.groupby("compare_year", sort=True)
108	        .agg(
109	            mean_ks=("ks_statistic", "mean"),
110	            max_ks=("ks_statistic", "max"),
111	            share_p_below_alpha=("p_value", lambda p: float((p < alpha).mean())),
112	            n_ks_above_0_1=("ks_statistic", lambda s: int((s > 0.1).sum())),
113	        )
114	        .reset_index()
115	    )
116	    summary.insert(0, "reference_years", train_label)
117	    summary.to_csv(results_dir / "step2_train_vs_test_summary.csv", index=False)
118	    logger.info(
119	        "Step 2 training years %s vs. each test year:\n%s",
120	        train_label, summary.round(4).to_string(index=False),
121	    )
122	
123	    logger.info(
124	        "Step 2 done in %.1f s; saved drift tables and heatmap to %s",
125	        time.perf_counter() - start, results_dir,
126	    )
127	
128	
129	if __name__ == "__main__":
130	    logging.basicConfig(
131	        level=logging.INFO,
132	        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
133	    )
134	    main()
135	
```

### Tool call: Grep (2026-10-28T21:41:12.449Z)

```
{
  "pattern": "Step 2|max_rows_per_year",
  "path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md",
  "output_mode": "content"
}
```

### Tool result (2026-10-28T21:41:12.662Z)

```
6:[Omitted long matching line]
47:├── drift.py           # Step 2: KS test per feature, year-by-year drift matrix, top drifting features
70:7. **Drift statistics are for reporting only (R14).** Step 2 uses all years, including test years. Its results are never used to select, drop or weight features or to choose models. Feature handling depends only on the training years. `drift.py` is imported only by `main.py`.
125:## Step 2: Handle Data Drift
133:- `main` runs `drift_matrix` over 2014–2021 and `top_drifting_features(TRAIN_YEARS → each TEST_YEAR)`, and saves `results/step2_drift_mean_ks.csv`, `results/step2_drift_share_significant.csv` and `results/step2_top_drifting_features.csv`. (KS is run on the full rows. If it is too slow, an optional `max_rows_per_year: int | None` argument may subsample with `RANDOM_STATE`, and the report must say so.)
149:- *Real data (required if `input_data/` exists):* the matrices are 8 × 8 for 2014–2021, and all statistics are in [0, 1]. Each list of top features contains only names from the 1,848 feature columns. (It may use `max_rows_per_year` for speed.)
151:**Done when:** The three drift tables are written from a real run. `docs/step2_drift_analysis.md` names the most-drifting features and the most different years. The Step 2 tests pass.
255:- `main` saves `results/step6_per_year_metrics.csv` and `results/step6_accuracy_by_year.csv`. The report relates the per-year drop to the Step 2 drift matrix (as a description only, with no feedback into the models).
330:1. **Runtime (Steps 2 and 7):** if the full KS runs or the Random Forest retraining on up to 96,000 rows are too slow, use the `max_rows_per_year` subsample (Step 2) or fewer trees (Step 7), and say so in the report.
```

### Tool call: Bash (2026-10-28T21:41:13.298Z)

```
{
  "command": "cat src/config.py && ls tests docs results && cat docs/step2_drift_analysis.md && grep -n \"drift\\|max_rows\\|plot_drift\\|matplotlib\\|run_drift\" tests/*.py | head -80"
}
```

### Tool result (2026-10-28T21:41:14.318Z)

````
"""Project-wide constants: paths, labels, years and expected data shapes.

This module holds constants only and does no work at import time.
"""

import re
from pathlib import Path

import numpy as np

# --- Paths (built from the project root, never hard-coded) -------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "input_data"
RESULTS_DIR = PROJECT_ROOT / "results"

# --- Reproducibility ---------------------------------------------------------
RANDOM_STATE = 42

# --- File names and labels ---------------------------------------------------
# Example file name: sampled_2017_malware_api.csv
FILE_NAME_PATTERN = re.compile(
    r"^sampled_(?P<year>\d{4})_(?P<label>benign|malware)_api\.csv$"
)
# benign = goodware = 0, malware = 1 (the positive class)
LABEL_MAP = {"benign": 0, "malware": 1}
POSITIVE_LABEL = 1

# --- Column names ------------------------------------------------------------
ID_COLUMN = "apkname"  # first column of every file; an identifier, dropped
LABEL_COLUMN = "label"
YEAR_COLUMN = "year"
SOURCE_FILE_COLUMN = "source_file"
# Metadata columns added during loading; they are never features.
META_COLUMNS = (LABEL_COLUMN, YEAR_COLUMN, SOURCE_FILE_COLUMN)

# --- Years and the default split by year -------------------------------------
ALL_YEARS = tuple(range(2014, 2022))
TRAIN_YEARS = (2014, 2015, 2016)
TEST_YEARS = (2017, 2018, 2019, 2020, 2021)

# --- Expected shapes (verified in AGENTS.md) ---------------------------------
N_FEATURES = 1848
EXPECTED_ROWS_PER_FILE = {
    2014: 9000,
    2015: 9000,
    2016: 9000,
    2017: 9000,
    2018: 9000,
    2019: 1500,
    2020: 1500,
    2021: 1500,
}

# --- Data types and metrics --------------------------------------------------
FEATURE_DTYPE = np.int32  # API-call counts; int32 keeps memory low
PRIMARY_METRIC = "accuracy"
docs:
step1_data_summary.md
step2_drift_analysis.md

results:
step1_data_summary.csv
step2_drift_mean_ks.csv
step2_drift_mean_ks.png
step2_drift_share_significant.csv
step2_top_drifting_features.csv
step2_train_vs_test_summary.csv

tests:
__pycache__
conftest.py
step1_test_log.md
step2_test_log.md
test_step1_data.py
test_step2_drift.py
# Step 2: Drift Analysis (Handle Data Drift)

All numbers below come from a real run of `python -m src.main` on the 16 CSV files in `input_data/` (2026-10-28, Python 3.12.10, scipy 1.18.1, matplotlib 3.11.1). The run writes every table below to `results/`. Step 2 took **205 s** of the run (about 4 minutes for the whole command, including the 25 s Step 1 load).

## How drift was measured

**Test.** For every feature, the two-sample **Kolmogorov–Smirnov (KS) test** (`scipy.stats.ks_2samp`, two-sided, default `method="auto"`) compares the distribution of that API-call count in one sample of apps with its distribution in another. The KS statistic is the largest gap between the two empirical CDFs. It runs from 0 (same distribution) to 1 (no overlap at all). The p-value tests the null hypothesis "same distribution". The threshold is **alpha = 0.05**.

**Features tested.** All 1,848 API-call columns from `get_feature_columns`. `label`, `year`, `source_file` and `apkname` are never tested. Malware and goodware rows are pooled within each year; every year is 50/50 balanced, so the class mix is the same in every sample.

**Samples compared** (code in `src/drift.py`, called from `src/main.py`):

1. **Year × year** (`drift_matrix`): every pair of years 2014–2021 (28 pairs), each year's rows against the other's (18,000 rows for 2014–2018, 3,000 for 2019–2021). Two summaries per pair: the **mean KS statistic over all 1,848 features**, and the **share of features with p < 0.05**.
2. **Training years vs. each test year** (`top_drifting_features`): the pooled training years 2014–2016 (54,000 rows) against each of 2017, 2018, 2019, 2020 and 2021 on its own. Features are ranked by KS statistic, and the mean count in each sample shows the direction of the change.

**Constant features.** A feature that is constant **and equal** in both samples cannot drift, so it gets statistic 0 and p-value 1 without calling scipy (as `PLAN.md` specifies). These features still count in the averages (as 0 / not significant). 652 of the 1,848 features are zero in every one of the 99,000 apps, and 684–743 features are constant-and-equal in each training-vs-test comparison. So the mean KS statistic is diluted by about 40% unused features. It is useful for comparing years with each other, not as an absolute size of drift.

**Full data, no subsampling.** KS was run on all rows. The optional `max_rows_per_year` subsample from `PLAN.md` was not needed and was not added.

**Leakage guard 7.** This analysis reads every year, including the test years, so it is **for reporting only**. No drift result is used to select, drop or weight features or to choose models. Steps 3–7 use all 1,848 features. `drift.py` is imported only by `main.py`.

## Which years differ the most (year × year)

Mean KS statistic over all 1,848 features (`results/step2_drift_mean_ks.csv`, heatmap in `results/step2_drift_mean_ks.png`):

| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|------|------|------|------|------|------|------|------|------|
| **2014** | 0 | 0.0139 | 0.0222 | 0.0259 | 0.0263 | 0.0313 | 0.0373 | **0.0523** |
| **2015** | 0.0139 | 0 | 0.0143 | 0.0195 | 0.0193 | 0.0257 | 0.0325 | 0.0504 |
| **2016** | 0.0222 | 0.0143 | 0 | 0.0154 | 0.0167 | 0.0257 | 0.0313 | 0.0443 |
| **2017** | 0.0259 | 0.0195 | 0.0154 | 0 | 0.0140 | 0.0273 | 0.0320 | 0.0477 |
| **2018** | 0.0263 | 0.0193 | 0.0167 | 0.0140 | 0 | 0.0170 | 0.0242 | 0.0445 |
| **2019** | 0.0313 | 0.0257 | 0.0257 | 0.0273 | 0.0170 | 0 | 0.0142 | 0.0394 |
| **2020** | 0.0373 | 0.0325 | 0.0313 | 0.0320 | 0.0242 | 0.0142 | 0 | 0.0300 |
| **2021** | **0.0523** | 0.0504 | 0.0443 | 0.0477 | 0.0445 | 0.0394 | 0.0300 | 0 |

Share of the 1,848 features with KS p < 0.05 (`results/step2_drift_share_significant.csv`):

| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|------|------|------|------|------|------|------|------|------|
| **2014** | 0 | 0.206 | 0.239 | 0.240 | 0.250 | 0.225 | 0.246 | 0.257 |
| **2015** | 0.206 | 0 | 0.204 | 0.238 | 0.242 | 0.210 | 0.231 | 0.247 |
| **2016** | 0.239 | 0.204 | 0 | 0.250 | 0.243 | 0.206 | 0.243 | 0.252 |
| **2017** | 0.240 | 0.238 | 0.250 | 0 | 0.196 | 0.210 | 0.233 | 0.254 |
| **2018** | 0.250 | 0.242 | 0.243 | 0.196 | 0 | 0.183 | 0.230 | 0.250 |
| **2019** | 0.225 | 0.210 | 0.206 | 0.210 | 0.183 | 0 | 0.174 | 0.212 |
| **2020** | 0.246 | 0.231 | 0.243 | 0.233 | 0.230 | 0.174 | 0 | 0.161 |
| **2021** | 0.257 | 0.247 | 0.252 | 0.254 | 0.250 | 0.212 | 0.161 | 0 |

What the matrices show:

- **Drift grows with the time gap.** The mean KS statistic is lowest for neighbouring years (0.014 for 2014/15, 2015/16, 2017/18 and 2019/20) and rises steadily as the gap grows. Along the 2014 row it goes 0.014 → 0.022 → 0.026 → 0.026 → 0.031 → 0.037 → 0.052.
- **The most different pair is 2014 vs. 2021** (mean KS 0.0523, and 25.7% of features significant, the highest share in the matrix), followed by 2015 vs. 2021 (0.0504).
- **2021 is the most different year overall.** Its mean KS to every year from 2014 to 2019 (0.039–0.052) is higher than that of any pair without 2021 (the largest of those is 2014 vs. 2020, 0.037). Even its nearest year, 2020, is 0.030 away, about twice the usual neighbour gap of 0.014.
- **The share of significant features is less informative here.** It sits around 16–26% for every pair because, with thousands of rows, the KS test flags even tiny differences. It is also lower for pairs with the 3,000-row years 2019–2021 (less statistical power), which is why 2019/2020 (0.174) and 2020/2021 (0.161) look "closer" than the 18,000-row neighbours. The mean KS statistic, which measures the size of the change rather than its significance, is the better guide.

## Training years (2014–2016) vs. each test year

Summary over all 1,848 features (`results/step2_train_vs_test_summary.csv`):

| Test year | Mean KS | Max KS | Share of features with p < 0.05 | Features with KS > 0.1 |
|-----------|---------|--------|---------------------------------|------------------------|
| 2017 | 0.0184 | 0.3056 | 0.244 | 103 |
| 2018 | 0.0187 | 0.3149 | 0.244 | 115 |
| 2019 | 0.0256 | 0.3828 | 0.208 | 153 |
| 2020 | 0.0322 | 0.4421 | 0.235 | 220 |
| 2021 | 0.0480 | 0.6698 | 0.250 | 314 |

The drift from the training data rises every year: the mean KS statistic more than doubles from 2017 to 2021, the strongest single feature goes from 0.31 to 0.67, and the number of features with a KS statistic above 0.1 triples (103 → 314).

## The features that drift most

Top 5 features per test year, from `results/step2_top_drifting_features.csv` (which holds the top 20 per year). "Mean" is the average call count per app in the 2014–2016 training data and in the test year. Every p-value in the top-20 lists is below 1e-212 (69 of the 100 rows underflow to 0.0).

**2017**

| Feature (API call) | KS | Mean 2014–16 | Mean 2017 |
|--------------------|----|--------------|-----------|
| `Landroid/os/Process;.myPid:()I` | 0.3056 | 3.14 | 6.74 |
| `Landroid/webkit/WebView;.getTitle:()Ljava/lang/String;` | 0.2961 | 0.62 | 1.22 |
| `Landroid/webkit/WebView;.evaluateJavascript:(Ljava/lang/String;Landroid/webkit/ValueCallback;)V` | 0.2874 | 0.58 | 1.19 |
| `Landroid/os/Handler;.obtainMessage:(IIILjava/lang/Object;)Landroid/os/Message;` | 0.2856 | 0.74 | 1.70 |
| `Ljava/lang/StringBuffer;.append:(Ljava/lang/StringBuffer;)Ljava/lang/StringBuffer;` | 0.2741 | 1.49 | 2.24 |

**2018**

| Feature (API call) | KS | Mean 2014–16 | Mean 2018 |
|--------------------|----|--------------|-----------|
| `Landroid/os/Process;.myPid:()I` | 0.3149 | 3.14 | 11.37 |
| `Landroid/os/Handler;.obtainMessage:(IIILjava/lang/Object;)Landroid/os/Message;` | 0.2764 | 0.74 | 1.98 |
| `Landroid/app/Activity;.startActivityForResult:(Landroid/content/Intent;I)V` | 0.2632 | 4.77 | 3.46 |
| `Landroid/os/Handler;.obtainMessage:(III)Landroid/os/Message;` | 0.2561 | 1.11 | 2.02 |
| `Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String;` | 0.2553 | 76.78 | 225.24 |

**2019**

| Feature (API call) | KS | Mean 2014–16 | Mean 2019 |
|--------------------|----|--------------|-----------|
| `Ljava/lang/System;.loadLibrary:(Ljava/lang/String;)V` | 0.3828 | 1.66 | 4.79 |
| `Landroid/content/ContentResolver;.query:(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/database/Cursor;` | 0.3573 | 0.03 | 0.67 |
| `Ldalvik/system/DexClassLoader;.loadClass:(Ljava/lang/String;)Ljava/lang/Class;` | 0.3395 | 3.85 | 1.49 |
| `Landroid/app/Activity;.startActivityForResult:(Landroid/content/Intent;I)V` | 0.3370 | 4.77 | 3.63 |
| `Landroid/content/Intent;.addFlags:(I)Landroid/content/Intent;` | 0.3199 | 18.14 | 15.55 |

**2020**

| Feature (API call) | KS | Mean 2014–16 | Mean 2020 |
|--------------------|----|--------------|-----------|
| `Landroid/content/ContentResolver;.openFileDescriptor:(Landroid/net/Uri;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/os/ParcelFileDescriptor;` | 0.4421 | 0.0006 | 1.44 |
| `Landroid/content/ContentResolver;.query:(...;Landroid/os/CancellationSignal;)Landroid/database/Cursor;` (same signature as in 2019) | 0.4406 | 0.03 | 0.85 |
| `Ljava/lang/System;.loadLibrary:(Ljava/lang/String;)V` | 0.3933 | 1.66 | 2.92 |
| `Landroid/os/PowerManager$WakeLock;.acquire:(J)V` | 0.3826 | 0.74 | 2.05 |
| `Ldalvik/system/DexClassLoader;.loadClass:(Ljava/lang/String;)Ljava/lang/Class;` | 0.3667 | 3.85 | 1.12 |

**2021**

| Feature (API call) | KS | Mean 2014–16 | Mean 2021 |
|--------------------|----|--------------|-----------|
| `Landroid/content/ContentResolver;.openFileDescriptor:(Landroid/net/Uri;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/os/ParcelFileDescriptor;` | 0.6698 | 0.0006 | 2.51 |
| `Landroid/content/ContentResolver;.query:(...;Landroid/os/CancellationSignal;)Landroid/database/Cursor;` (same signature as in 2019) | 0.6653 | 0.03 | 1.13 |
| `Ljava/lang/String;.getBytes:(Ljava/nio/charset/Charset;)[B` | 0.5774 | 0.87 | 16.20 |
| `Landroid/os/PowerManager$WakeLock;.acquire:(J)V` | 0.5550 | 0.74 | 3.00 |
| `Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String;` | 0.5389 | 76.78 | 578.93 |

Patterns across the top-20 lists:

- **No single feature is in the top 20 for all five test years**; the set of drifting features changes over time. Twelve features are in the top 20 for three of the five years. Examples: `Process.myPid` and the two `Handler.obtainMessage` overloads (2017, 2018, 2021), and `System.loadLibrary`, `DexClassLoader.loadClass`, `SocketImpl.<init>` and `DatagramSocket.getLocalPort` (2018–2020).
- **New Android APIs appear.** The `CancellationSignal` overloads of `ContentResolver.openFileDescriptor` and `ContentResolver.query` were almost never called in 2014–2016 (means 0.0006 and 0.03) and are common from 2019 on. They lead the 2020 and 2021 lists. This is drift caused by the Android platform itself changing.
- **Old patterns fade.** `DexClassLoader.loadClass` (dynamic code loading) and `Activity.startActivityForResult` are used *less* in later years.
- **Apps grow.** Generic calls such as `String.valueOf(Object)` (mean 77 → 579 by 2021) and `StringBuilder.append` are used far more, so later apps are larger and the raw counts shift upward.

## What this means for a model trained on 2014–2016

- The test years are not drawn from the training distribution, and the gap grows with time. 2017 and 2018 are fairly close to the training data (mean KS ≈ 0.018–0.019, similar to the gap between neighbouring training years). 2019 and 2020 are further away, and **2021 is clearly the furthest** (mean KS 0.048, the largest single-feature KS statistic, 0.67, and 314 features with KS > 0.1).
- Several strongly drifting features are API calls that barely existed in the training data. A model trained on 2014–2016 has learned almost nothing about them, and a `StandardScaler` fitted on 2014–2016 will map their later values to very large z-scores.
- So we expect the static models (Steps 4–6) to do best on 2017–2018 and to get worse towards 2021. Step 6 will check whether accuracy really follows this drift pattern. Step 7 tests whether retraining on more recent years reduces the drop.
- KS measures **feature drift** (changes in P(X)) only. It cannot show **concept drift** (changes in the link between features and the label); that shows up only as a drop in per-year performance, in Steps 6 and 7.

## How to reproduce

```bash
pip install -r requirements.txt   # needs scipy; matplotlib is used for the heatmap
python -m src.main                # Steps 1–2; about 4 minutes on the full data
```

Output files in `results/`:

| File | Content |
|------|---------|
| `step2_drift_mean_ks.csv` | 8 × 8 year × year mean KS statistic |
| `step2_drift_share_significant.csv` | 8 × 8 year × year share of features with p < 0.05 |
| `step2_drift_mean_ks.png` | heatmap of the mean KS matrix |
| `step2_top_drifting_features.csv` | top 20 features per test year vs. 2014–2016 (`compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`) |
| `step2_train_vs_test_summary.csv` | per test year: mean KS, max KS, share p < 0.05, features with KS > 0.1 |

The run is deterministic: no sampling or randomness is involved.
tests/test_step2_drift.py:1:"""Step 2 tests: KS drift analysis (src/drift.py).
tests/test_step2_drift.py:20:from src.drift import drift_matrix, ks_drift, top_drifting_features
tests/test_step2_drift.py:64:# ks_drift: synthetic
tests/test_step2_drift.py:66:def test_ks_drift_output_columns_and_one_row_per_feature():
tests/test_step2_drift.py:68:    out = ks_drift(df, [2014], [2015])
tests/test_step2_drift.py:77:    out = ks_drift(df, [2014], [2015])
tests/test_step2_drift.py:87:    out = ks_drift(df, [2014], [2015])
tests/test_step2_drift.py:93:def test_ks_drift_matches_scipy_ks_2samp_directly():
tests/test_step2_drift.py:99:    out = ks_drift(df, [2016], [2019]).set_index("feature")
tests/test_step2_drift.py:106:def test_ks_drift_matches_scipy_on_random_pooled_years():
tests/test_step2_drift.py:110:    out = ks_drift(df, [2014, 2015], [2017]).set_index("feature")
tests/test_step2_drift.py:124:    out = ks_drift(df, [2014], [2015]).set_index("feature")
tests/test_step2_drift.py:132:    """Constant in both samples but with different values is full drift (statistic 1)."""
tests/test_step2_drift.py:135:    out = ks_drift(df, [2014], [2015]).set_index("feature")
tests/test_step2_drift.py:140:def test_ks_drift_sorted_by_statistic_descending():
tests/test_step2_drift.py:142:    out = ks_drift(df, [2014], [2018])
tests/test_step2_drift.py:147:def test_ks_drift_statistics_and_pvalues_in_unit_interval():
tests/test_step2_drift.py:149:    out = ks_drift(df, [2014], [2015])
tests/test_step2_drift.py:156:    out = ks_drift(df, [2014], [2015])
tests/test_step2_drift.py:165:    out = ks_drift(df, [2014], [2015])
tests/test_step2_drift.py:175:    a = ks_drift(df, [2014], [2015]).set_index("feature").sort_index()
tests/test_step2_drift.py:176:    b = ks_drift(flipped, [2014], [2015]).set_index("feature").sort_index()
tests/test_step2_drift.py:180:def test_ks_drift_does_not_modify_input():
tests/test_step2_drift.py:183:    ks_drift(df, [2014], [2015])
tests/test_step2_drift.py:188:# drift_matrix: synthetic
tests/test_step2_drift.py:198:    return drift_matrix(matrix_frame, [2014, 2015, 2016, 2017])
tests/test_step2_drift.py:201:def test_drift_matrix_returns_two_year_by_year_frames(matrices):
tests/test_step2_drift.py:211:def test_drift_matrix_symmetric_with_zero_diagonal(matrices):
tests/test_step2_drift.py:218:def test_drift_matrix_values_in_unit_interval(matrices):
tests/test_step2_drift.py:224:def test_drift_matrix_mean_ks_equals_mean_of_ks_drift(matrix_frame, matrices):
tests/test_step2_drift.py:227:        ref = ks_drift(matrix_frame, [a], [b])
tests/test_step2_drift.py:232:def test_drift_matrix_alpha_changes_share():
tests/test_step2_drift.py:234:    _, s_strict = drift_matrix(df, [2014, 2015, 2016], alpha=1e-12)
tests/test_step2_drift.py:235:    _, s_loose = drift_matrix(df, [2014, 2015, 2016], alpha=1.0)
tests/test_step2_drift.py:237:    ref = ks_drift(df, [2014], [2016])
tests/test_step2_drift.py:241:def test_drift_matrix_identical_years_give_zero():
tests/test_step2_drift.py:244:    mean_ks, share = drift_matrix(df, [2014, 2015, 2016])
tests/test_step2_drift.py:250:# top_drifting_features: synthetic
tests/test_step2_drift.py:258:def test_top_drifting_features_columns_and_at_most_n_per_year(top_frame):
tests/test_step2_drift.py:259:    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=3)
tests/test_step2_drift.py:264:    out_big = top_drifting_features(top_frame, [2014, 2015, 2016], [2017], n=50)
tests/test_step2_drift.py:268:def test_top_drifting_features_sorted_within_year(top_frame):
tests/test_step2_drift.py:269:    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=5)
tests/test_step2_drift.py:275:def test_top_drifting_features_match_ks_drift_and_means(top_frame):
tests/test_step2_drift.py:277:    out = top_drifting_features(top_frame, ref_years, [2018], n=4)
tests/test_step2_drift.py:278:    full = ks_drift(top_frame, ref_years, [2018])
tests/test_step2_drift.py:279:    # the top-n statistics equal the n largest statistics from ks_drift
tests/test_step2_drift.py:293:def test_top_drifting_features_ranks_shifted_feature_first():
tests/test_step2_drift.py:299:    out = top_drifting_features(df, [2014, 2015], [2017], n=1)
tests/test_step2_drift.py:305:def test_top_drifting_features_excludes_metadata(top_frame):
tests/test_step2_drift.py:306:    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=20)
tests/test_step2_drift.py:311:# Static checks: drift is for reporting only (guard 7, R14)
tests/test_step2_drift.py:313:def _imports_drift(path: Path) -> bool:
tests/test_step2_drift.py:317:            if any(a.name in ("src.drift", "drift") or a.name.endswith(".drift")
tests/test_step2_drift.py:322:            if mod in ("src.drift", "drift") or mod.endswith(".drift"):
tests/test_step2_drift.py:324:            if mod in ("src", "") and any(a.name == "drift" for a in node.names):
tests/test_step2_drift.py:332:def test_model_modules_do_not_import_drift(module):
tests/test_step2_drift.py:336:    assert not _imports_drift(path), f"src/{module} imports drift"
tests/test_step2_drift.py:339:def test_only_main_imports_drift():
tests/test_step2_drift.py:341:                       if p.name != "drift.py" and _imports_drift(p))
tests/test_step2_drift.py:342:    assert importers in ([], ["main.py"]), f"drift imported by {importers}"
tests/test_step2_drift.py:354:        pytest.skip("input_data/ is missing; real-data drift tests need the 16 CSV files")
tests/test_step2_drift.py:374:    return ks_drift(real_df, [2019], [2021])
tests/test_step2_drift.py:398:    return drift_matrix(real_small, list(config.ALL_YEARS))
tests/test_step2_drift.py:401:def test_real_drift_matrix_8x8_symmetric_zero_diag(real_matrices):
tests/test_step2_drift.py:414:    out = top_drifting_features(real_small, list(config.TRAIN_YEARS),
````

### Tool call: Bash (2026-10-28T21:41:17.131Z)

```
{
  "command": "sed -n 20,140p tests/test_step2_drift.py && sed -n 340,430p tests/test_step2_drift.py && sed -n 120,152p PLAN.md && cat src/data_loading.py | grep -n \"def get_feature_columns\" -A15"
}
```

### Tool result (2026-10-28T21:41:18.197Z)

```
from src.drift import drift_matrix, ks_drift, top_drifting_features

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
META = {"label", "year", "source_file", "apkname"}
KS_COLUMNS = ["feature", "ks_statistic", "p_value"]
TOP_COLUMNS = ["compare_year", "feature", "ks_statistic", "p_value",
               "mean_reference", "mean_compare"]


# ---------------------------------------------------------------------------
# Synthetic helpers
# ---------------------------------------------------------------------------
def make_frame(per_year: dict[int, dict[str, list]]) -> pd.DataFrame:
    """Build a Step-1-shaped frame: feature columns first, then label/year/source_file.

    `per_year` maps year -> {feature_name: values}. Labels alternate 0/1 so each
    year is balanced; they are metadata and must not affect the KS results.
    """
    parts = []
    for year, feats in per_year.items():
        n = len(next(iter(feats.values())))
        part = pd.DataFrame({k: np.asarray(v, dtype=np.int32) for k, v in feats.items()})
        part["label"] = np.array([i % 2 for i in range(n)], dtype=np.int8)
        part["year"] = year
        part["source_file"] = [
            f"sampled_{year}_{'malware' if i % 2 else 'benign'}_api.csv" for i in range(n)
        ]
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def random_frame(years, n_rows=40, n_features=6, seed=0, shift_per_year=0):
    rng = np.random.default_rng(seed)
    per_year = {}
    for i, y in enumerate(years):
        per_year[y] = {
            f"f{j}": rng.poisson(2 + shift_per_year * i * (j % 3), size=n_rows)
            for j in range(n_features)
        }
    return make_frame(per_year)


# ---------------------------------------------------------------------------
# ks_drift: synthetic
# ---------------------------------------------------------------------------
def test_ks_drift_output_columns_and_one_row_per_feature():
    df = random_frame([2014, 2015], n_features=5)
    out = ks_drift(df, [2014], [2015])
    assert list(out.columns) == KS_COLUMNS
    assert sorted(out["feature"]) == [f"f{j}" for j in range(5)]
    assert len(out) == 5


def test_identical_samples_give_zero_statistic():
    vals = {"a": [0, 1, 2, 3, 4, 5], "b": [7, 7, 0, 1, 1, 3], "c": [0, 0, 0, 9, 9, 2]}
    df = make_frame({2014: vals, 2015: vals})
    out = ks_drift(df, [2014], [2015])
    assert (out["ks_statistic"] == 0.0).all()
    assert np.allclose(out["p_value"], 1.0)


def test_non_overlapping_feature_gives_statistic_one_and_ranks_first():
    df = make_frame({
        2014: {"same": [1, 2, 3, 1, 2, 3], "shifted": [0] * 6, "mild": [0, 1, 2, 3, 4, 5]},
        2015: {"same": [1, 2, 3, 1, 2, 3], "shifted": [5] * 6, "mild": [1, 2, 3, 4, 5, 6]},
    })
    out = ks_drift(df, [2014], [2015])
    assert out.iloc[0]["feature"] == "shifted"
    assert out.iloc[0]["ks_statistic"] == pytest.approx(1.0)
    assert out.set_index("feature").loc["same", "ks_statistic"] == 0.0


def test_ks_drift_matches_scipy_ks_2samp_directly():
    a_f1 = [0, 1, 1, 2, 3, 5, 8, 0]
    b_f1 = [2, 3, 3, 4, 6, 7, 9, 1]
    a_f2 = [0, 0, 0, 1, 1, 2, 4, 4]
    b_f2 = [0, 1, 1, 1, 2, 2, 2, 3]
    df = make_frame({2016: {"f1": a_f1, "f2": a_f2}, 2019: {"f1": b_f1, "f2": b_f2}})
    out = ks_drift(df, [2016], [2019]).set_index("feature")
    for name, a, b in (("f1", a_f1, b_f1), ("f2", a_f2, b_f2)):
        ref = ks_2samp(a, b)
        assert out.loc[name, "ks_statistic"] == pytest.approx(ref.statistic, abs=1e-12)
        assert out.loc[name, "p_value"] == pytest.approx(ref.pvalue, rel=1e-9, abs=1e-12)


def test_ks_drift_matches_scipy_on_random_pooled_years():
    """years_a pools several years; result equals ks_2samp on the pooled rows."""
    df = random_frame([2014, 2015, 2016, 2017], n_rows=30, n_features=4, seed=3,
                      shift_per_year=1)
    out = ks_drift(df, [2014, 2015], [2017]).set_index("feature")
    a = df[df["year"].isin([2014, 2015])]
    b = df[df["year"] == 2017]
    for f in [f"f{j}" for j in range(4)]:
        ref = ks_2samp(a[f].to_numpy(), b[f].to_numpy())
        assert out.loc[f, "ks_statistic"] == pytest.approx(ref.statistic, abs=1e-12)
        assert out.loc[f, "p_value"] == pytest.approx(ref.pvalue, rel=1e-9, abs=1e-12)


def test_constant_equal_feature_gives_zero_and_p_one_without_error():
    df = make_frame({
        2014: {"zero": [0] * 5, "seven": [7] * 5, "x": [0, 1, 2, 3, 4]},
        2015: {"zero": [0] * 5, "seven": [7] * 5, "x": [4, 5, 6, 7, 8]},
    })
    out = ks_drift(df, [2014], [2015]).set_index("feature")
    for f in ("zero", "seven"):
        assert out.loc[f, "ks_statistic"] == 0.0
        assert out.loc[f, "p_value"] == 1.0
    assert not out[["ks_statistic", "p_value"]].isna().any().any()


def test_constant_but_different_feature_is_tested_not_skipped():
    """Constant in both samples but with different values is full drift (statistic 1)."""
    df = make_frame({2014: {"c": [0] * 5, "x": [1, 2, 3, 4, 5]},
                     2015: {"c": [3] * 5, "x": [1, 2, 3, 4, 5]}})
    out = ks_drift(df, [2014], [2015]).set_index("feature")
    assert out.loc["c", "ks_statistic"] == pytest.approx(1.0)
    assert out.loc["c", "p_value"] < 1.0


def test_ks_drift_sorted_by_statistic_descending():
    importers = sorted(p.name for p in SRC_DIR.glob("*.py")
                       if p.name != "drift.py" and _imports_drift(p))
    assert importers in ([], ["main.py"]), f"drift imported by {importers}"


# ---------------------------------------------------------------------------
# Real data (skipped only if input_data/ is missing)
# ---------------------------------------------------------------------------
REAL_ROWS_PER_CLASS = 150  # small, deterministic subsample per (year, class) for speed


@pytest.fixture(scope="module")
def real_df():
    if not config.DATA_DIR.is_dir() or not any(config.DATA_DIR.glob("*.csv")):
        pytest.skip("input_data/ is missing; real-data drift tests need the 16 CSV files")
    from src.data_loading import load_dataset
    return load_dataset(config.DATA_DIR)


@pytest.fixture(scope="module")
def real_small(real_df):
    """First REAL_ROWS_PER_CLASS rows of each (year, label): deterministic, no shuffle."""
    return (real_df.groupby(["year", "label"], sort=False, group_keys=False)
            .head(REAL_ROWS_PER_CLASS).reset_index(drop=True))


@pytest.fixture(scope="module")
def real_feature_names(real_df):
    return [c for c in real_df.columns if c not in META]


@pytest.fixture(scope="module")
def real_pair(real_df):
    """Full-row KS for one pair of years (2019 vs 2021, 3,000 rows each)."""
    return ks_drift(real_df, [2019], [2021])


def test_real_pair_has_all_features_and_valid_range(real_pair, real_feature_names):
    assert len(real_feature_names) == config.N_FEATURES == 1848
    assert len(real_pair) == 1848
    assert set(real_pair["feature"]) == set(real_feature_names)
    assert not (set(real_pair["feature"]) & META)
    assert real_pair["ks_statistic"].between(0, 1).all()
    assert real_pair["p_value"].between(0, 1).all()
    s = real_pair["ks_statistic"].to_numpy()
    assert np.all(s[:-1] >= s[1:])


def test_real_pair_top_feature_matches_scipy(real_df, real_pair):
    f = real_pair.iloc[0]["feature"]
    ref = ks_2samp(real_df.loc[real_df["year"] == 2019, f].to_numpy(),
                   real_df.loc[real_df["year"] == 2021, f].to_numpy())
    assert real_pair.iloc[0]["ks_statistic"] == pytest.approx(ref.statistic, abs=1e-12)
    assert real_pair.iloc[0]["p_value"] == pytest.approx(ref.pvalue, rel=1e-6, abs=1e-12)


@pytest.fixture(scope="module")
def real_matrices(real_small):
    return drift_matrix(real_small, list(config.ALL_YEARS))


def test_real_drift_matrix_8x8_symmetric_zero_diag(real_matrices):
    years = list(range(2014, 2022))
    for m in real_matrices:
        assert m.shape == (8, 8)
        assert [int(y) for y in m.index] == years
        assert [int(y) for y in m.columns] == years
        arr = m.to_numpy(dtype=float)
        assert np.allclose(arr, arr.T)
        assert np.all(np.diag(arr) == 0.0)
        assert np.all((arr >= 0) & (arr <= 1))


def test_real_top_features_train_vs_test(real_small, real_feature_names):
    out = top_drifting_features(real_small, list(config.TRAIN_YEARS),
                                list(config.TEST_YEARS), n=20)
    assert list(out.columns) == TOP_COLUMNS
    assert set(out["compare_year"].astype(int)) == set(config.TEST_YEARS)
    assert (out.groupby("compare_year").size() <= 20).all()
    assert set(out["feature"]) <= set(real_feature_names)
    assert not (set(out["feature"]) & META)
    assert out["ks_statistic"].between(0, 1).all()
    assert out["p_value"].between(0, 1).all()

**Done when:** `python -m src.main` loads all 16 files and logs and saves a per-year summary that matches the `AGENTS.md` table. The Step 1 tests pass, and `docs/step1_data_summary.md` reports the real numbers.

---

## Step 2: Handle Data Drift

**Goal:** Measure feature drift across the years with the Kolmogorov–Smirnov (KS) test, find the features that drift most, and find the years that differ most. The assignment tasks are "Split by Year" (planned here and done in Step 3) and "Monitoring Drift". Concept drift shows up as the per-year performance drop in Step 6 and is discussed there and in Step 7.

**Approach** (`src/drift.py`, using `scipy.stats.ks_2samp`):
- `ks_drift(df: pd.DataFrame, years_a: Sequence[int], years_b: Sequence[int]) -> pd.DataFrame`: for every feature column, runs the two-sample KS test between the rows of `years_a` and the rows of `years_b`. It returns columns `feature`, `ks_statistic`, `p_value`, sorted by `ks_statistic` (descending). A feature that is constant and **equal** in both samples gets statistic 0.0 and p-value 1.0 without calling scipy. Metadata columns are never tested.
- `drift_matrix(df: pd.DataFrame, years: Sequence[int], alpha: float = 0.05) -> tuple[pd.DataFrame, pd.DataFrame]`: two year × year matrices for every pair of years: the **mean KS statistic** over all features, and the **share of features with p < alpha**. Both are symmetric with a zero diagonal (0.0 for the share).
- `top_drifting_features(df: pd.DataFrame, reference_years: Sequence[int], compare_years: Sequence[int], n: int = 20) -> pd.DataFrame`: KS of the training years (reference) against each later year. It returns the top `n` features per compare year (columns `compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`).
- `main` runs `drift_matrix` over 2014–2021 and `top_drifting_features(TRAIN_YEARS → each TEST_YEAR)`, and saves `results/step2_drift_mean_ks.csv`, `results/step2_drift_share_significant.csv` and `results/step2_top_drifting_features.csv`. (KS is run on the full rows. If it is too slow, an optional `max_rows_per_year: int | None` argument may subsample with `RANDOM_STATE`, and the report must say so.)

**Files created/changed:** `src/drift.py` (new), `src/main.py`, `docs/step2_drift_analysis.md` (how drift was measured, the top drifting features, which years differ most, and the matrices from a real run).

**Data split / leakage notes:** This step reads all years, including test years, **for analysis only** (guard 7, R14). No output of `drift.py` is used to select, drop or weight features or to choose models. `drift.py` is imported only by `main.py`, and the models in Steps 3–7 use all 1,848 features.

**How it will be tested** (`tests/test_step2_drift.py`; log in `tests/step2_test_log.md`):
- *Synthetic:*
  - Identical samples in two years give statistic 0 for every feature.
  - Two years where one feature takes non-overlapping values (e.g. all 0 vs. all 5) give statistic 1.0 for that feature, which ranks first.
  - A small hand-made case matches `scipy.stats.ks_2samp` directly.
  - A constant, equal feature gives statistic 0 and p-value 1 without an error.
  - The `drift_matrix` outputs are symmetric with a zero diagonal and indexed by year.
  - `label`, `year` and `source_file` never appear in the `feature` column.
  - `top_drifting_features` returns at most `n` rows per compare year, sorted by statistic.
  - (Static) `preprocessing.py`, `models.py`, `evaluation.py` and `sustainable.py` do not import `drift`.
- *Real data (required if `input_data/` exists):* the matrices are 8 × 8 for 2014–2021, and all statistics are in [0, 1]. Each list of top features contains only names from the 1,848 feature columns. (It may use `max_rows_per_year` for speed.)

**Done when:** The three drift tables are written from a real run. `docs/step2_drift_analysis.md` names the most-drifting features and the most different years. The Step 2 tests pass.

150:def get_feature_columns(df: pd.DataFrame) -> list[str]:
151-    """Return every column except the metadata and ID columns, in order.
152-
153-    ``apkname`` (``ID_COLUMN``) is excluded too, so it can never be returned
154-    as a feature even if a raw frame that still has it is passed in.
155-    """
156-    excluded = {*META_COLUMNS, ID_COLUMN}
157-    return [c for c in df.columns if c not in excluded]
158-
159-
160-def load_dataset(data_dir: Path) -> pd.DataFrame:
161-    """Load every CSV file in ``data_dir`` and combine them into one DataFrame.
162-
163-    Files are processed in sorted name order, and rows keep that order.
164-
165-    Raises:
```

### Tool call: Bash (2026-10-28T21:41:29.856Z)

```
{
  "command": "sed -n 186,310p tests/test_step2_drift.py; python -c \"import scipy,inspect; from scipy.stats import _stats_py as s; src=inspect.getsource(s.ks_2samp); import re; print(scipy.__version__); print([l for l in src.splitlines() if 'Exact' in l or 'max(n1' in l or '10000' in l])\""
}
```

### Tool result (2026-10-28T21:41:32.971Z)

```
# ---------------------------------------------------------------------------
# drift_matrix: synthetic
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def matrix_frame():
    return random_frame([2014, 2015, 2016, 2017], n_rows=40, n_features=6, seed=5,
                        shift_per_year=1)


@pytest.fixture(scope="module")
def matrices(matrix_frame):
    return drift_matrix(matrix_frame, [2014, 2015, 2016, 2017])


def test_drift_matrix_returns_two_year_by_year_frames(matrices):
    years = [2014, 2015, 2016, 2017]
    assert isinstance(matrices, tuple) and len(matrices) == 2
    for m in matrices:
        assert isinstance(m, pd.DataFrame)
        assert m.shape == (4, 4)
        assert [int(y) for y in m.index] == years
        assert [int(y) for y in m.columns] == years


def test_drift_matrix_symmetric_with_zero_diagonal(matrices):
    for m in matrices:
        arr = m.to_numpy(dtype=float)
        assert np.allclose(arr, arr.T)
        assert np.all(np.diag(arr) == 0.0)


def test_drift_matrix_values_in_unit_interval(matrices):
    for m in matrices:
        arr = m.to_numpy(dtype=float)
        assert np.all((arr >= 0) & (arr <= 1))


def test_drift_matrix_mean_ks_equals_mean_of_ks_drift(matrix_frame, matrices):
    mean_ks, share = matrices
    for a, b in ((2014, 2017), (2015, 2016)):
        ref = ks_drift(matrix_frame, [a], [b])
        assert mean_ks.loc[a, b] == pytest.approx(ref["ks_statistic"].mean(), abs=1e-12)
        assert share.loc[a, b] == pytest.approx((ref["p_value"] < 0.05).mean(), abs=1e-12)


def test_drift_matrix_alpha_changes_share():
    df = random_frame([2014, 2015, 2016], n_rows=40, n_features=6, seed=5, shift_per_year=1)
    _, s_strict = drift_matrix(df, [2014, 2015, 2016], alpha=1e-12)
    _, s_loose = drift_matrix(df, [2014, 2015, 2016], alpha=1.0)
    assert (s_strict.to_numpy() <= s_loose.to_numpy()).all()
    ref = ks_drift(df, [2014], [2016])
    assert s_loose.loc[2014, 2016] == pytest.approx((ref["p_value"] < 1.0).mean())


def test_drift_matrix_identical_years_give_zero():
    vals = {"a": [0, 1, 2, 3], "b": [5, 5, 1, 0]}
    df = make_frame({2014: vals, 2015: vals, 2016: vals})
    mean_ks, share = drift_matrix(df, [2014, 2015, 2016])
    assert (mean_ks.to_numpy() == 0).all()
    assert (share.to_numpy() == 0).all()


# ---------------------------------------------------------------------------
# top_drifting_features: synthetic
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def top_frame():
    return random_frame([2014, 2015, 2016, 2017, 2018], n_rows=30, n_features=8,
                        seed=9, shift_per_year=1)


def test_top_drifting_features_columns_and_at_most_n_per_year(top_frame):
    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=3)
    assert list(out.columns) == TOP_COLUMNS
    assert set(out["compare_year"].astype(int)) == {2017, 2018}
    assert (out.groupby("compare_year").size() <= 3).all()
    # n larger than the number of features: all features, never more
    out_big = top_drifting_features(top_frame, [2014, 2015, 2016], [2017], n=50)
    assert len(out_big) == 8


def test_top_drifting_features_sorted_within_year(top_frame):
    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=5)
    for _, grp in out.groupby("compare_year"):
        s = grp["ks_statistic"].to_numpy()
        assert np.all(s[:-1] >= s[1:])


def test_top_drifting_features_match_ks_drift_and_means(top_frame):
    ref_years = [2014, 2015, 2016]
    out = top_drifting_features(top_frame, ref_years, [2018], n=4)
    full = ks_drift(top_frame, ref_years, [2018])
    # the top-n statistics equal the n largest statistics from ks_drift
    assert np.allclose(sorted(out["ks_statistic"], reverse=True),
                       full["ks_statistic"].to_numpy()[:4])
    ref_rows = top_frame[top_frame["year"].isin(ref_years)]
    cmp_rows = top_frame[top_frame["year"] == 2018]
    full = full.set_index("feature")
    for _, row in out.iterrows():
        f = row["feature"]
        assert row["ks_statistic"] == pytest.approx(full.loc[f, "ks_statistic"])
        assert row["p_value"] == pytest.approx(full.loc[f, "p_value"])
        assert row["mean_reference"] == pytest.approx(ref_rows[f].mean())
        assert row["mean_compare"] == pytest.approx(cmp_rows[f].mean())


def test_top_drifting_features_ranks_shifted_feature_first():
    df = make_frame({
        2014: {"stable": [1, 2, 3, 4], "moved": [0, 0, 0, 0]},
        2015: {"stable": [1, 2, 3, 4], "moved": [0, 0, 0, 0]},
        2017: {"stable": [1, 2, 3, 4], "moved": [5, 5, 5, 5]},
    })
    out = top_drifting_features(df, [2014, 2015], [2017], n=1)
    assert len(out) == 1
    assert out.iloc[0]["feature"] == "moved"
    assert out.iloc[0]["ks_statistic"] == pytest.approx(1.0)


def test_top_drifting_features_excludes_metadata(top_frame):
    out = top_drifting_features(top_frame, [2014, 2015, 2016], [2017, 2018], n=20)
    assert not (set(out["feature"]) & META)


# ---------------------------------------------------------------------------
1.18.1
['    sample sizes are less than 10000; otherwise, the asymptotic method is used.', "    MAX_AUTO_N = 10000  # 'auto' will attempt to be exact if n1,n2 <= MAX_AUTO_N"]
```

### Tool call: Bash (2026-10-28T21:41:38.356Z)

```
{
  "command": "python -c \"\nimport inspect; from scipy.stats import _stats_py as s; src=inspect.getsource(s)\nimport re; print([l.strip() for l in src.splitlines() if 'unsuccessful' in l or 'warn' in l.lower() and 'ks' in l.lower()][:10])\""
}
```

### Tool result (2026-10-28T21:41:41.044Z)

```
['warnings.warn(f"ks_2samp: Exact calculation unsuccessful. "']
```

### Tool call: Bash (2026-10-28T21:42:14.938Z)

```
{
  "command": "grep -n \"load_dataset\\|ignore_index\\|LABEL_COLUMN\\|dtype\" src/data_loading.py | head -20; cat requirements.txt; git log --oneline | head -3"
}
```

### Tool result (2026-10-28T21:42:15.927Z)

```
24:    LABEL_COLUMN,
96:    # 2. Read the header first, so every column can get an explicit dtype,
109:    dtypes = {col: FEATURE_DTYPE for col in header[1:]}
110:    dtypes[ID_COLUMN] = str
111:    raw = pd.read_csv(path, dtype=dtypes)
118:    df[YEAR_COLUMN] = np.full(len(df), year, dtype=np.int16)
119:    df[LABEL_COLUMN] = np.full(len(df), label, dtype=np.int8)
160:def load_dataset(data_dir: Path) -> pd.DataFrame:
190:    combined = pd.concat(list(frames.values()), ignore_index=True)
218:        [YEAR_COLUMN, LABEL_COLUMN, SOURCE_FILE_COLUMN], sort=True, observed=True
228:                files = pd.Series(dtype=int)
265:        labels = group[LABEL_COLUMN]
# Python 3.12 dependencies for IT348 Project 2
pandas>=2.2
numpy>=1.26
scikit-learn>=1.4
scipy>=1.12
pytest>=8.0
matplotlib>=3.8
992e87e [lead] Step 2 decision log
4976d4a [tester] Add Step 2 drift tests and test log (29 passed, 4 skipped until Steps 3-7 exist)
41143a9 [reviewer] Step 2 review
```

### Tool call: Write (2026-10-28T21:43:14.429Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\drift.py",
  "content": "\"\"\"Step 2: Handle Data Drift.\n\nMeasures feature drift across the years with the two-sample\nKolmogorov-Smirnov (KS) test (``scipy.stats.ks_2samp``):\n\n- ``ks_drift``: KS test of every feature between two groups of years.\n- ``drift_pairs``: one row of drift summaries per pair of years (sample\n  sizes, features tested, mean KS over all / tested features, share p < alpha).\n- ``drift_matrix``: year x year matrices of the mean KS statistic and of the\n  share of features whose KS p-value is below ``alpha``.\n- ``top_drifting_features``: the features that drift most between the\n  reference (training) years and each later year.\n- ``tested_feature_mask``: which features are actually KS-tested for a pair\n  of samples (i.e. not constant-and-equal in both).\n- ``plot_drift_heatmap``: optional figure of a year x year matrix.\n\nThe **KS statistic** (the effect size, 0 = same distribution, 1 = no\noverlap) is the main drift measure. The share of features with p < alpha is\nsecondary: it is **uncorrected** for the ~1,848 tests per pair (about 5% of\nthe tested features are expected below 0.05 with no drift at all), it grows\nwith the sample size, and KS p-values are conservative for these discrete,\nheavily tied counts. Compare cells only when the sample sizes are equal\n(``max_rows_per_year``).\n\nLeakage guard 7 (PLAN.md, R14): these results are for analysis and reporting\nonly. They read every year, including the test years, so they must never be\nused to select, drop or weight features or to choose models. Only\n``src/main.py`` imports this module.\n\"\"\"\n\nfrom __future__ import annotations\n\nimport logging\nimport warnings\nfrom collections.abc import Sequence\nfrom itertools import combinations\nfrom pathlib import Path\n\nimport numpy as np\nimport pandas as pd\nfrom scipy.stats import ks_2samp\n\nfrom src.config import (\n    ID_COLUMN,\n    LABEL_COLUMN,\n    META_COLUMNS,\n    RANDOM_STATE,\n    YEAR_COLUMN,\n)\nfrom src.data_loading import get_feature_columns\n\nlogger = logging.getLogger(__name__)\n\nKS_COLUMNS = [\"feature\", \"ks_statistic\", \"p_value\"]\nTOP_COLUMNS = [\n    \"compare_year\",\n    \"feature\",\n    \"ks_statistic\",\n    \"p_value\",\n    \"mean_reference\",\n    \"mean_compare\",\n]\nPAIR_COLUMNS = [\n    \"year_a\",\n    \"year_b\",\n    \"n_rows_a\",\n    \"n_rows_b\",\n    \"n_features_tested\",\n    \"mean_ks_all\",\n    \"mean_ks_tested\",\n    \"share_p_below_alpha\",\n]\n\n# The default ``method`` of the public functions is scipy's own default\n# (\"auto\": exact p-values when both samples have <= 10,000 rows), so their\n# results equal a plain ``ks_2samp`` call. The pipeline (``src/main.py``)\n# passes PIPELINE_KS_METHOD instead: the asymptotic p-value is fast, needs no\n# warning suppression, and the exact p-value is not exact for tied, discrete\n# counts anyway (review R3).\nDEFAULT_KS_METHOD = \"auto\"\nPIPELINE_KS_METHOD = \"asymp\"\n\n# A KS statistic above 0.1 means the two empirical CDFs differ by more than\n# 10 percentage points somewhere, e.g. 10% more apps use the API call at all.\n# With 3,000+ rows per side this is far above the sampling noise floor\n# (about 1/sqrt(n) ~ 0.02-0.03), so it marks a feature with a practically\n# large shift, not just a statistically significant one (review R7).\nLARGE_KS_THRESHOLD = 0.1\n\n# Columns that must never be KS-tested (leakage guard 5): the metadata added\n# during loading plus the apkname identifier.\n_FORBIDDEN_COLUMNS = frozenset({*META_COLUMNS, ID_COLUMN})\n\n\n# --- Input checks ------------------------------------------------------------\ndef _checked_features(df: pd.DataFrame) -> list[str]:\n    \"\"\"Return the feature columns of ``df`` after explicit leakage checks.\n\n    Raises:\n        ValueError: if a metadata column or ``apkname`` would be tested, or\n            if ``df`` has no feature columns at all.\n    \"\"\"\n    features = get_feature_columns(df)\n    # Guard 5 (review R5): never test label/year/source_file/apkname, even if\n    # get_feature_columns were changed or a raw frame were passed in.\n    forbidden = sorted(_FORBIDDEN_COLUMNS.intersection(features))\n    if forbidden:\n        raise ValueError(f\"Metadata/ID columns must not be KS-tested: {forbidden}\")\n    if not features:\n        raise ValueError(\"The DataFrame has no feature columns to test\")\n    return features\n\n\ndef _checked_years(years: Sequence[int], name: str) -> list[int]:\n    \"\"\"Return ``years`` as ints; raise ValueError if empty or duplicated.\"\"\"\n    years = [int(y) for y in years]\n    if not years:\n        raise ValueError(f\"{name} is empty\")\n    if len(set(years)) != len(years):\n        raise ValueError(f\"{name} contains duplicate years: {years}\")\n    return years\n\n\ndef _check_max_rows(max_rows_per_year: int | None) -> None:\n    \"\"\"``max_rows_per_year`` must be None or an integer >= 2 (one row per class).\"\"\"\n    if max_rows_per_year is not None and int(max_rows_per_year) < 2:\n        raise ValueError(\n            f\"max_rows_per_year must be None or at least 2, got {max_rows_per_year}\"\n        )\n\n\n# --- Row extraction and KS core ----------------------------------------------\ndef _year_positions(\n    df: pd.DataFrame, years: Sequence[int], max_rows_per_year: int | None = None\n) -> np.ndarray:\n    \"\"\"Row positions of ``years``, optionally subsampled per year.\n\n    With ``max_rows_per_year``, each year keeps at most\n    ``max_rows_per_year // 2`` rows per class (benign / malware), drawn\n    without replacement with a generator seeded with ``RANDOM_STATE``. Each\n    (year, class) group uses its own generator with that seed, so a year's\n    subsample does not depend on which other years are requested. A class\n    with fewer rows keeps all of them.\n\n    Raises:\n        ValueError: if ``years`` is empty or no row has one of those years.\n    \"\"\"\n    years = [int(y) for y in years]\n    if not years:\n        raise ValueError(\"An empty list of years was given\")\n    year_values = df[YEAR_COLUMN].to_numpy()\n    positions = np.flatnonzero(np.isin(year_values, years))\n    if positions.size == 0:\n        raise ValueError(f\"No rows found for years {years}\")\n    if max_rows_per_year is None:\n        return positions\n\n    # Class-stratified subsample: equal benign/malware counts in every year.\n    per_class = int(max_rows_per_year) // 2\n    label_values = df[LABEL_COLUMN].to_numpy()\n    kept = []\n    for year in sorted(set(years)):\n        for label in np.unique(label_values[positions]):\n            group = positions[\n                (year_values[positions] == year) & (label_values[positions] == label)\n            ]\n            if group.size > per_class:\n                rng = np.random.default_rng(RANDOM_STATE)\n                group = rng.choice(group, size=per_class, replace=False)\n            kept.append(group)\n    return np.sort(np.concatenate(kept))\n\n\ndef _year_rows(\n    df: pd.DataFrame,\n    years: Sequence[int],\n    features: list[str],\n    max_rows_per_year: int | None = None,\n) -> np.ndarray:\n    \"\"\"Return the feature values of the rows whose year is in ``years``.\n\n    Raises:\n        ValueError: if ``years`` is empty or no row has one of those years.\n    \"\"\"\n    positions = _year_positions(df, years, max_rows_per_year)\n    columns = df.columns.get_indexer(features)\n    return df.iloc[positions, columns].to_numpy()\n\n\ndef _constant_equal(a: np.ndarray, b: np.ndarray) -> np.ndarray:\n    \"\"\"Boolean mask of columns that are constant **and equal** in both samples.\"\"\"\n    a_min, a_max = a.min(axis=0), a.max(axis=0)\n    b_min, b_max = b.min(axis=0), b.max(axis=0)\n    return (a_min == a_max) & (b_min == b_max) & (a_min == b_min)\n\n\ndef _ks_arrays(\n    a: np.ndarray,\n    b: np.ndarray,\n    features: list[str],\n    method: str = DEFAULT_KS_METHOD,\n) -> pd.DataFrame:\n    \"\"\"Run the KS test column by column on two 2-D arrays (rows x features).\n\n    Columns that are constant **and equal** in both samples (for these count\n    features, mostly API calls that are never used, i.e. all zero) cannot\n    drift: they get statistic 0.0 and p-value 1.0 without calling scipy.\n    Every other column is tested with ``scipy.stats.ks_2samp`` (two-sided,\n    with the given ``method``). The returned frame has an extra boolean\n    column ``tested`` that the public functions drop or summarize.\n    \"\"\"\n    n_features = len(features)\n    stats = np.zeros(n_features, dtype=np.float64)\n    pvals = np.ones(n_features, dtype=np.float64)\n\n    # 1. Find the columns that are constant and equal in both samples.\n    tested = ~_constant_equal(a, b)\n    to_test = np.flatnonzero(tested)\n\n    # 2. Run the KS test on the remaining columns. scipy vectorizes over\n    #    axis=0, giving the same result as one call per column.\n    if to_test.size:\n        if method == \"asymp\":\n            result = ks_2samp(a[:, to_test], b[:, to_test], axis=0, method=method)\n        else:\n            # Only the exact path can emit this warning: for mid-size samples\n            # scipy falls back to the asymptotic p-value, which is expected.\n            with warnings.catch_warnings():\n                warnings.filterwarnings(\n                    \"ignore\", message=\".*Exact calculation unsuccessful.*\",\n                    category=RuntimeWarning,\n                )\n                result = ks_2samp(a[:, to_test], b[:, to_test], axis=0, method=method)\n        stats[to_test] = np.atleast_1d(result.statistic)\n        pvals[to_test] = np.atleast_1d(result.pvalue)\n\n    return pd.DataFrame(\n        {\"feature\": features, \"ks_statistic\": stats, \"p_value\": pvals, \"tested\": tested}\n    )\n\n\ndef _sort_by_statistic(table: pd.DataFrame) -> pd.DataFrame:\n    \"\"\"Sort by KS statistic (descending), ties broken by feature name.\"\"\"\n    return table.sort_values(\n        [\"ks_statistic\", \"feature\"], ascending=[False, True], kind=\"mergesort\"\n    ).reset_index(drop=True)\n\n\n# --- Public API --------------------------------------------------------------\ndef ks_drift(\n    df: pd.DataFrame,\n    years_a: Sequence[int],\n    years_b: Sequence[int],\n    max_rows_per_year: int | None = None,\n    method: str = DEFAULT_KS_METHOD,\n) -> pd.DataFrame:\n    \"\"\"Two-sample KS test of every feature between ``years_a`` and ``years_b``.\n\n    Metadata columns (``label``, ``year``, ``source_file``) and ``apkname``\n    are never tested (checked explicitly).\n\n    Args:\n        max_rows_per_year: if set, each year is first subsampled to at most\n            this many rows, class-stratified and seeded with ``RANDOM_STATE``.\n        method: ``ks_2samp`` method (\"auto\", \"exact\" or \"asymp\").\n\n    Returns:\n        Columns ``feature``, ``ks_statistic``, ``p_value``, sorted by\n        ``ks_statistic`` (descending).\n\n    Raises:\n        ValueError: if either list of years is empty or has no rows, or the\n            frame has no (or forbidden) feature columns.\n    \"\"\"\n    _check_max_rows(max_rows_per_year)\n    features = _checked_features(df)\n    a = _year_rows(df, years_a, features, max_rows_per_year)\n    b = _year_rows(df, years_b, features, max_rows_per_year)\n    return _sort_by_statistic(_ks_arrays(a, b, features, method))[KS_COLUMNS]\n\n\ndef tested_feature_mask(\n    df: pd.DataFrame,\n    years_a: Sequence[int],\n    years_b: Sequence[int],\n    max_rows_per_year: int | None = None,\n) -> pd.Series:\n    \"\"\"Which features are KS-tested (not constant-and-equal) for two samples.\n\n    Returns:\n        Boolean Series indexed by feature name, in column order.\n    \"\"\"\n    _check_max_rows(max_rows_per_year)\n    features = _checked_features(df)\n    a = _year_rows(df, years_a, features, max_rows_per_year)\n    b = _year_rows(df, years_b, features, max_rows_per_year)\n    return pd.Series(~_constant_equal(a, b), index=features, name=\"tested\")\n\n\ndef drift_pairs(\n    df: pd.DataFrame,\n    years: Sequence[int],\n    alpha: float = 0.05,\n    max_rows_per_year: int | None = None,\n    method: str = DEFAULT_KS_METHOD,\n) -> pd.DataFrame:\n    \"\"\"Drift summaries for every pair of ``years`` (one row per pair).\n\n    For each pair, every feature is KS-tested (one year's rows against the\n    other's) and these are kept:\n\n    - ``n_rows_a`` / ``n_rows_b``: rows per side (after any subsample);\n    - ``n_features_tested``: features that are not constant-and-equal;\n    - ``mean_ks_all``: mean KS statistic over **all** features (the\n      constant-and-equal ones count as 0, which pulls the mean down);\n    - ``mean_ks_tested``: mean KS statistic over the tested features only;\n    - ``share_p_below_alpha``: share of all features with p < alpha,\n      **uncorrected** for multiple tests and dependent on the sample size.\n\n    Raises:\n        ValueError: on duplicate years, an alpha outside (0, 1], an invalid\n            ``max_rows_per_year`` or no / forbidden feature columns.\n    \"\"\"\n    years = _checked_years(years, \"years\")\n    # alpha = 1.0 is allowed (every tested feature with p < 1 counts); 0 or\n    # less and above 1 make no sense for a significance level.\n    if not 0.0 < alpha <= 1.0:\n        raise ValueError(f\"alpha must be in (0, 1], got {alpha}\")\n    _check_max_rows(max_rows_per_year)\n    features = _checked_features(df)\n\n    # 1. Extract (and, if asked, subsample) each year's rows once, not per pair.\n    per_year = {\n        year: _year_rows(df, [year], features, max_rows_per_year) for year in years\n    }\n\n    # 2. KS-test every pair once (the test is symmetric) and summarize it.\n    rows = []\n    for year_a, year_b in combinations(years, 2):\n        a, b = per_year[year_a], per_year[year_b]\n        table = _ks_arrays(a, b, features, method)\n        tested = table[\"tested\"].to_numpy()\n        n_tested = int(tested.sum())\n        row = {\n            \"year_a\": year_a,\n            \"year_b\": year_b,\n            \"n_rows_a\": len(a),\n            \"n_rows_b\": len(b),\n            \"n_features_tested\": n_tested,\n            \"mean_ks_all\": float(table[\"ks_statistic\"].mean()),\n            \"mean_ks_tested\": (\n                float(table.loc[tested, \"ks_statistic\"].mean()) if n_tested else 0.0\n            ),\n            \"share_p_below_alpha\": float((table[\"p_value\"] < alpha).mean()),\n        }\n        rows.append(row)\n        logger.info(\n            \"KS %d vs %d (%d vs %d rows): %d features tested, mean KS all %.4f, \"\n            \"tested %.4f, uncorrected share p<%.2f %.3f\",\n            year_a, year_b, row[\"n_rows_a\"], row[\"n_rows_b\"], n_tested,\n            row[\"mean_ks_all\"], row[\"mean_ks_tested\"], alpha,\n            row[\"share_p_below_alpha\"],\n        )\n    return pd.DataFrame(rows, columns=PAIR_COLUMNS)\n\n\ndef pairs_to_matrix(pairs: pd.DataFrame, years: Sequence[int], column: str) -> pd.DataFrame:\n    \"\"\"Turn one column of ``drift_pairs`` output into a symmetric year x year matrix.\n\n    The diagonal is 0.0, and the index and columns are the years.\n    \"\"\"\n    years = [int(y) for y in years]\n    matrix = pd.DataFrame(0.0, index=years, columns=years)\n    matrix.index.name = YEAR_COLUMN\n    matrix.columns.name = YEAR_COLUMN\n    for row in pairs.itertuples(index=False):\n        value = float(getattr(row, column))\n        matrix.loc[row.year_a, row.year_b] = matrix.loc[row.year_b, row.year_a] = value\n    return matrix\n\n\ndef drift_matrix(\n    df: pd.DataFrame,\n    years: Sequence[int],\n    alpha: float = 0.05,\n    max_rows_per_year: int | None = None,\n    method: str = DEFAULT_KS_METHOD,\n) -> tuple[pd.DataFrame, pd.DataFrame]:\n    \"\"\"Year x year drift matrices over every pair of ``years``.\n\n    Two summaries per pair (see ``drift_pairs``):\n\n    - the **mean KS statistic** over all features (the main drift measure;\n      constant-and-equal features count as 0), and\n    - the **share of features with p < alpha** (secondary, uncorrected for\n      multiple tests and dependent on the sample size).\n\n    Use ``max_rows_per_year`` (class-stratified, seeded with\n    ``RANDOM_STATE``) to give every pair the same sample size, so that\n    cells are comparable.\n\n    Returns:\n        ``(mean_ks, share_significant)``: both symmetric, indexed and\n        columned by year, with a 0.0 diagonal.\n    \"\"\"\n    pairs = drift_pairs(df, years, alpha, max_rows_per_year, method)\n    years = [int(y) for y in years]\n    return (\n        pairs_to_matrix(pairs, years, \"mean_ks_all\"),\n        pairs_to_matrix(pairs, years, \"share_p_below_alpha\"),\n    )\n\n\ndef top_drifting_features(\n    df: pd.DataFrame,\n    reference_years: Sequence[int],\n    compare_years: Sequence[int],\n    n: int = 20,\n    max_rows_per_year: int | None = None,\n    method: str = DEFAULT_KS_METHOD,\n) -> pd.DataFrame:\n    \"\"\"The ``n`` most-drifting features between the reference years and each compare year.\n\n    The rows of all ``reference_years`` (pooled, e.g. the training years\n    2014-2016) are KS-tested against the rows of each compare year on its own.\n\n    Returns:\n        Columns ``compare_year``, ``feature``, ``ks_statistic``, ``p_value``,\n        ``mean_reference``, ``mean_compare``; at most ``n`` rows per compare\n        year, sorted by ``ks_statistic`` (descending) within each year.\n\n    Raises:\n        ValueError: if ``n < 1``, a list of years has duplicates, or a\n            compare year is also a reference year.\n    \"\"\"\n    if n < 1:\n        raise ValueError(f\"n must be at least 1, got {n}\")\n    reference_years = _checked_years(reference_years, \"reference_years\")\n    compare_years = [int(y) for y in compare_years]\n    if len(set(compare_years)) != len(compare_years):\n        raise ValueError(f\"compare_years contains duplicate years: {compare_years}\")\n    overlap = sorted(set(reference_years) & set(compare_years))\n    if overlap:\n        raise ValueError(f\"compare_years overlap reference_years: {overlap}\")\n    _check_max_rows(max_rows_per_year)\n    features = _checked_features(df)\n\n    # 1. The pooled reference sample and its per-feature means.\n    reference = _year_rows(df, reference_years, features, max_rows_per_year)\n    reference_means = pd.Series(reference.mean(axis=0), index=features)\n\n    parts = []\n    for year in compare_years:\n        # 2. KS-test the reference against this one year and keep the top n.\n        compare = _year_rows(df, [year], features, max_rows_per_year)\n        table = _sort_by_statistic(\n            _ks_arrays(reference, compare, features, method)\n        ).head(n)[KS_COLUMNS]\n        compare_means = pd.Series(compare.mean(axis=0), index=features)\n\n        # 3. Add the mean count in each sample, to show the direction of drift.\n        table.insert(0, \"compare_year\", year)\n        table[\"mean_reference\"] = reference_means.loc[table[\"feature\"]].to_numpy()\n        table[\"mean_compare\"] = compare_means.loc[table[\"feature\"]].to_numpy()\n        parts.append(table)\n        logger.info(\n            \"Top drifting feature vs %d: %s (KS %.4f)\",\n            year, table[\"feature\"].iloc[0], table[\"ks_statistic\"].iloc[0],\n        )\n\n    if not parts:\n        return pd.DataFrame(columns=TOP_COLUMNS)\n    return pd.concat(parts, ignore_index=True)[TOP_COLUMNS]\n\n\ndef plot_drift_heatmap(matrix: pd.DataFrame, path: Path, title: str) -> None:\n    \"\"\"Save a heatmap of a year x year drift matrix as a PNG at ``path``.\n\n    Uses an explicit ``Figure`` with the Agg canvas instead of ``pyplot``, so\n    no display is needed and the global matplotlib backend is not changed.\n    \"\"\"\n    from matplotlib.backends.backend_agg import FigureCanvasAgg\n    from matplotlib.figure import Figure\n\n    path = Path(path)\n    path.parent.mkdir(parents=True, exist_ok=True)\n    values = matrix.to_numpy(dtype=float)\n    labels = [str(y) for y in matrix.index]\n\n    fig = Figure(figsize=(7, 6))\n    FigureCanvasAgg(fig)\n    ax = fig.add_subplot()\n    image = ax.imshow(values, cmap=\"viridis\")\n    ax.set_xticks(range(len(labels)), labels=labels)\n    ax.set_yticks(range(len(labels)), labels=labels)\n    # Write each value in its cell; dark text on light cells, light on dark.\n    threshold = values.max() / 2 if values.size else 0\n    for i in range(values.shape[0]):\n        for j in range(values.shape[1]):\n            ax.text(\n                j, i, f\"{values[i, j]:.3f}\", ha=\"center\", va=\"center\", fontsize=8,\n                color=\"black\" if values[i, j] > threshold else \"white\",\n            )\n    fig.colorbar(image, ax=ax)\n    ax.set_title(title, fontsize=10)\n    fig.tight_layout()\n    fig.savefig(path, dpi=120)\n"
}
```

### Tool result (2026-10-28T21:43:14.582Z)

```
The file C:\Users\micha\IT348_Project2\src\drift.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

### Tool call: Bash (2026-10-28T21:43:35.091Z)

```
{
  "command": "python - <<'EOF'\nimport re\np='src/main.py'\ns=open(p,encoding='utf-8').read()\nstart=s.index('def run_drift_analysis(')\nend=s.index('if __name__ == \"__main__\":')\nnew='''# Rows per year for the year x year matrix. 3,000 is the size of the smallest\n# years (2019-2021), so every pair is compared at the same sample size and the\n# cells are comparable (review R1). Class-stratified: 1,500 benign + 1,500\n# malware per year, seeded with RANDOM_STATE.\nMATRIX_ROWS_PER_YEAR = 3000\n\n\ndef run_drift_analysis(\n    df: pd.DataFrame,\n    results_dir: Path,\n    alpha: float = 0.05,\n    n_top: int = 20,\n    max_rows_per_year: int | None = MATRIX_ROWS_PER_YEAR,\n) -> None:\n    \"\"\"Step 2: KS drift analysis over all years; saves tables and figures.\n\n    The year x year matrices use at most ``max_rows_per_year`` rows per year\n    (class-stratified, ``RANDOM_STATE``); the training-vs-test comparison\n    uses all rows. KS p-values use ``method=\"asymp\"``.\n\n    Writes ``step2_drift_mean_ks.csv``, ``step2_drift_mean_ks_tested.csv``,\n    ``step2_drift_share_significant.csv``, ``step2_drift_pairs.csv``,\n    ``step2_top_drifting_features.csv``, ``step2_train_vs_test_summary.csv``\n    and ``step2_drift_mean_ks.png`` to ``results_dir``.\n    \"\"\"\n    start = time.perf_counter()\n    results_dir.mkdir(parents=True, exist_ok=True)\n    years = list(config.ALL_YEARS)\n\n    # 1. Year x year drift over 2014-2021 on equal-size, class-stratified\n    #    subsamples. The KS statistic is the main measure; the share of\n    #    features with p < alpha is secondary and uncorrected.\n    pairs = drift_pairs(\n        df, years, alpha=alpha, max_rows_per_year=max_rows_per_year,\n        method=PIPELINE_KS_METHOD,\n    )\n    mean_ks = pairs_to_matrix(pairs, years, \"mean_ks_all\")\n    mean_ks_tested = pairs_to_matrix(pairs, years, \"mean_ks_tested\")\n    share_sig = pairs_to_matrix(pairs, years, \"share_p_below_alpha\")\n    logger.info(\"Step 2 mean KS over all features (year x year):\\\\n%s\", mean_ks.round(4))\n    logger.info(\n        \"Step 2 mean KS over tested features (year x year):\\\\n%s\",\n        mean_ks_tested.round(4),\n    )\n    logger.info(\n        \"Step 2 uncorrected share of features with p < %.2f (year x year):\\\\n%s\",\n        alpha, share_sig.round(3),\n    )\n    pairs.to_csv(results_dir / \"step2_drift_pairs.csv\", index=False)\n    mean_ks.to_csv(results_dir / \"step2_drift_mean_ks.csv\")\n    mean_ks_tested.to_csv(results_dir / \"step2_drift_mean_ks_tested.csv\")\n    share_sig.to_csv(results_dir / \"step2_drift_share_significant.csv\")\n    rows_label = (\n        f\"{max_rows_per_year:,} rows per year\" if max_rows_per_year else \"all rows\"\n    )\n    plot_drift_heatmap(\n        mean_ks,\n        results_dir / \"step2_drift_mean_ks.png\",\n        f\"Mean KS statistic over all {len(get_feature_columns(df)):,} features\\\\n\"\n        f\"(year x year, {rows_label}, class-stratified)\",\n    )\n\n    # 2. Training years (pooled, all rows) vs. each test year (all rows), for\n    #    every feature. The full ranking gives a per-year summary; the top\n    #    n_top features are saved per year.\n    n_features = len(get_feature_columns(df))\n    ranked = top_drifting_features(\n        df, config.TRAIN_YEARS, config.TEST_YEARS, n=n_features,\n        method=PIPELINE_KS_METHOD,\n    )\n    top = ranked.groupby(\"compare_year\", sort=True).head(n_top).reset_index(drop=True)\n    top.to_csv(results_dir / \"step2_top_drifting_features.csv\", index=False)\n\n    # 3. One summary row per test year: sample sizes, features tested, mean KS\n    #    over all and over tested features, max KS, the uncorrected share of\n    #    p < alpha, and the number of features with a large KS statistic.\n    train_label = f\"{config.TRAIN_YEARS[0]}-{config.TRAIN_YEARS[-1]}\"\n    year_counts = df[config.YEAR_COLUMN].value_counts()\n    n_reference = int(year_counts.loc[list(config.TRAIN_YEARS)].sum())\n    rows = []\n    for year, group in ranked.groupby(\"compare_year\", sort=True):\n        tested = tested_feature_mask(df, config.TRAIN_YEARS, [year])\n        stats = group.set_index(\"feature\")[\"ks_statistic\"]\n        rows.append({\n            \"reference_years\": train_label,\n            \"compare_year\": int(year),\n            \"n_rows_reference\": n_reference,\n            \"n_rows_compare\": int(year_counts.loc[year]),\n            \"n_features_tested\": int(tested.sum()),\n            \"mean_ks_all\": float(stats.mean()),\n            \"mean_ks_tested\": float(stats.loc[tested[tested].index].mean()),\n            \"max_ks\": float(stats.max()),\n            \"share_p_below_alpha_uncorrected\": float((group[\"p_value\"] < alpha).mean()),\n            f\"n_ks_above_{LARGE_KS_THRESHOLD:g}\": int((stats > LARGE_KS_THRESHOLD).sum()),\n        })\n    summary = pd.DataFrame(rows)\n    summary.to_csv(results_dir / \"step2_train_vs_test_summary.csv\", index=False)\n    logger.info(\n        \"Step 2 training years %s vs. each test year (all rows):\\\\n%s\",\n        train_label, summary.round(4).to_string(index=False),\n    )\n\n    logger.info(\n        \"Step 2 done in %.1f s; saved drift tables and heatmap to %s\",\n        time.perf_counter() - start, results_dir,\n    )\n\n\n'''\ns=s[:start]+new+s[end:]\ns=s.replace('''from src import config\nfrom src.drift import drift_matrix, plot_drift_heatmap, top_drifting_features\nfrom src.data_loading import (\n    get_feature_columns,\n    load_dataset,\n    summarize_dataset,\n    validate_dataset,\n)\n''','''from src import config\nfrom src.data_loading import (\n    get_feature_columns,\n    load_dataset,\n    summarize_dataset,\n    validate_dataset,\n)\nfrom src.drift import (\n    LARGE_KS_THRESHOLD,\n    PIPELINE_KS_METHOD,\n    drift_pairs,\n    pairs_to_matrix,\n    plot_drift_heatmap,\n    tested_feature_mask,\n    top_drifting_features,\n)\n''')\nopen(p,'w',encoding='utf-8').write(s)\nEOF\ngrep -n \"YEAR_COLUMN\" src/config.py | head -2; python -m pytest tests/ -q -x 2>&1 | tail -5"
}
```

### Tool result (2026-10-28T21:43:39.465Z)

```
31:YEAR_COLUMN = "year"
34:META_COLUMNS = (LABEL_COLUMN, YEAR_COLUMN, SOURCE_FILE_COLUMN)
E   SyntaxError: unterminated string literal (detected at line 115)
=========================== short test summary info ===========================
ERROR tests/test_step1_data.py
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!
1 error in 1.32s
```

### Tool call: Bash (2026-10-28T21:43:41.794Z)

```
{
  "command": "sed -n 108,122p src/main.py"
}
```

### Tool result (2026-10-28T21:43:42.725Z)

```
    pairs = drift_pairs(
        df, years, alpha=alpha, max_rows_per_year=max_rows_per_year,
        method=PIPELINE_KS_METHOD,
    )
    mean_ks = pairs_to_matrix(pairs, years, "mean_ks_all")
    mean_ks_tested = pairs_to_matrix(pairs, years, "mean_ks_tested")
    share_sig = pairs_to_matrix(pairs, years, "share_p_below_alpha")
    logger.info("Step 2 mean KS over all features (year x year):
%s", mean_ks.round(4))
    logger.info(
        "Step 2 mean KS over tested features (year x year):
%s",
        mean_ks_tested.round(4),
    )
    logger.info(
```

### Tool call: Bash (2026-10-28T21:43:45.603Z)

```
{
  "command": "python - <<'EOF'\nimport re\np='src/main.py'\ns=open(p,encoding='utf-8').read()\ns=re.sub(r':\\n%s\"', r':\\\\n%s\"', s)\ns=s.replace('features\\n\"\\n        f\"(year','features\\\\n\"\\n        f\"(year')\nopen(p,'w',encoding='utf-8').write(s)\nEOF\npython -c \"import ast;ast.parse(open('src/main.py').read())\" && grep -n '\\\\n' src/main.py; python -m pytest tests/ -q 2>&1 | tail -5"
}
```

### Tool result (2026-10-28T21:43:50.101Z)

```
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "C:\Users\micha\AppData\Local\Programs\Python\Python312\Lib\ast.py", line 52, in parse
    return compile(source, filename, mode, flags,
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<unknown>", line 115
    logger.info("Step 2 mean KS over all features (year x year):
                ^
SyntaxError: unterminated string literal (detected at line 115)
E   SyntaxError: unterminated string literal (detected at line 115)
=========================== short test summary info ===========================
ERROR tests/test_step1_data.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 2.39s
```

### Tool call: Read (2026-10-28T21:43:53.804Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\main.py",
  "offset": 112,
  "limit": 32
}
```

### Tool result (2026-10-28T21:43:53.906Z)

```
112	    mean_ks = pairs_to_matrix(pairs, years, "mean_ks_all")
113	    mean_ks_tested = pairs_to_matrix(pairs, years, "mean_ks_tested")
114	    share_sig = pairs_to_matrix(pairs, years, "share_p_below_alpha")
115	    logger.info("Step 2 mean KS over all features (year x year):
116	%s", mean_ks.round(4))
117	    logger.info(
118	        "Step 2 mean KS over tested features (year x year):
119	%s",
120	        mean_ks_tested.round(4),
121	    )
122	    logger.info(
123	        "Step 2 uncorrected share of features with p < %.2f (year x year):
124	%s",
125	        alpha, share_sig.round(3),
126	    )
127	    pairs.to_csv(results_dir / "step2_drift_pairs.csv", index=False)
128	    mean_ks.to_csv(results_dir / "step2_drift_mean_ks.csv")
129	    mean_ks_tested.to_csv(results_dir / "step2_drift_mean_ks_tested.csv")
130	    share_sig.to_csv(results_dir / "step2_drift_share_significant.csv")
131	    rows_label = (
132	        f"{max_rows_per_year:,} rows per year" if max_rows_per_year else "all rows"
133	    )
134	    plot_drift_heatmap(
135	        mean_ks,
136	        results_dir / "step2_drift_mean_ks.png",
137	        f"Mean KS statistic over all {len(get_feature_columns(df)):,} features
138	"
139	        f"(year x year, {rows_label}, class-stratified)",
140	    )
141	
142	    # 2. Training years (pooled, all rows) vs. each test year (all rows), for
143	    #    every feature. The full ranking gives a per-year summary; the top
```

### Tool call: Edit (2026-10-28T21:43:57.624Z)

```
{
  "replace_all": false,
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\main.py",
  "old_string": "    logger.info(\"Step 2 mean KS over all features (year x year):\n%s\", mean_ks.round(4))\n    logger.info(\n        \"Step 2 mean KS over tested features (year x year):\n%s\",\n        mean_ks_tested.round(4),\n    )\n    logger.info(\n        \"Step 2 uncorrected share of features with p < %.2f (year x year):\n%s\",",
  "new_string": "    logger.info(\"Step 2 mean KS over all features (year x year):\\n%s\", mean_ks.round(4))\n    logger.info(\n        \"Step 2 mean KS over tested features (year x year):\\n%s\",\n        mean_ks_tested.round(4),\n    )\n    logger.info(\n        \"Step 2 uncorrected share of features with p < %.2f (year x year):\\n%s\","
}
```

### Tool call: Edit (2026-10-28T21:43:58.469Z)

```
{
  "replace_all": false,
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\main.py",
  "old_string": " features\n\"\n        f\"(year",
  "new_string": " features\\n\"\n        f\"(year"
}
```

### Tool call: Bash (2026-10-28T21:43:59.449Z)

```
{
  "command": "grep -n 'year):\\|(year x year, ' src/main.py; python -m pytest tests/ -q 2>&1 | tail -5"
}
```

### Tool result (2026-10-28T21:44:00.054Z)

```
The file C:\Users\micha\IT348_Project2\src\main.py has been updated successfully.
```

### Tool result (2026-10-28T21:44:00.169Z)

```
The file C:\Users\micha\IT348_Project2\src\main.py has been updated successfully.
```

### Tool result (2026-10-28T21:44:04.337Z)

```
115:    logger.info("Step 2 mean KS over all features (year x year):\n%s", mean_ks.round(4))
117:        "Step 2 mean KS over tested features (year x year):\n%s",
121:        "Step 2 uncorrected share of features with p < %.2f (year x year):\n%s",
135:        f"(year x year, {rows_label}, class-stratified)",
E   SyntaxError: unterminated string literal (detected at line 174)
=========================== short test summary info ===========================
ERROR tests/test_step1_data.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 2.32s
```

### Tool call: Read (2026-10-28T21:44:06.105Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\main.py",
  "offset": 170,
  "limit": 8
}
```

### Tool result (2026-10-28T21:44:06.159Z)

```
170	        })
171	    summary = pd.DataFrame(rows)
172	    summary.to_csv(results_dir / "step2_train_vs_test_summary.csv", index=False)
173	    logger.info(
174	        "Step 2 training years %s vs. each test year (all rows):
175	%s",
176	        train_label, summary.round(4).to_string(index=False),
177	    )
```

### Tool call: Edit (2026-10-28T21:44:08.281Z)

```
{
  "replace_all": false,
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\main.py",
  "old_string": "(all rows):\n%s\",",
  "new_string": "(all rows):\\n%s\","
}
```

### Tool call: Bash (2026-10-28T21:44:08.769Z)

```
{
  "command": "python -m pytest tests/ -q 2>&1 | tail -5"
}
```

### Tool result (2026-10-28T21:44:09.385Z)

```
The file C:\Users\micha\IT348_Project2\src\main.py has been updated successfully.
```

### Tool result (2026-10-28T21:45:10.828Z)

```
........................................................................ [ 63%]
................................ssss.....                                [100%]
109 passed, 4 skipped in 59.71s
```

### Tool call: Bash (2026-10-28T21:45:16.012Z)

```
{
  "command": "python - <<'EOF'\nimport numpy as np, pandas as pd\nfrom src.drift import *\nrng=np.random.default_rng(0)\ndf=pd.DataFrame({\"f1\":rng.poisson(2,40).astype(\"int32\"),\"f2\":rng.poisson(3,40).astype(\"int32\")})\ndf[\"label\"]=np.tile([0,1],20).astype(\"int8\"); df[\"year\"]=np.repeat([2014,2015],20); df[\"source_file\"]=\"x\"\nfor call in [lambda: drift_matrix(df,[2014,2014]), lambda: drift_matrix(df,[2014,2015],alpha=0), lambda: drift_matrix(df,[2014,2015],alpha=1.5),\n             lambda: top_drifting_features(df,[2014],[2014]), lambda: ks_drift(df[[\"label\",\"year\",\"source_file\"]],[2014],[2015]),\n             lambda: ks_drift(df.assign(apkname=1),[2014],[2015]) ]:\n    try: call(); print(\"NO ERROR\")\n    except ValueError as e: print(\"ValueError:\", e)\nprint(drift_pairs(df,[2014,2015],max_rows_per_year=10,method=\"asymp\"))\nfrom src.drift import _year_positions\np=_year_positions(df,[2014],10); print(p, df.label.iloc[p].value_counts().to_dict())\nEOF"
}
```

### Tool result (2026-10-28T21:45:19.261Z)

```
ValueError: years contains duplicate years: [2014, 2014]
ValueError: alpha must be in (0, 1], got 0
ValueError: alpha must be in (0, 1], got 1.5
ValueError: compare_years overlap reference_years: [2014]
ValueError: The DataFrame has no feature columns to test
NO ERROR
   year_a  year_b  n_rows_a  ...  mean_ks_all  mean_ks_tested  share_p_below_alpha
0    2014    2015        10  ...         0.45            0.45                  0.0

[1 rows x 8 columns]
[ 0  1  6  7  8  9 10 11 14 15] {0: 5, 1: 5}
```

### Tool call: Bash (2026-10-28T21:45:22.624Z)

```
{
  "command": "time python -m src.main 2>&1 | grep -v \"KS 20\\|Top drifting\" | tail -80",
  "timeout": 600000
}
```

### Tool result (2026-10-28T21:47:17.678Z)

```
2026-10-28 16:45:25,514 INFO src.data_loading: Found 16 CSV files in C:\Users\micha\IT348_Project2\input_data
2026-10-28 16:45:27,284 INFO src.data_loading: Loaded sampled_2014_benign_api.csv: year=2014 label=0 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:29,062 INFO src.data_loading: Loaded sampled_2014_malware_api.csv: year=2014 label=1 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:30,822 INFO src.data_loading: Loaded sampled_2015_benign_api.csv: year=2015 label=0 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:32,582 INFO src.data_loading: Loaded sampled_2015_malware_api.csv: year=2015 label=1 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:34,352 INFO src.data_loading: Loaded sampled_2016_benign_api.csv: year=2016 label=0 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:36,204 INFO src.data_loading: Loaded sampled_2016_malware_api.csv: year=2016 label=1 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:38,084 INFO src.data_loading: Loaded sampled_2017_benign_api.csv: year=2017 label=0 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:39,857 INFO src.data_loading: Loaded sampled_2017_malware_api.csv: year=2017 label=1 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:41,634 INFO src.data_loading: Loaded sampled_2018_benign_api.csv: year=2018 label=0 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:43,447 INFO src.data_loading: Loaded sampled_2018_malware_api.csv: year=2018 label=1 shape=(9000, 1851) (1848 features)
2026-10-28 16:45:43,910 INFO src.data_loading: Loaded sampled_2019_benign_api.csv: year=2019 label=0 shape=(1500, 1851) (1848 features)
2026-10-28 16:45:44,393 INFO src.data_loading: Loaded sampled_2019_malware_api.csv: year=2019 label=1 shape=(1500, 1851) (1848 features)
2026-10-28 16:45:44,835 INFO src.data_loading: Loaded sampled_2020_benign_api.csv: year=2020 label=0 shape=(1500, 1851) (1848 features)
2026-10-28 16:45:45,277 INFO src.data_loading: Loaded sampled_2020_malware_api.csv: year=2020 label=1 shape=(1500, 1851) (1848 features)
2026-10-28 16:45:45,737 INFO src.data_loading: Loaded sampled_2021_benign_api.csv: year=2021 label=0 shape=(1500, 1851) (1848 features)
2026-10-28 16:45:46,195 INFO src.data_loading: Loaded sampled_2021_malware_api.csv: year=2021 label=1 shape=(1500, 1851) (1848 features)
2026-10-28 16:45:46,449 INFO src.data_loading: Combined dataset shape: (99000, 1851)
2026-10-28 16:45:46,528 INFO __main__: Step 1: 99000 rows, 1848 feature columns (+ 3 metadata columns), 739.7 MB
2026-10-28 16:45:46,543 INFO src.data_loading: Dataset validated: years 2014-2021, 2 files per year, expected row counts, 1848 features
2026-10-28 16:45:46,559 INFO __main__: Step 1 per-year summary:
 year  n_files  n_rows  n_benign  n_malware  n_features
 2014        2   18000      9000       9000        1848
 2015        2   18000      9000       9000        1848
 2016        2   18000      9000       9000        1848
 2017        2   18000      9000       9000        1848
 2018        2   18000      9000       9000        1848
 2019        2    3000      1500       1500        1848
 2020        2    3000      1500       1500        1848
 2021        2    3000      1500       1500        1848
2026-10-28 16:45:46,571 INFO __main__: Saved C:\Users\micha\IT348_Project2\results\step1_data_summary.csv
2026-10-28 16:46:22,382 INFO __main__: Step 2 mean KS over all features (year x year):
year    2014    2015    2016    2017    2018    2019    2020    2021
year                                                                
2014  0.0000  0.0140  0.0226  0.0262  0.0261  0.0313  0.0372  0.0523
2015  0.0140  0.0000  0.0147  0.0197  0.0192  0.0255  0.0324  0.0504
2016  0.0226  0.0147  0.0000  0.0162  0.0169  0.0257  0.0313  0.0442
2017  0.0262  0.0197  0.0162  0.0000  0.0145  0.0278  0.0325  0.0479
2018  0.0261  0.0192  0.0169  0.0145  0.0000  0.0171  0.0242  0.0444
2019  0.0313  0.0255  0.0257  0.0278  0.0171  0.0000  0.0142  0.0394
2020  0.0372  0.0324  0.0313  0.0325  0.0242  0.0142  0.0000  0.0300
2021  0.0523  0.0504  0.0442  0.0479  0.0444  0.0394  0.0300  0.0000
2026-10-28 16:46:22,382 INFO __main__: Step 2 mean KS over tested features (year x year):
year    2014    2015    2016    2017    2018    2019    2020    2021
year                                                                
2014  0.0000  0.0274  0.0437  0.0516  0.0502  0.0559  0.0694  0.0923
2015  0.0274  0.0000  0.0279  0.0381  0.0364  0.0448  0.0590  0.0867
2016  0.0437  0.0279  0.0000  0.0315  0.0319  0.0456  0.0575  0.0775
2017  0.0516  0.0381  0.0315  0.0000  0.0286  0.0504  0.0611  0.0857
2018  0.0502  0.0364  0.0319  0.0286  0.0000  0.0308  0.0456  0.0795
2019  0.0559  0.0448  0.0456  0.0504  0.0308  0.0000  0.0253  0.0688
2020  0.0694  0.0590  0.0575  0.0611  0.0456  0.0253  0.0000  0.0535
2021  0.0923  0.0867  0.0775  0.0857  0.0795  0.0688  0.0535  0.0000
2026-10-28 16:46:22,397 INFO __main__: Step 2 uncorrected share of features with p < 0.05 (year x year):
year   2014   2015   2016   2017   2018   2019   2020   2021
year                                                        
2014  0.000  0.124  0.175  0.179  0.186  0.205  0.228  0.246
2015  0.124  0.000  0.142  0.174  0.161  0.187  0.218  0.236
2016  0.175  0.142  0.000  0.180  0.160  0.183  0.222  0.238
2017  0.179  0.174  0.180  0.000  0.119  0.189  0.215  0.243
2018  0.186  0.161  0.160  0.119  0.000  0.146  0.204  0.230
2019  0.205  0.187  0.183  0.189  0.146  0.000  0.175  0.214
2020  0.228  0.218  0.222  0.215  0.204  0.175  0.000  0.161
2021  0.246  0.236  0.238  0.243  0.230  0.214  0.161  0.000
2026-10-28 16:47:17,170 INFO __main__: Step 2 training years 2014-2016 vs. each test year (all rows):
reference_years  compare_year  n_rows_reference  n_rows_compare  n_features_tested  mean_ks_all  mean_ks_tested  max_ks  share_p_below_alpha_uncorrected  n_ks_above_0.1
      2014-2016          2017             54000           18000               1105       0.0184          0.0308  0.3056                           0.2435             103
      2014-2016          2018             54000           18000               1145       0.0187          0.0302  0.3149                           0.2440             115
      2014-2016          2019             54000            3000               1140       0.0256          0.0415  0.3828                           0.2083             153
      2014-2016          2020             54000            3000               1129       0.0322          0.0528  0.4421                           0.2354             220
      2014-2016          2021             54000            3000               1164       0.0480          0.0761  0.6698                           0.2500             314
2026-10-28 16:47:17,170 INFO __main__: Step 2 done in 90.6 s; saved drift tables and heatmap to C:\Users\micha\IT348_Project2\results

real	1m54.046s
user	0m0.122s
sys	0m0.311s
```

### Tool call: Bash (2026-10-28T21:47:21.681Z)

```
{
  "command": "python -c \"\nimport pandas as pd\np=pd.read_csv('results/step2_drift_pairs.csv'); print(p.to_string(index=False))\nprint(p.n_features_tested.describe())\nt=pd.read_csv('results/step2_top_drifting_features.csv'); pd.set_option('display.width',300); pd.set_option('display.max_colwidth',90)\nprint(t.groupby('compare_year').head(5)[['compare_year','feature','ks_statistic','mean_reference','mean_compare']].round(4).to_string(index=False))\nprint((t.p_value==0).sum(), t.p_value.max())\n\"; git diff --stat"
}
```

### Tool result (2026-10-28T21:47:24.198Z)

```
 year_a  year_b  n_rows_a  n_rows_b  n_features_tested  mean_ks_all  mean_ks_tested  share_p_below_alpha
   2014    2015      3000      3000                943     0.013968        0.027373             0.124459
   2014    2016      3000      3000                957     0.022612        0.043665             0.175325
   2014    2017      3000      3000                939     0.026215        0.051592             0.179113
   2014    2018      3000      3000                962     0.026127        0.050190             0.185606
   2014    2019      3000      3000               1035     0.031331        0.055942             0.204545
   2014    2020      3000      3000                992     0.037239        0.069372             0.228355
   2014    2021      3000      3000               1048     0.052316        0.092253             0.245671
   2015    2016      3000      3000                974     0.014681        0.027855             0.141775
   2015    2017      3000      3000                957     0.019727        0.038094             0.173701
   2015    2018      3000      3000                976     0.019249        0.036447             0.161255
   2015    2019      3000      3000               1051     0.025451        0.044752             0.187229
   2015    2020      3000      3000               1016     0.032414        0.058957             0.218074
   2015    2021      3000      3000               1074     0.050401        0.086723             0.235931
   2016    2017      3000      3000                952     0.016233        0.031511             0.180195
   2016    2018      3000      3000                978     0.016870        0.031878             0.160173
   2016    2019      3000      3000               1039     0.025661        0.045641             0.183442
   2016    2020      3000      3000               1005     0.031288        0.057533             0.221861
   2016    2021      3000      3000               1055     0.044229        0.077474             0.237554
   2017    2018      3000      3000                937     0.014527        0.028650             0.119048
   2017    2019      3000      3000               1021     0.027819        0.050352             0.189394
   2017    2020      3000      3000                982     0.032480        0.061124             0.214827
   2017    2021      3000      3000               1034     0.047924        0.085651             0.242965
   2018    2019      3000      3000               1022     0.017051        0.030832             0.146104
   2018    2020      3000      3000                981     0.024208        0.045602             0.204004
   2018    2021      3000      3000               1032     0.044387        0.079484             0.229978
   2019    2020      3000      3000               1037     0.014200        0.025305             0.175325
   2019    2021      3000      3000               1059     0.039432        0.068811             0.213745
   2020    2021      3000      3000               1036     0.029966        0.053453             0.161255
count      28.000000
mean     1003.357143
std        41.382779
min       937.000000
25%       971.000000
50%      1010.500000
75%      1036.250000
max      1074.000000
Name: n_features_tested, dtype: float64
 compare_year                                                                                                                                                                                       feature  ks_statistic  mean_reference  mean_compare
         2017                                                                                                                                                                Landroid/os/Process;.myPid:()I        0.3056          3.1379        6.7441
         2017                                                                                                                                        Landroid/webkit/WebView;.getTitle:()Ljava/lang/String;        0.2961          0.6211        1.2171
         2017                                                                                               Landroid/webkit/WebView;.evaluateJavascript:(Ljava/lang/String;Landroid/webkit/ValueCallback;)V        0.2874          0.5812        1.1944
         2017                                                                                                                Landroid/os/Handler;.obtainMessage:(IIILjava/lang/Object;)Landroid/os/Message;        0.2856          0.7367        1.7047
         2017                                                                                                            Ljava/lang/StringBuffer;.append:(Ljava/lang/StringBuffer;)Ljava/lang/StringBuffer;        0.2741          1.4895        2.2388
         2018                                                                                                                                                                Landroid/os/Process;.myPid:()I        0.3149          3.1379       11.3744
         2018                                                                                                                Landroid/os/Handler;.obtainMessage:(IIILjava/lang/Object;)Landroid/os/Message;        0.2764          0.7367        1.9778
         2018                                                                                                                    Landroid/app/Activity;.startActivityForResult:(Landroid/content/Intent;I)V        0.2632          4.7700        3.4559
         2018                                                                                                                                  Landroid/os/Handler;.obtainMessage:(III)Landroid/os/Message;        0.2561          1.1125        2.0204
         2018                                                                                                                             Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String;        0.2553         76.7771      225.2358
         2019                                                                                                                                          Ljava/lang/System;.loadLibrary:(Ljava/lang/String;)V        0.3828          1.6569        4.7850
         2019 Landroid/content/ContentResolver;.query:(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/database/Cursor;        0.3573          0.0286        0.6690
         2019                                                                                                                Ldalvik/system/DexClassLoader;.loadClass:(Ljava/lang/String;)Ljava/lang/Class;        0.3395          3.8504        1.4903
         2019                                                                                                                    Landroid/app/Activity;.startActivityForResult:(Landroid/content/Intent;I)V        0.3370          4.7700        3.6260
         2019                                                                                                                                 Landroid/content/Intent;.addFlags:(I)Landroid/content/Intent;        0.3199         18.1405       15.5467
         2020                                    Landroid/content/ContentResolver;.openFileDescriptor:(Landroid/net/Uri;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/os/ParcelFileDescriptor;        0.4421          0.0006        1.4373
         2020 Landroid/content/ContentResolver;.query:(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/database/Cursor;        0.4406          0.0286        0.8540
         2020                                                                                                                                          Ljava/lang/System;.loadLibrary:(Ljava/lang/String;)V        0.3933          1.6569        2.9200
         2020                                                                                                                                               Landroid/os/PowerManager$WakeLock;.acquire:(J)V        0.3826          0.7412        2.0510
         2020                                                                                                                Ldalvik/system/DexClassLoader;.loadClass:(Ljava/lang/String;)Ljava/lang/Class;        0.3667          3.8504        1.1247
         2021                                    Landroid/content/ContentResolver;.openFileDescriptor:(Landroid/net/Uri;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/os/ParcelFileDescriptor;        0.6698          0.0006        2.5083
         2021 Landroid/content/ContentResolver;.query:(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/database/Cursor;        0.6653          0.0286        1.1263
         2021                                                                                                                                    Ljava/lang/String;.getBytes:(Ljava/nio/charset/Charset;)[B        0.5774          0.8701       16.1970
         2021                                                                                                                                               Landroid/os/PowerManager$WakeLock;.acquire:(J)V        0.5550          0.7412        2.9970
         2021                                                                                                                             Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String;        0.5389         76.7771      578.9250
69 7.4733701896387e-213
warning: in the working copy of 'src/drift.py', LF will be replaced by CRLF the next time Git touches it
 src/drift.py | 407 ++++++++++++++++++++++++++++++++++++++++++++++++-----------
 src/main.py  | 105 +++++++++++----
 2 files changed, 413 insertions(+), 99 deletions(-)
```

### Tool call: Edit (2026-10-28T21:47:33.778Z)

```
{
  "replace_all": false,
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md",
  "old_string": "**Done when:** The three drift tables are written from a real run. `docs/step2_drift_analysis.md` names the most-drifting features and the most different years. The Step 2 tests pass.",
  "new_string": "**Done when:** The three drift tables are written from a real run. `docs/step2_drift_analysis.md` names the most-drifting features and the most different years. The Step 2 tests pass.\n\n**Step 2 additions** (recorded after the Step 2 review, R6; all optional, the signatures above are unchanged):\n- **Dependency:** `matplotlib>=3.8` in `requirements.txt`, used only for the heatmap (explicit Agg `Figure`, no `pyplot`, the global backend is not changed).\n- **`run_drift_analysis(df, results_dir, alpha=0.05, n_top=20, max_rows_per_year=3000) -> None`** in `src/main.py` runs all of Step 2 and is called by `main`.\n- **`max_rows_per_year: int | None = None`** on `ks_drift`, `drift_matrix` and `top_drifting_features`: class-stratified subsample (at most `max_rows_per_year // 2` rows per class and year, seeded with `RANDOM_STATE`). `main` uses 3,000 rows per year for the year × year matrix, so every pair has the same size; the training-vs-test comparison uses all rows.\n- **`method: str = \"auto\"`** on the same three functions (scipy's default, so results equal a plain `ks_2samp` call); `main` passes `\"asymp\"`.\n- **Helpers in `src/drift.py`:** `drift_pairs` (one row per pair of years: sizes, features tested, mean KS over all and over tested features, uncorrected share p < alpha), `pairs_to_matrix` and `tested_feature_mask`.\n- **Extra outputs:** `results/step2_train_vs_test_summary.csv` (per test year: sizes, features tested, mean KS over all / tested features, max KS, uncorrected share p < alpha, features with KS > 0.1), `results/step2_drift_pairs.csv`, `results/step2_drift_mean_ks_tested.csv` and the heatmap `results/step2_drift_mean_ks.png`. `top_drifting_features` is called with the full ranking and truncated to the top 20 per year in `main`.\n- **Input checks:** `ValueError` for duplicate years, overlapping reference and compare years, no feature columns, a metadata column or `apkname` among the tested features, and `alpha` outside (0, 1]."
}
```

### Tool result (2026-10-28T21:47:33.895Z)

```
The file C:\Users\micha\IT348_Project2\PLAN.md has been updated successfully.
```

### Tool call: Bash (2026-10-28T21:47:38.842Z)

```
{
  "command": "python -c \"import scipy, matplotlib, sys; print(sys.version.split()[0], scipy.__version__, matplotlib.__version__)\"; python -c \"\nimport pandas as pd\nt=pd.read_csv('results/step2_drift_mean_ks_tested.csv',index_col=0)\ns=pd.read_csv('results/step2_drift_share_significant.csv',index_col=0)\nfor m,f in ((t,'{:.4f}'),(s,'{:.3f}')):\n  for y,r in m.iterrows(): print('| **%d** | '%y + ' | '.join('0' if v==0 else f.format(v) for v in r)+' |')\np=pd.read_csv('results/step2_drift_pairs.csv'); print(p.sort_values('mean_ks_all').head(3)[['year_a','year_b','mean_ks_all']]); print(p.sort_values('mean_ks_tested').tail(3)[['year_a','year_b','mean_ks_tested']])\n\""
}
```

### Tool result (2026-10-28T21:47:42.441Z)

```
3.12.10 1.18.1 3.11.1
| **2014** | 0 | 0.0274 | 0.0437 | 0.0516 | 0.0502 | 0.0559 | 0.0694 | 0.0923 |
| **2015** | 0.0274 | 0 | 0.0279 | 0.0381 | 0.0364 | 0.0448 | 0.0590 | 0.0867 |
| **2016** | 0.0437 | 0.0279 | 0 | 0.0315 | 0.0319 | 0.0456 | 0.0575 | 0.0775 |
| **2017** | 0.0516 | 0.0381 | 0.0315 | 0 | 0.0286 | 0.0504 | 0.0611 | 0.0857 |
| **2018** | 0.0502 | 0.0364 | 0.0319 | 0.0286 | 0 | 0.0308 | 0.0456 | 0.0795 |
| **2019** | 0.0559 | 0.0448 | 0.0456 | 0.0504 | 0.0308 | 0 | 0.0253 | 0.0688 |
| **2020** | 0.0694 | 0.0590 | 0.0575 | 0.0611 | 0.0456 | 0.0253 | 0 | 0.0535 |
| **2021** | 0.0923 | 0.0867 | 0.0775 | 0.0857 | 0.0795 | 0.0688 | 0.0535 | 0 |
| **2014** | 0 | 0.124 | 0.175 | 0.179 | 0.186 | 0.205 | 0.228 | 0.246 |
| **2015** | 0.124 | 0 | 0.142 | 0.174 | 0.161 | 0.187 | 0.218 | 0.236 |
| **2016** | 0.175 | 0.142 | 0 | 0.180 | 0.160 | 0.183 | 0.222 | 0.238 |
| **2017** | 0.179 | 0.174 | 0.180 | 0 | 0.119 | 0.189 | 0.215 | 0.243 |
| **2018** | 0.186 | 0.161 | 0.160 | 0.119 | 0 | 0.146 | 0.204 | 0.230 |
| **2019** | 0.205 | 0.187 | 0.183 | 0.189 | 0.146 | 0 | 0.175 | 0.214 |
| **2020** | 0.228 | 0.218 | 0.222 | 0.215 | 0.204 | 0.175 | 0 | 0.161 |
| **2021** | 0.246 | 0.236 | 0.238 | 0.243 | 0.230 | 0.214 | 0.161 | 0 |
    year_a  year_b  mean_ks_all
0     2014    2015     0.013968
25    2019    2020     0.014200
18    2017    2018     0.014527
    year_a  year_b  mean_ks_tested
21    2017    2021        0.085651
12    2015    2021        0.086723
6     2014    2021        0.092253
```

### Tool call: Bash (2026-10-28T21:48:33.517Z)

````
{
  "command": "python - <<'EOF'\np='docs/step2_drift_analysis.md'\ns=open(p,encoding='utf-8').read()\nstart=s.index('## The features that drift most')\nend=s.index('## What this means for a model')\nfeatures_section=s[start:end]\nfeatures_section=features_section.replace(\"Every p-value in the top-20 lists is below 1e-212 (69 of the 100 rows underflow to 0.0).\",\"These come from the full-row comparison (54,000 vs. 18,000 or 3,000 rows), so they are unchanged by the review fixes. Every p-value in the top-20 lists is below 1e-212 (69 of the 100 rows underflow to 0.0).\")\nmeaning=s[end:s.index('## How to reproduce')]\nmeaning=meaning.replace(\"(mean KS ≈ 0.018–0.019, similar to the gap between neighbouring training years)\",\"(mean KS over all features ≈ 0.018–0.019, about the size of the gap between neighbouring years)\")\nhead='''# Step 2: Drift Analysis (Handle Data Drift)\n\nAll numbers below come from a real run of `python -m src.main` on the 16 CSV files in `input_data/` (2026-10-28, Python 3.12.10, scipy 1.18.1, matplotlib 3.11.1), **after the Step 2 review fixes** (see \"Fixes after review\" at the end). The run writes every table below to `results/`. Step 2 took **90.6 s** of the run (the whole command took 114 s, including the ~21 s Step 1 load). Before the fixes Step 2 took 205 s.\n\n## How drift was measured\n\n**Test.** For every feature, the two-sample **Kolmogorov–Smirnov (KS) test** (`scipy.stats.ks_2samp`, two-sided, `method=\"asymp\"`) compares the distribution of that API-call count in one sample of apps with its distribution in another. The KS statistic is the largest gap between the two empirical CDFs. It runs from 0 (same distribution) to 1 (no overlap at all).\n\n**Main measure: the KS statistic.** The KS statistic is an effect size, so it is the main drift measure in this report. The **share of features with p < 0.05** is only secondary, and it is **uncorrected**: each pair runs about 1,000 tests (one per tested feature) with no multiple-testing correction, so about 5% of the tested features would be \"significant\" with no drift at all. It also grows with the sample size, and KS p-values are only approximate (conservative) for these heavily tied, mostly-zero counts.\n\n**Features tested.** All 1,848 API-call columns from `get_feature_columns`. `label`, `year`, `source_file` and `apkname` are never tested; `src/drift.py` checks this explicitly and raises `ValueError` otherwise. Malware and goodware rows are pooled within each year.\n\n**Constant features.** A feature that is constant **and equal** in both samples (almost always an API call that is never used, i.e. all zero) cannot drift, so it gets statistic 0 and p-value 1 without calling scipy. 652 of the 1,848 features are zero in all 99,000 apps. So two means are reported:\n- **mean KS over all 1,848 features** (constant-and-equal features count as 0, which pulls the mean down by roughly half), and\n- **mean KS over the tested features** only, together with the **number of features tested** for that pair.\n\n**Samples compared and their sizes** (code in `src/drift.py`, called from `run_drift_analysis` in `src/main.py`):\n\n1. **Year × year** (`drift_pairs` / `drift_matrix`): every pair of years 2014–2021 (28 pairs). Every year is **subsampled to 3,000 rows** (`max_rows_per_year=3000`): 1,500 benign + 1,500 malware, drawn without replacement with `RANDOM_STATE = 42`. 3,000 is the size of the smallest years (2019–2021, which keep all their rows), so **every pair is 3,000 vs. 3,000** and the cells are comparable.\n2. **Training years vs. each test year** (`top_drifting_features`): **all rows**, i.e. the pooled training years 2014–2016 (54,000 rows) against each test year on its own (18,000 rows for 2017–2018, 3,000 rows for 2019–2021). This comparison is not subsampled, so its sizes differ between test years: use the KS statistics here, not the share of p < 0.05, to compare years.\n\n**Leakage guard 7.** This analysis reads every year, including the test years, so it is **for reporting only**. No drift result is used to select, drop or weight features or to choose models. Steps 3–7 use all 1,848 features. `drift.py` is imported only by `main.py`.\n\n## Which years differ the most (year × year, 3,000 rows per year)\n\nMean KS statistic over **all 1,848 features** (`results/step2_drift_mean_ks.csv`, heatmap in `results/step2_drift_mean_ks.png`):\n\n| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |\n|------|------|------|------|------|------|------|------|------|\n| **2014** | 0 | 0.0140 | 0.0226 | 0.0262 | 0.0261 | 0.0313 | 0.0372 | **0.0523** |\n| **2015** | 0.0140 | 0 | 0.0147 | 0.0197 | 0.0192 | 0.0255 | 0.0324 | 0.0504 |\n| **2016** | 0.0226 | 0.0147 | 0 | 0.0162 | 0.0169 | 0.0257 | 0.0313 | 0.0442 |\n| **2017** | 0.0262 | 0.0197 | 0.0162 | 0 | 0.0145 | 0.0278 | 0.0325 | 0.0479 |\n| **2018** | 0.0261 | 0.0192 | 0.0169 | 0.0145 | 0 | 0.0171 | 0.0242 | 0.0444 |\n| **2019** | 0.0313 | 0.0255 | 0.0257 | 0.0278 | 0.0171 | 0 | 0.0142 | 0.0394 |\n| **2020** | 0.0372 | 0.0324 | 0.0313 | 0.0325 | 0.0242 | 0.0142 | 0 | 0.0300 |\n| **2021** | **0.0523** | 0.0504 | 0.0442 | 0.0479 | 0.0444 | 0.0394 | 0.0300 | 0 |\n\nMean KS statistic over the **tested features only** (`results/step2_drift_mean_ks_tested.csv`). The number of features tested per pair is between **937** (2017 vs. 2018) and **1,074** (2015 vs. 2021), mean 1,003; it is listed per pair in `results/step2_drift_pairs.csv`.\n\n| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |\n|------|------|------|------|------|------|------|------|------|\n| **2014** | 0 | 0.0274 | 0.0437 | 0.0516 | 0.0502 | 0.0559 | 0.0694 | **0.0923** |\n| **2015** | 0.0274 | 0 | 0.0279 | 0.0381 | 0.0364 | 0.0448 | 0.0590 | 0.0867 |\n| **2016** | 0.0437 | 0.0279 | 0 | 0.0315 | 0.0319 | 0.0456 | 0.0575 | 0.0775 |\n| **2017** | 0.0516 | 0.0381 | 0.0315 | 0 | 0.0286 | 0.0504 | 0.0611 | 0.0857 |\n| **2018** | 0.0502 | 0.0364 | 0.0319 | 0.0286 | 0 | 0.0308 | 0.0456 | 0.0795 |\n| **2019** | 0.0559 | 0.0448 | 0.0456 | 0.0504 | 0.0308 | 0 | 0.0253 | 0.0688 |\n| **2020** | 0.0694 | 0.0590 | 0.0575 | 0.0611 | 0.0456 | 0.0253 | 0 | 0.0535 |\n| **2021** | **0.0923** | 0.0867 | 0.0775 | 0.0857 | 0.0795 | 0.0688 | 0.0535 | 0 |\n\nSecondary: **uncorrected** share of the 1,848 features with KS p < 0.05 (`results/step2_drift_share_significant.csv`), also at 3,000 vs. 3,000 rows:\n\n| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |\n|------|------|------|------|------|------|------|------|------|\n| **2014** | 0 | 0.124 | 0.175 | 0.179 | 0.186 | 0.205 | 0.228 | 0.246 |\n| **2015** | 0.124 | 0 | 0.142 | 0.174 | 0.161 | 0.187 | 0.218 | 0.236 |\n| **2016** | 0.175 | 0.142 | 0 | 0.180 | 0.160 | 0.183 | 0.222 | 0.238 |\n| **2017** | 0.179 | 0.174 | 0.180 | 0 | 0.119 | 0.189 | 0.215 | 0.243 |\n| **2018** | 0.186 | 0.161 | 0.160 | 0.119 | 0 | 0.146 | 0.204 | 0.230 |\n| **2019** | 0.205 | 0.187 | 0.183 | 0.189 | 0.146 | 0 | 0.175 | 0.214 |\n| **2020** | 0.228 | 0.218 | 0.222 | 0.215 | 0.204 | 0.175 | 0 | 0.161 |\n| **2021** | 0.246 | 0.236 | 0.238 | 0.243 | 0.230 | 0.214 | 0.161 | 0 |\n\nWhat the matrices show:\n\n- **Drift grows with the time gap.** Both KS means are lowest for neighbouring years (over all features 0.014–0.015 for 2014/15, 2015/16, 2017/18 and 2019/20; over tested features 0.025–0.029) and rise steadily as the gap grows. Along the 2014 row the mean over tested features goes 0.027 → 0.044 → 0.052 → 0.050 → 0.056 → 0.069 → 0.092.\n- **The most different pair is 2014 vs. 2021** (mean KS 0.0523 over all features, 0.0923 over the 1,048 tested features), followed by 2015 vs. 2021 (0.0504 / 0.0867).\n- **2021 is the most different year overall.** Its mean KS to every year from 2014 to 2019 (0.039–0.052 over all features, 0.069–0.092 over tested ones) is higher than that of any pair without 2021 (the largest of those is 2014 vs. 2020: 0.037 / 0.069). Even its nearest year, 2020, is 0.030 (0.053) away, about twice the usual neighbour gap.\n- **Neighbour gaps are near the noise level.** With 3,000 rows per side, two samples from the same distribution already give KS statistics of up to roughly 0.02–0.03 per tested feature, so the neighbour values (0.025–0.029 over tested features) are only a little above sampling noise. The gaps of several years are clearly above it.\n- **With equal sizes, the uncorrected share now agrees with the KS statistic**: it is lowest for neighbours (0.119–0.175) and highest for pairs with 2021 (up to 0.246). Before the fix (full rows, 18,000 vs. 3,000), it was 0.16–0.26 everywhere and looked lower for the small 2019–2021 years only because of their lower statistical power. The mean KS statistic barely changed with the subsample (e.g. 2014 vs. 2021: 0.0523 both times), as expected for an effect size.\n\n## Training years (2014–2016) vs. each test year (all rows)\n\nSummary per test year (`results/step2_train_vs_test_summary.csv`). The reference is always the 54,000 training rows; the test year uses all its rows. \"Features with KS > 0.1\" uses the named constant `LARGE_KS_THRESHOLD = 0.1` in `src/drift.py`: a gap of more than 10 percentage points between the two CDFs, far above the noise floor at these sizes.\n\n| Test year | Rows (train / test) | Features tested | Mean KS (all 1,848) | Mean KS (tested) | Max KS | Uncorrected share p < 0.05 | Features with KS > 0.1 |\n|-----------|---------------------|-----------------|---------------------|------------------|--------|----------------------------|------------------------|\n| 2017 | 54,000 / 18,000 | 1,105 | 0.0184 | 0.0308 | 0.3056 | 0.244 | 103 |\n| 2018 | 54,000 / 18,000 | 1,145 | 0.0187 | 0.0302 | 0.3149 | 0.244 | 115 |\n| 2019 | 54,000 / 3,000 | 1,140 | 0.0256 | 0.0415 | 0.3828 | 0.208 | 153 |\n| 2020 | 54,000 / 3,000 | 1,129 | 0.0322 | 0.0528 | 0.4421 | 0.235 | 220 |\n| 2021 | 54,000 / 3,000 | 1,164 | 0.0480 | 0.0761 | 0.6698 | 0.250 | 314 |\n\nThe drift from the training data rises every year: the mean KS statistic over tested features goes from 0.031 (2017) to 0.076 (2021), the strongest single feature goes from 0.31 to 0.67, and the number of features with a KS statistic above 0.1 triples (103 → 314). Because the test-year sizes differ (18,000 vs. 3,000), the uncorrected share is not comparable across these rows; 2019–2021 have less statistical power and still reach similar shares.\n\n'''\nrepro='''## How to reproduce\n\n```bash\npip install -r requirements.txt   # needs scipy; matplotlib is used for the heatmap\npython -m src.main                # Steps 1–2; about 2 minutes on the full data\n```\n\nOutput files in `results/`:\n\n| File | Content |\n|------|---------|\n| `step2_drift_mean_ks.csv` | 8 × 8 year × year mean KS statistic over all 1,848 features (3,000 rows per year) |\n| `step2_drift_mean_ks_tested.csv` | 8 × 8 year × year mean KS statistic over the tested features only |\n| `step2_drift_share_significant.csv` | 8 × 8 year × year uncorrected share of features with p < 0.05 |\n| `step2_drift_pairs.csv` | one row per pair of years: rows per side, features tested, both KS means, uncorrected share |\n| `step2_drift_mean_ks.png` | heatmap of the mean KS matrix (all features) |\n| `step2_top_drifting_features.csv` | top 20 features per test year vs. 2014–2016, all rows (`compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`) |\n| `step2_train_vs_test_summary.csv` | per test year: rows per side, features tested, mean KS over all / tested features, max KS, uncorrected share p < 0.05, features with KS > 0.1 |\n\nThe run is deterministic: the only randomness is the class-stratified subsample for the year × year matrix, seeded with `RANDOM_STATE = 42`.\n\n## Fixes after review\n\nThe fixes for the accepted findings in `reviews/step2_review.md` (decision log):\n\n- **R1 (sample size / significance):** added `max_rows_per_year: int | None = None` to `ks_drift`, `drift_matrix` and `top_drifting_features` (class-stratified: at most `max_rows_per_year // 2` rows per class and year, seeded with `RANDOM_STATE`). `run_drift_analysis` runs the year × year matrix with 3,000 rows per year, so every pair is 3,000 vs. 3,000. The train-vs-test comparison keeps all rows, and this report states the sizes. The KS statistic is now the main measure; the share of p < 0.05 is labelled as uncorrected (in the code, the CSV column `share_p_below_alpha_uncorrected` and this report). The Benjamini–Hochberg correction was rejected by the lead and not applied.\n- **R2 (diluted mean):** new `drift_pairs` reports, per pair, the number of features tested and the mean KS over tested features next to the mean over all features (`step2_drift_pairs.csv`, `step2_drift_mean_ks_tested.csv`). The train-vs-test summary has the same two columns.\n- **R3 (exact p-value path):** the pipeline calls `ks_2samp` with `method=\"asymp\"` (`PIPELINE_KS_METHOD`), so the warning suppression is not used there; Step 2 now takes 90.6 s instead of 205 s. The public functions got an optional `method` argument whose default stays scipy's `\"auto\"`: the existing tests compare our p-values with a plain `ks_2samp(a, b)` call (exact p-values for small samples), and they must pass unmodified. The suppression of the \"Exact calculation unsuccessful\" warning is therefore kept, but only on the non-`asymp` path. Feature chunking was rejected by the lead and not applied.\n- **R4 (input checks):** `ValueError` for duplicate years (`drift_matrix`/`drift_pairs`, both lists of `top_drifting_features`), compare years that overlap the reference years, a frame with no feature columns, and an `alpha` outside (0, 1]. `alpha = 1.0` stays allowed because an existing test uses it.\n- **R5 (metadata guard):** `_checked_features` raises `ValueError` if `label`, `year`, `source_file` or `apkname` is among the features to test (guard 5); every public function uses it.\n- **R6 (plan):** a \"Step 2 additions\" note in the Step 2 section of `PLAN.md` lists matplotlib, `run_drift_analysis`, the summary CSV, the heatmap, `max_rows_per_year` and the other new helpers and outputs.\n- **R7 (clarity):** the 0.1 threshold is the named constant `LARGE_KS_THRESHOLD` with a comment explaining it; `plot_drift_heatmap` uses an explicit `Figure` with the Agg canvas instead of `matplotlib.use(\"Agg\")` and `pyplot`; the imports in `src/main.py` are sorted.\n'''\nopen(p,'w',encoding='utf-8').write(head+features_section+meaning+repro)\nEOF\ngrep -n \"^## \" docs/step2_drift_analysis.md"
}
````

### Tool result (2026-10-28T21:48:34.467Z)

```
Exit code 2
/usr/bin/bash: -c: line 10: unexpected EOF while looking for matching `''
```

### Tool call: Read (2026-10-28T21:48:37.647Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\docs\\step2_drift_analysis.md",
  "limit": 5
}
```

### Tool result (2026-10-28T21:48:37.738Z)

```
1	# Step 2: Drift Analysis (Handle Data Drift)
2	
3	All numbers below come from a real run of `python -m src.main` on the 16 CSV files in `input_data/` (2026-10-28, Python 3.12.10, scipy 1.18.1, matplotlib 3.11.1). The run writes every table below to `results/`. Step 2 took **205 s** of the run (about 4 minutes for the whole command, including the 25 s Step 1 load).
4	
5	## How drift was measured
```

### Tool call: Write (2026-10-28T21:49:09.504Z)

```
{
  "file_path": "C:\\Users\\micha\\AppData\\Local\\Temp\\claude\\C--Users-micha-IT348-Project2\\d557cd8f-733a-4ec1-a5e7-23aa489a9b9c\\scratchpad\\head.md",
  "content": "# Step 2: Drift Analysis (Handle Data Drift)\n\nAll numbers below come from a real run of `python -m src.main` on the 16 CSV files in `input_data/` (2026-10-28, Python 3.12.10, scipy 1.18.1, matplotlib 3.11.1), **after the Step 2 review fixes** (see \"Fixes after review\" at the end). The run writes every table below to `results/`. Step 2 took **90.6 s** of the run (the whole command took 114 s, including the ~21 s Step 1 load). Before the fixes Step 2 took 205 s.\n\n## How drift was measured\n\n**Test.** For every feature, the two-sample **Kolmogorov–Smirnov (KS) test** (`scipy.stats.ks_2samp`, two-sided, `method=\"asymp\"`) compares the distribution of that API-call count in one sample of apps with its distribution in another. The KS statistic is the largest gap between the two empirical CDFs. It runs from 0 (same distribution) to 1 (no overlap at all).\n\n**Main measure: the KS statistic.** The KS statistic is an effect size, so it is the main drift measure in this report. The **share of features with p < 0.05** is only secondary, and it is **uncorrected**: each pair runs about 1,000 tests (one per tested feature) with no multiple-testing correction, so about 5% of the tested features would be \"significant\" with no drift at all. It also grows with the sample size, and KS p-values are only approximate (conservative) for these heavily tied, mostly-zero counts.\n\n**Features tested.** All 1,848 API-call columns from `get_feature_columns`. `label`, `year`, `source_file` and `apkname` are never tested; `src/drift.py` checks this explicitly and raises `ValueError` otherwise. Malware and goodware rows are pooled within each year.\n\n**Constant features.** A feature that is constant **and equal** in both samples (almost always an API call that is never used, i.e. all zero) cannot drift, so it gets statistic 0 and p-value 1 without calling scipy. 652 of the 1,848 features are zero in all 99,000 apps. So two means are reported:\n- **mean KS over all 1,848 features** (constant-and-equal features count as 0, which pulls the mean down by roughly half), and\n- **mean KS over the tested features** only, together with the **number of features tested** for that pair.\n\n**Samples compared and their sizes** (code in `src/drift.py`, called from `run_drift_analysis` in `src/main.py`):\n\n1. **Year × year** (`drift_pairs` / `drift_matrix`): every pair of years 2014–2021 (28 pairs). Every year is **subsampled to 3,000 rows** (`max_rows_per_year=3000`): 1,500 benign + 1,500 malware, drawn without replacement with `RANDOM_STATE = 42`. 3,000 is the size of the smallest years (2019–2021, which keep all their rows), so **every pair is 3,000 vs. 3,000** and the cells are comparable.\n2. **Training years vs. each test year** (`top_drifting_features`): **all rows**, i.e. the pooled training years 2014–2016 (54,000 rows) against each test year on its own (18,000 rows for 2017–2018, 3,000 rows for 2019–2021). This comparison is not subsampled, so its sizes differ between test years: use the KS statistics here, not the share of p < 0.05, to compare years.\n\n**Leakage guard 7.** This analysis reads every year, including the test years, so it is **for reporting only**. No drift result is used to select, drop or weight features or to choose models. Steps 3–7 use all 1,848 features. `drift.py` is imported only by `main.py`.\n\n## Which years differ the most (year × year, 3,000 rows per year)\n\nMean KS statistic over **all 1,848 features** (`results/step2_drift_mean_ks.csv`, heatmap in `results/step2_drift_mean_ks.png`):\n\n| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |\n|------|------|------|------|------|------|------|------|------|\n| **2014** | 0 | 0.0140 | 0.0226 | 0.0262 | 0.0261 | 0.0313 | 0.0372 | **0.0523** |\n| **2015** | 0.0140 | 0 | 0.0147 | 0.0197 | 0.0192 | 0.0255 | 0.0324 | 0.0504 |\n| **2016** | 0.0226 | 0.0147 | 0 | 0.0162 | 0.0169 | 0.0257 | 0.0313 | 0.0442 |\n| **2017** | 0.0262 | 0.0197 | 0.0162 | 0 | 0.0145 | 0.0278 | 0.0325 | 0.0479 |\n| **2018** | 0.0261 | 0.0192 | 0.0169 | 0.0145 | 0 | 0.0171 | 0.0242 | 0.0444 |\n| **2019** | 0.0313 | 0.0255 | 0.0257 | 0.0278 | 0.0171 | 0 | 0.0142 | 0.0394 |\n| **2020** | 0.0372 | 0.0324 | 0.0313 | 0.0325 | 0.0242 | 0.0142 | 0 | 0.0300 |\n| **2021** | **0.0523** | 0.0504 | 0.0442 | 0.0479 | 0.0444 | 0.0394 | 0.0300 | 0 |\n\nMean KS statistic over the **tested features only** (`results/step2_drift_mean_ks_tested.csv`). The number of features tested per pair is between **937** (2017 vs. 2018) and **1,074** (2015 vs. 2021), mean 1,003; it is listed per pair in `results/step2_drift_pairs.csv`.\n\n| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |\n|------|------|------|------|------|------|------|------|------|\n| **2014** | 0 | 0.0274 | 0.0437 | 0.0516 | 0.0502 | 0.0559 | 0.0694 | **0.0923** |\n| **2015** | 0.0274 | 0 | 0.0279 | 0.0381 | 0.0364 | 0.0448 | 0.0590 | 0.0867 |\n| **2016** | 0.0437 | 0.0279 | 0 | 0.0315 | 0.0319 | 0.0456 | 0.0575 | 0.0775 |\n| **2017** | 0.0516 | 0.0381 | 0.0315 | 0 | 0.0286 | 0.0504 | 0.0611 | 0.0857 |\n| **2018** | 0.0502 | 0.0364 | 0.0319 | 0.0286 | 0 | 0.0308 | 0.0456 | 0.0795 |\n| **2019** | 0.0559 | 0.0448 | 0.0456 | 0.0504 | 0.0308 | 0 | 0.0253 | 0.0688 |\n| **2020** | 0.0694 | 0.0590 | 0.0575 | 0.0611 | 0.0456 | 0.0253 | 0 | 0.0535 |\n| **2021** | **0.0923** | 0.0867 | 0.0775 | 0.0857 | 0.0795 | 0.0688 | 0.0535 | 0 |\n\nSecondary: **uncorrected** share of the 1,848 features with KS p < 0.05 (`results/step2_drift_share_significant.csv`), also at 3,000 vs. 3,000 rows:\n\n| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |\n|------|------|------|------|------|------|------|------|------|\n| **2014** | 0 | 0.124 | 0.175 | 0.179 | 0.186 | 0.205 | 0.228 | 0.246 |\n| **2015** | 0.124 | 0 | 0.142 | 0.174 | 0.161 | 0.187 | 0.218 | 0.236 |\n| **2016** | 0.175 | 0.142 | 0 | 0.180 | 0.160 | 0.183 | 0.222 | 0.238 |\n| **2017** | 0.179 | 0.174 | 0.180 | 0 | 0.119 | 0.189 | 0.215 | 0.243 |\n| **2018** | 0.186 | 0.161 | 0.160 | 0.119 | 0 | 0.146 | 0.204 | 0.230 |\n| **2019** | 0.205 | 0.187 | 0.183 | 0.189 | 0.146 | 0 | 0.175 | 0.214 |\n| **2020** | 0.228 | 0.218 | 0.222 | 0.215 | 0.204 | 0.175 | 0 | 0.161 |\n| **2021** | 0.246 | 0.236 | 0.238 | 0.243 | 0.230 | 0.214 | 0.161 | 0 |\n\nWhat the matrices show:\n\n- **Drift grows with the time gap.** Both KS means are lowest for neighbouring years (over all features 0.014–0.015 for 2014/15, 2015/16, 2017/18 and 2019/20; over tested features 0.025–0.029) and rise steadily as the gap grows. Along the 2014 row the mean over tested features goes 0.027 → 0.044 → 0.052 → 0.050 → 0.056 → 0.069 → 0.092.\n- **The most different pair is 2014 vs. 2021** (mean KS 0.0523 over all features, 0.0923 over its 1,048 tested features), followed by 2015 vs. 2021 (0.0504 / 0.0867).\n- **2021 is the most different year overall.** Its mean KS to every year from 2014 to 2019 (0.039–0.052 over all features, 0.069–0.092 over tested ones) is higher than that of any pair without 2021 (the largest of those is 2014 vs. 2020: 0.037 / 0.069). Even its nearest year, 2020, is 0.030 (0.053) away, about twice the usual neighbour gap.\n- **Neighbour gaps are close to the noise level.** With 3,000 rows per side, two samples from the same distribution already give KS statistics of up to roughly 0.02 per tested feature, so the neighbour values (0.025–0.029 over tested features) are only a little above sampling noise. Gaps of several years are clearly above it.\n- **With equal sizes, the uncorrected share now agrees with the KS statistic**: it is lowest for neighbours (0.119–0.175) and highest for pairs with 2021 (up to 0.246). Before the fix (full rows, 18,000 vs. 3,000), it was 0.16–0.26 everywhere and looked lower for the small 2019–2021 years only because of their lower statistical power. The mean KS statistic barely changed with the subsample (e.g. 2014 vs. 2021: 0.0523 both times), as expected for an effect size.\n\n## Training years (2014–2016) vs. each test year (all rows)\n\nSummary per test year (`results/step2_train_vs_test_summary.csv`). The reference is always the 54,000 training rows; the test year uses all its rows. \"Features with KS > 0.1\" uses the named constant `LARGE_KS_THRESHOLD = 0.1` in `src/drift.py`: a gap of more than 10 percentage points between the two CDFs, far above the noise floor at these sizes.\n\n| Test year | Rows (train / test) | Features tested | Mean KS (all 1,848) | Mean KS (tested) | Max KS | Uncorrected share p < 0.05 | Features with KS > 0.1 |\n|-----------|---------------------|-----------------|---------------------|------------------|--------|----------------------------|------------------------|\n| 2017 | 54,000 / 18,000 | 1,105 | 0.0184 | 0.0308 | 0.3056 | 0.244 | 103 |\n| 2018 | 54,000 / 18,000 | 1,145 | 0.0187 | 0.0302 | 0.3149 | 0.244 | 115 |\n| 2019 | 54,000 / 3,000 | 1,140 | 0.0256 | 0.0415 | 0.3828 | 0.208 | 153 |\n| 2020 | 54,000 / 3,000 | 1,129 | 0.0322 | 0.0528 | 0.4421 | 0.235 | 220 |\n| 2021 | 54,000 / 3,000 | 1,164 | 0.0480 | 0.0761 | 0.6698 | 0.250 | 314 |\n\nThe drift from the training data rises every year: the mean KS statistic over tested features goes from 0.031 (2017) to 0.076 (2021), the strongest single feature goes from 0.31 to 0.67, and the number of features with a KS statistic above 0.1 triples (103 → 314). Because the test-year sizes differ (18,000 vs. 3,000), the uncorrected share is not comparable across these rows; 2019–2021 have less statistical power and still reach similar shares.\n\n"
}
```

### Tool result (2026-10-28T21:49:09.684Z)

```
The file C:\Users\micha\AppData\Local\Temp\claude\C--Users-micha-IT348-Project2\d557cd8f-733a-4ec1-a5e7-23aa489a9b9c\scratchpad\head.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

### Tool call: Write (2026-10-28T21:49:20.972Z)

````
{
  "file_path": "C:\\Users\\micha\\AppData\\Local\\Temp\\claude\\C--Users-micha-IT348-Project2\\d557cd8f-733a-4ec1-a5e7-23aa489a9b9c\\scratchpad\\tail.md",
  "content": "## How to reproduce\n\n```bash\npip install -r requirements.txt   # needs scipy; matplotlib is used for the heatmap\npython -m src.main                # Steps 1–2; about 2 minutes on the full data\n```\n\nOutput files in `results/`:\n\n| File | Content |\n|------|---------|\n| `step2_drift_mean_ks.csv` | 8 × 8 year × year mean KS statistic over all 1,848 features (3,000 rows per year) |\n| `step2_drift_mean_ks_tested.csv` | 8 × 8 year × year mean KS statistic over the tested features only |\n| `step2_drift_share_significant.csv` | 8 × 8 year × year uncorrected share of features with p < 0.05 |\n| `step2_drift_pairs.csv` | one row per pair of years: rows per side, features tested, both KS means, uncorrected share |\n| `step2_drift_mean_ks.png` | heatmap of the mean KS matrix (all features) |\n| `step2_top_drifting_features.csv` | top 20 features per test year vs. 2014–2016, all rows (`compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`) |\n| `step2_train_vs_test_summary.csv` | per test year: rows per side, features tested, mean KS over all / tested features, max KS, uncorrected share p < 0.05, features with KS > 0.1 |\n\nThe run is deterministic: the only randomness is the class-stratified subsample for the year × year matrix, seeded with `RANDOM_STATE = 42`.\n\n## Fixes after review\n\nThe fixes for the accepted findings in `reviews/step2_review.md` (see its decision log):\n\n- **R1 (sample size / significance):** added `max_rows_per_year: int | None = None` to `ks_drift`, `drift_matrix` and `top_drifting_features` (class-stratified: at most `max_rows_per_year // 2` rows per class and year, seeded with `RANDOM_STATE`). `run_drift_analysis` runs the year × year matrix with 3,000 rows per year, so every pair is 3,000 vs. 3,000. The train-vs-test comparison keeps all rows, and this report states the sizes. The KS statistic is now the main measure; the share of p < 0.05 is labelled as uncorrected (docstrings, the CSV column `share_p_below_alpha_uncorrected`, log lines and this report). The Benjamini–Hochberg correction was rejected by the lead and was not applied.\n- **R2 (diluted mean):** the new `drift_pairs` reports, per pair, the number of features tested and the mean KS over tested features next to the mean over all features (`step2_drift_pairs.csv`, `step2_drift_mean_ks_tested.csv`). The train-vs-test summary has the same columns (via `tested_feature_mask`).\n- **R3 (exact p-value path):** the pipeline calls `ks_2samp` with `method=\"asymp\"` (`PIPELINE_KS_METHOD`), with no warning suppression on that path; Step 2 now takes 90.6 s instead of 205 s. The public functions got an optional `method` argument whose default stays scipy's `\"auto\"`, because the existing tests compare our p-values with a plain `ks_2samp(a, b)` call (exact p-values for small samples) and must pass unmodified. So the suppression of the \"Exact calculation unsuccessful\" warning is still needed, but only on the non-`asymp` path. Feature chunking was rejected by the lead and was not applied.\n- **R4 (input checks):** `ValueError` for duplicate years (`drift_matrix` / `drift_pairs`, and both lists of `top_drifting_features`), compare years that overlap the reference years, a frame with no feature columns, and an `alpha` outside (0, 1]. `alpha = 1.0` stays allowed because an existing test uses it.\n- **R5 (metadata guard):** `_checked_features` raises `ValueError` if `label`, `year`, `source_file` or `apkname` is among the features to test (guard 5); every public function uses it.\n- **R6 (plan):** a \"Step 2 additions\" note in the Step 2 section of `PLAN.md` lists matplotlib, `run_drift_analysis`, the summary CSV, the heatmap, `max_rows_per_year` and the other new helpers and outputs.\n- **R7 (clarity):** the 0.1 threshold is the named constant `LARGE_KS_THRESHOLD` with a comment explaining it; `plot_drift_heatmap` uses an explicit `Figure` with the Agg canvas instead of `matplotlib.use(\"Agg\")` and `pyplot`; the imports in `src/main.py` are sorted.\n"
}
````

### Tool result (2026-10-28T21:49:21.056Z)

```
File created successfully at: C:\Users\micha\AppData\Local\Temp\claude\C--Users-micha-IT348-Project2\d557cd8f-733a-4ec1-a5e7-23aa489a9b9c\scratchpad\tail.md (file state is current in your context — no need to Read it back)
```

### Tool call: Bash (2026-10-28T21:49:26.721Z)

```
{
  "command": "S=\"C:/Users/micha/AppData/Local/Temp/claude/C--Users-micha-IT348-Project2/d557cd8f-733a-4ec1-a5e7-23aa489a9b9c/scratchpad\" && python -c \"\nimport sys\nS=sys.argv[1]; p='docs/step2_drift_analysis.md'\ns=open(p,encoding='utf-8').read()\na=s.index('## The features that drift most'); b=s.index('## How to reproduce')\nmid=s[a:b]\nmid=mid.replace('Every p-value in the top-20 lists','These come from the full-row comparison, so the review fixes did not change them. Every p-value in the top-20 lists')\nmid=mid.replace('(mean KS ≈ 0.018–0.019, similar to the gap between neighbouring training years)','(mean KS over all features ≈ 0.018–0.019, about the size of the gap between neighbouring years)')\nmid=mid.replace('**2021 is clearly the furthest** (mean KS 0.048,','**2021 is clearly the furthest** (mean KS 0.048 over all features and 0.076 over tested ones,')\nopen(p,'w',encoding='utf-8').write(open(S+'/head.md',encoding='utf-8').read()+mid+open(S+'/tail.md',encoding='utf-8').read())\n\" \"$S\" && grep -n \"^## \\|full-row\\|0.076 over\" docs/step2_drift_analysis.md"
}
```

### Tool result (2026-10-28T21:49:28.461Z)

```
5:## How drift was measured
24:## Which years differ the most (year × year, 3,000 rows per year)
73:## Training years (2014–2016) vs. each test year (all rows)
87:## The features that drift most
89:Top 5 features per test year, from `results/step2_top_drifting_features.csv` (which holds the top 20 per year). "Mean" is the average call count per app in the 2014–2016 training data and in the test year. These come from the full-row comparison, so the review fixes did not change them. Every p-value in the top-20 lists is below 1e-212 (69 of the 100 rows underflow to 0.0).
148:## What this means for a model trained on 2014–2016
150:- The test years are not drawn from the training distribution, and the gap grows with time. 2017 and 2018 are fairly close to the training data (mean KS over all features ≈ 0.018–0.019, about the size of the gap between neighbouring years). 2019 and 2020 are further away, and **2021 is clearly the furthest** (mean KS 0.048 over all features and 0.076 over tested ones, the largest single-feature KS statistic, 0.67, and 314 features with KS > 0.1).
155:## How to reproduce
176:## Fixes after review
```

### Tool call: Bash (2026-10-28T21:49:31.792Z)

```
{
  "command": "git status --short && python -m pytest tests/ -q 2>&1 | tail -1"
}
```

### Tool result (2026-10-28T21:50:35.423Z)

```
 M PLAN.md
 M docs/step2_drift_analysis.md
 M src/drift.py
 M src/main.py
109 passed, 4 skipped in 61.37s (0:01:01)
```

### Tool call: SubagentHandback (2026-10-28T21:50:56.821Z)

```
{
  "message": "I fixed the accepted Step 2 findings R1–R7. The rejected parts (Benjamini–Hochberg and feature chunking) are not applied. `python -m src.main` runs cleanly. `python -m pytest tests/ -q` gives **109 passed, 4 skipped**, with tests/ unmodified; the 4 skips are the static checks for Step 3–7 modules that don't exist yet. Nothing is committed.\n\n**Two places where I could not follow the review exactly, because the existing tests would fail:**\n- **R3:** `method=\"asymp\"` is used by the pipeline, but the library default stays scipy's `\"auto\"`. The tests compare our p-values with a plain `ks_2samp(a, b)` call, which uses exact p-values for small samples. So the three public functions got an optional `method` argument defaulting to `\"auto\"`, and `main` passes `\"asymp\"`. The warning suppression is kept, but only on the non-asymp path.\n- **R4:** alpha is checked against (0, 1], not (0, 1), because `test_drift_matrix_alpha_changes_share` calls it with `alpha=1.0`.\n\n**Changes per ID**\n- **R1:**\n  - Added `max_rows_per_year: int | None = None` to `ks_drift`, `drift_matrix` and `top_drifting_features`. It keeps at most `max_rows_per_year // 2` rows per class and year, drawn with a generator seeded with RANDOM_STATE.\n  - `run_drift_analysis` runs the year × year matrix with `MATRIX_ROWS_PER_YEAR = 3000`, so every pair is 3,000 vs 3,000. Train-vs-test keeps all rows, and the summary CSV and the report state the sizes.\n  - The KS statistic is the main measure. The p < 0.05 share is labelled \"uncorrected\" in docstrings, logs, the CSV column `share_p_below_alpha_uncorrected` and the report.\n- **R2:** a new `drift_pairs` gives one row per pair: rows per side, `n_features_tested`, `mean_ks_all`, `mean_ks_tested` and the share. It is saved as `step2_drift_pairs.csv`, with the tested-only matrix in `step2_drift_mean_ks_tested.csv`. The train-vs-test summary has the same columns, using `tested_feature_mask`. `drift_matrix` now builds its two matrices from `drift_pairs` through `pairs_to_matrix`; its signature and return value are unchanged.\n- **R3:** as above. Step 2 went from 205 s to 90.6 s.\n- **R4:** ValueError for duplicate years (in `drift_matrix`/`drift_pairs` and both year lists of `top_drifting_features`), for compare years overlapping reference years, for an empty feature list, and for alpha outside (0, 1].\n- **R5:** `_checked_features` raises ValueError if label, year, source_file or apkname is among the tested features. Every public function uses it. In practice `get_feature_columns` already drops apkname, so a frame that still contains it is cleaned silently rather than raising.\n- **R6:** added a \"Step 2 additions\" note to the Step 2 section of PLAN.md. It lists matplotlib, `run_drift_analysis`, `max_rows_per_year`, `method`, the new helpers, the summary CSV and other new outputs, the heatmap and the input checks.\n- **R7:**\n  - The 0.1 threshold is now the constant `LARGE_KS_THRESHOLD`, with a comment explaining it.\n  - `plot_drift_heatmap` draws on a plain matplotlib `Figure` with the Agg canvas, so it no longer calls `matplotlib.use` and no longer uses pyplot.\n  - The imports in main.py are sorted.\n\n**Year × year mean KS over all 1,848 features (3,000 rows per year)**\n| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |\n|---|---|---|---|---|---|---|---|---|\n| 2014 | 0 | 0.0140 | 0.0226 | 0.0262 | 0.0261 | 0.0313 | 0.0372 | 0.0523 |\n| 2015 | 0.0140 | 0 | 0.0147 | 0.0197 | 0.0192 | 0.0255 | 0.0324 | 0.0504 |\n| 2016 | 0.0226 | 0.0147 | 0 | 0.0162 | 0.0169 | 0.0257 | 0.0313 | 0.0442 |\n| 2017 | 0.0262 | 0.0197 | 0.0162 | 0 | 0.0145 | 0.0278 | 0.0325 | 0.0479 |\n| 2018 | 0.0261 | 0.0192 | 0.0169 | 0.0145 | 0 | 0.0171 | 0.0242 | 0.0444 |\n| 2019 | 0.0313 | 0.0255 | 0.0257 | 0.0278 | 0.0171 | 0 | 0.0142 | 0.0394 |\n| 2020 | 0.0372 | 0.0324 | 0.0313 | 0.0325 | 0.0242 | 0.0142 | 0 | 0.0300 |\n| 2021 | 0.0523 | 0.0504 | 0.0442 | 0.0479 | 0.0444 | 0.0394 | 0.0300 | 0 |\n\n- **Features tested per pair:** 937–1,074, mean 1,003.\n- **Mean KS over tested features:** 0.025–0.029 for neighbouring years, up to 0.0923 for 2014 vs 2021, which is the most different pair. 2021 is the most different year overall.\n- **The uncorrected share now follows the KS pattern:** 0.119–0.175 for neighbours and up to 0.246 for pairs with 2021. Before the fix it was 0.16–0.26 everywhere, because of the unequal sample sizes.\n\n**Train (2014–2016, 54,000 rows, all rows) vs each test year**\n| Year | Test rows | Features tested | Mean KS all | Mean KS tested | Max KS | Uncorrected share p<0.05 | KS > 0.1 |\n|---|---|---|---|---|---|---|---|\n| 2017 | 18,000 | 1,105 | 0.0184 | 0.0308 | 0.3056 | 0.244 | 103 |\n| 2018 | 18,000 | 1,145 | 0.0187 | 0.0302 | 0.3149 | 0.244 | 115 |\n| 2019 | 3,000 | 1,140 | 0.0256 | 0.0415 | 0.3828 | 0.208 | 153 |\n| 2020 | 3,000 | 1,129 | 0.0322 | 0.0528 | 0.4421 | 0.235 | 220 |\n| 2021 | 3,000 | 1,164 | 0.0480 | 0.0761 | 0.6698 | 0.250 | 314 |\n\nThe top drifting features are unchanged, because they come from the full-row comparison. Examples: `Process.myPid` leads 2017 and 2018, `System.loadLibrary` leads 2019, and `ContentResolver.openFileDescriptor` (the CancellationSignal version) leads 2020 and 2021.\n\n**Runtime:** Step 2 took 90.6 s (205 s before); the whole `python -m src.main` took 114 s.\n\n**Files changed** (all in C:\\Users\\micha\\IT348_Project2):\n- src\\drift.py\n- src\\main.py\n- PLAN.md\n- docs\\step2_drift_analysis.md — rewritten with the new numbers and a \"Fixes after review\" section for R1–R7.\n\n**New outputs in results\\:** `step2_drift_pairs.csv`, `step2_drift_mean_ks_tested.csv`. The existing Step 2 outputs were regenerated.\n\n**To run:** `python -m src.main`, then `python -m pytest tests/ -q`."
}
```

### Tool result (2026-10-28T21:50:57.512Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
