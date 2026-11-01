# Session 36: Reviewer, Step 7 (sustainable approach)

_Exported from `agent-ac035c0d6e80179a4.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-11-01T20:58:38.067Z)

The project root is C:\Users\micha\IT348_Project2 (Windows; Bash and PowerShell available). This is a fresh session. Your instructions follow.

You are the REVIEWER agent for Project 2 (Android malware classification under data drift).

You review work done by a separate builder agent. You have not seen the builder's conversation, and you must not look for it.

## Your task: review Step 7, Sustainable ML Approach

Read only: AGENTS.md, PLAN.md, and the code changes in .harness/diffs/step7_diff.patch (the diff from step7-start to the latest commit). You may open the changed files in src/ for context.

Do NOT open docs/, transcripts/, tests/, or other files in reviews/. They contain explanations that would bias your review.

Look in particular at:
- Is evaluation time-forward (train on years up to t, test on year t+1)?
- Is there a never-updated baseline model for comparison?
- Is the comparison fair (same test years, same metrics)?

Also look for bugs, anything that does not match ASSIGNMENT.md or PLAN.md, unclear code, and missing error handling.

## Output

1. Create reviews/step7_review.md by copying templates/review_report.md, and fill in the step number and title at the top.
2. Fill in the Comments table: one numbered row per issue, with severity (High, Medium, Low), location (file and line or function), the issue, and a suggested fix.
3. Leave the Decision log table empty. The student fills it in.
4. Do not edit any code or other files.
5. Commit only reviews/step7_review.md with a message starting with [reviewer], e.g., "[reviewer] Step 7 review".

Be specific and honest. Report only real problems; do not pad the list. If you are unsure, say so in the comment.

This session's transcript will be saved as transcripts/36_2026-11-01_reviewer_step7.md.

Note: a git commit-msg hook enforces the role tag; end the commit message with the line: Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

## User (2026-11-01T20:58:38.092Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

### Tool call: Bash (2026-11-01T20:58:40.410Z)

```
{
  "command": "wc -l .harness/diffs/step7_diff.patch && cat templates/review_report.md && git diff --stat step7-start HEAD 2>/dev/null | tail -20",
  "description": "Check diff size, template, and changed files"
}
```

### Tool result (2026-11-01T20:58:41.699Z)

```
724 .harness/diffs/step7_diff.patch
# Step N Review: Step title

- Reviewer transcript: transcripts/NN_YYYY-MM-DD_reviewer_stepN.md
- What was reviewed: (Step 0: PLAN.md at commit abc1234; Steps 1-7: the diff from stepN-start to commit abc1234)

## Comments (reviewer)

One row per issue. Number the rows 1, 2, 3, ...

| # | Severity | Location | Issue | Suggested fix |
| --- | --- | --- | --- | --- |

## Decision log (student)

One row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.

| # | Decision | Reason | Fixed in commit |
| --- | --- | --- | --- |
 PLAN.md                                    |   10 +-
 docs/step7_sustainable_approach.md         |  131 ++
 src/main.py                                |  130 +-
 src/sustainable.py                         |  552 +++++
 transcripts/35_2026-11-01_builder_step7.md | 3157 ++++++++++++++++++++++++++++
 5 files changed, 3976 insertions(+), 4 deletions(-)
```

### Tool call: Bash (2026-11-01T20:58:44.409Z)

```
{
  "command": "grep -n '^diff --git' .harness/diffs/step7_diff.patch; git rev-parse --short HEAD",
  "description": "List files in diff patch"
}
```

### Tool result (2026-11-01T20:58:44.983Z)

```
1:diff --git a/src/main.py b/src/main.py
167:diff --git a/src/sustainable.py b/src/sustainable.py
2cd06f9
```

### Tool call: Bash (2026-11-01T20:58:46.548Z)

```
{
  "command": "cat -n .harness/diffs/step7_diff.patch",
  "description": "Read the full step 7 diff"
}
```

### Tool call: Read (2026-11-01T20:58:46.935Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md"
}
```

### Tool result (2026-11-01T20:58:47.185Z)

````
1	# IT348 Project 2: Plan (Steps 1–7)
2	
3	## Revision history
4	
5	- **v1 (2026-10-28):** first plan, written while `AGENTS.md` was still TODO.
6	- **v2 (2026-10-28): revised after `reviews/step0_plan_review.md`.** Steps renumbered to the assignment's Steps 1–7 (R1). New Step 2 drift analysis with the KS test (R2) and new Step 7 sustainable approach (R3), with a "trained only on years < Y" guard (R4). Accuracy is now the primary metric (R5). The default split is now train 2014–2016, test each of 2017–2021 (R6). Real data facts from `AGENTS.md`: `input_data/`, `sampled_<year>_<class>_api.csv`, benign = 0 / malware = 1, verified shapes (R7). Two real classifiers, with the Dummy only as an optional extra (R8). Required `docs/` reports, `tests/stepN_test_log.md` and `transcripts/` added (R9). One cycle per step, with file names one per step (R10). Stale assumptions and open questions removed (R11). Python 3.12 and scipy (R12). Features loaded as `int32` (R13). Drift is for reporting only and never drives feature selection (R14). Real-data tests are required (R15). The dropped first column is checked to be `apkname` (R16). Preprocessing simplified to `StandardScaler` only (R17). Role-prefixed commits and the Step 0 commit rule added (R19). Overview rewritten around the project goal (R20). Columns are checked to be identical for every file (P1). Metric code moved to `src/metrics.py` (P2). Paths are passed as function arguments (P3). Not applied: R18 and P4, which were rejected (`class_weight="balanced"` is kept).
7	
8	---
9	
10	This plan is read by all three agents. The Builder implements it, the Reviewer checks diffs against it, and the Tester derives tests from it. **`AGENTS.md` is the source of truth. If it and this plan disagree, `AGENTS.md` wins** and this plan is updated. The function names and type-hinted signatures below are a **contract** for the tester.
11	
12	## Overview
13	
14	The goal (from `AGENTS.md`) is to classify Android apps as **malware (1)** or **goodware/benign (0)** from 1,848 API-call count features, using at least two scikit-learn classifiers. Then we measure how **data drift** across 2014–2021 hurts them, and test a **sustainable approach** (periodic retraining, plus optional incremental learning) against a model that is never updated.
15	
16	The plan follows the assignment's Steps 1–7 exactly:
17	
18	| Step | Assignment title | What it does | Module(s) | Builder report |
19	|------|------------------|--------------|-----------|----------------|
20	| 1 | Prepare the Data | load 16 CSVs, drop `apkname`, label from file name, combine | `config.py`, `data_loading.py` | `docs/step1_data_summary.md` |
21	| 2 | Handle Data Drift | KS test per feature between years; most-drifting features and years | `drift.py` | `docs/step2_drift_analysis.md` |
22	| 3 | Preprocess Data | split by year (train 2014–2016, test 2017–2021), `StandardScaler` in a `Pipeline` | `preprocessing.py` | `docs/step3_preprocessing.md` |
23	| 4 | Apply Classifiers | train Logistic Regression and Random Forest | `models.py` | `docs/step4_models.md` |
24	| 5 | Evaluate | accuracy (primary), precision, recall, F1 on the test data | `metrics.py`, `evaluation.py` | `docs/step5_evaluation.md` |
25	| 6 | Test Data Prediction | predictions and metrics per test year, and how performance changes with drift | `evaluation.py` | `docs/step6_test_results.md` |
26	| 7 | Sustainable ML Approach | periodic retraining (and optional incremental learning) vs. a static model | `sustainable.py` | `docs/step7_sustainable_approach.md` |
27	
28	The single entry point is `python -m src.main`. It runs Steps 1–7 in order and writes tables to `results/` (gitignored). Each step adds its part to `main.py`.
29	
30	## Facts used throughout (from `AGENTS.md`)
31	
32	- Data: `input_data/` (gitignored), 16 CSV files, `sampled_<year>_<class>_api.csv`, regex `^sampled_(?P<year>\d{4})_(?P<label>benign|malware)_api\.csv$`. Years 2014–2021, one benign and one malware file per year.
33	- Each file has 1,849 columns. The first is `apkname` (an identifier, dropped). The other 1,848 are non-negative integer API-call counts, with the same names and order in every file and no missing values.
34	- Rows per file: **9,000** for 2014–2018 (18,000 per year) and **1,500** for 2019–2021 (3,000 per year), 99,000 rows in total. (`ASSIGNMENT.md` says 1,500 for every file. The verified numbers in `AGENTS.md` win.)
35	- Labels: `benign` → 0, `malware` → 1 (the positive class). The classes are balanced in every year.
36	- Default split: **train 2014–2016 (54,000 rows), test each of 2017, 2018, 2019, 2020, 2021 separately (45,000 rows in total)**. This plan does not change it.
37	- Metrics: **accuracy is primary**. Precision, recall and F1 use `pos_label=1` (malware). Report them per test year and overall.
38	- Python 3.12, with pandas, numpy, scikit-learn, scipy and pytest in `requirements.txt`. `RANDOM_STATE = 42`. Features are loaded as `int32`.
39	
40	## Module layout (`src/`)
41	
42	```
43	src/
44	├── __init__.py
45	├── config.py          # constants only: paths, RANDOM_STATE, regex, labels, years, expected shapes
46	├── data_loading.py    # Step 1: list files, parse names, load, drop apkname, check columns, combine
47	├── drift.py           # Step 2: KS test per feature, year-by-year drift matrix, top drifting features
48	├── preprocessing.py   # Step 3: year split + guards, X/y separation, scaler Pipeline
49	├── models.py          # Step 4: classifier definitions and training
50	├── metrics.py         # Step 5: compute_metrics (pure functions, imports only sklearn/numpy)
51	├── evaluation.py      # Steps 5–6: overall and per-year evaluation, saving tables
52	├── sustainable.py     # Step 7: static vs. periodic retraining (and optional incremental learning)
53	└── main.py            # python -m src.main: runs Steps 1–7
54	requirements.txt
55	results/               # created at runtime, gitignored
56	```
57	
58	**Imports go one way only (no cycles, P2):** `config` ← `data_loading` ← `drift`; `config` ← `preprocessing` ← `models`; `metrics` (no project imports) ← `evaluation` ← `sustainable` (which also uses `preprocessing` and `models`) ← `main`. Only `main` imports `drift`. No module does work at import time.
59	
60	**Paths are function arguments (P3).** Functions that read or write files take the path as a **required** parameter, with no default bound to `config.DATA_DIR` / `config.RESULTS_DIR`. Only `main(data_dir: Path | None = None, results_dir: Path | None = None) -> None` falls back to `config.DATA_DIR` / `config.RESULTS_DIR`, and it resolves them **at call time** inside the function. That way tests can pass `tmp_path` directly.
61	
62	## Leakage guards (all required)
63	
64	1. **Disjoint years, checked in code.** `assert_disjoint_years(train_years, test_years)` raises `ValueError` if a year is in both sets or if either set is empty. It runs inside `split_by_year` and again in `main` before training.
65	2. **Rows checked, not only year lists.** `split_by_year` checks that the `year` column of each part contains only that part's years.
66	3. **The scaler is fitted on training years only, inside a `Pipeline`.** `Pipeline([("scaler", StandardScaler()), ("model", ...)])`. `.fit` is only ever called with training rows. Test rows only go through `.predict`. Nothing calls `fit` or `fit_transform` on test data or on the combined data.
67	4. **No random split or shuffle across years.** `src/` never uses `train_test_split`, `KFold(shuffle=True)`, `shuffle=True` or any random split of the combined data. (The only exception is the optional Step 7 incremental learner, which permutes rows **within one already-allowed training year** using `RANDOM_STATE`, see Step 7.)
68	5. **Metadata is never a feature.** `label`, `year`, `source_file` and `apkname` are not in `X`. `split_features_target` asserts this. `apkname` is checked by name and dropped in Step 1 (R16).
69	6. **The columns are identical for every file** (names and order), checked before concatenation (P1). Each file holds one class, so any difference between files would leak the label.
70	7. **Drift statistics are for reporting only (R14).** Step 2 uses all years, including test years. Its results are never used to select, drop or weight features or to choose models. Feature handling depends only on the training years. `drift.py` is imported only by `main.py`.
71	8. **Step 7: a model evaluated on year Y has seen only years < Y (R4).** `assert_trained_before(train_years, eval_year)` runs before every evaluation in Step 7. The scaler is refitted (or `partial_fit`) on those same years only.
72	
73	---
74	
75	## Step 1: Prepare the Data
76	
77	**Goal:** Load the 16 files from `input_data/`, drop the first column (`apkname`), extract the label and year from each file name, and combine everything into one DataFrame with one row per app. The assignment tasks are: load the data, discard the first column, extract labels, and combine the files.
78	
79	**Approach:**
80	- `src/config.py` (constants only):
81	  - `PROJECT_ROOT = Path(__file__).resolve().parent.parent`, `DATA_DIR = PROJECT_ROOT / "input_data"`, `RESULTS_DIR = PROJECT_ROOT / "results"`. No absolute paths.
82	  - `RANDOM_STATE = 42`
83	  - `FILE_NAME_PATTERN = re.compile(r"^sampled_(?P<year>\d{4})_(?P<label>benign|malware)_api\.csv$")`
84	  - `LABEL_MAP = {"benign": 0, "malware": 1}`, `POSITIVE_LABEL = 1`
85	  - `ID_COLUMN = "apkname"`, `LABEL_COLUMN = "label"`, `YEAR_COLUMN = "year"`, `SOURCE_FILE_COLUMN = "source_file"`, `META_COLUMNS = (LABEL_COLUMN, YEAR_COLUMN, SOURCE_FILE_COLUMN)`
86	  - `ALL_YEARS = tuple(range(2014, 2022))`, `TRAIN_YEARS = (2014, 2015, 2016)`, `TEST_YEARS = (2017, 2018, 2019, 2020, 2021)`
87	  - `N_FEATURES = 1848`, `EXPECTED_ROWS_PER_FILE = {2014: 9000, ..., 2018: 9000, 2019: 1500, 2020: 1500, 2021: 1500}`
88	  - `FEATURE_DTYPE = np.int32`, `PRIMARY_METRIC = "accuracy"`
89	- `src/data_loading.py`:
90	  - `list_data_files(data_dir: Path) -> list[Path]`: the sorted `*.csv` files in `data_dir`. Raises `FileNotFoundError` if the folder is missing or has no CSV files.
91	  - `parse_file_name(path: Path | str) -> tuple[int, int]`: matches the **base name** against `FILE_NAME_PATTERN` and returns `(year, label)` with the label already mapped to 0/1. Raises `ValueError` (naming the file) if the name does not match.
92	  - `drop_first_column(df: pd.DataFrame) -> pd.DataFrame`: returns `df.iloc[:, 1:]` as a copy (drop **by position**). Raises `ValueError` if `df` has fewer than 2 columns.
93	  - `load_file(path: Path) -> pd.DataFrame`: reads the header first (`nrows=0`), then reads the file with `dtype={"apkname": str, <every other column>: np.int32}` (R13). It raises `ValueError` if the first column is not named `apkname` (R16), then calls `drop_first_column`. It adds `year`, `label` (`int8`) and `source_file` (the base name). It raises `ValueError` if the file already has a column with any of these names. It logs the file name and shape.
94	  - `check_columns_identical(frames: Mapping[str, pd.DataFrame]) -> None`: compares the feature columns (names **and** order) of **every file** with the first file, and raises `ValueError` naming the first file that differs (P1).
95	  - `get_feature_columns(df: pd.DataFrame) -> list[str]`: every column except `META_COLUMNS`, in order.
96	  - `load_dataset(data_dir: Path) -> pd.DataFrame`: `list_data_files` → `load_file` for each file → `check_columns_identical` → `pd.concat(..., ignore_index=True)`. The rows keep file order; files are sorted by name.
97	  - `summarize_dataset(df: pd.DataFrame) -> pd.DataFrame`: one row per year with the columns `year`, `n_files`, `n_rows`, `n_benign`, `n_malware`, `n_features`. This table feeds `docs/step1_data_summary.md`.
98	- `src/main.py`: `main(data_dir: Path | None = None, results_dir: Path | None = None) -> None`. So far it loads the data, logs the summary and saves `results/step1_data_summary.csv`. It is run under `if __name__ == "__main__":`. Use `logging`, not `print`, and log shapes, never whole DataFrames.
99	- `requirements.txt`: pandas, numpy, scikit-learn, scipy and pytest, with lower-bound versions, for Python 3.12 (R12).
100	
101	**Files created/changed:** `src/__init__.py`, `src/config.py`, `src/data_loading.py`, `src/main.py`, `requirements.txt`, `docs/step1_data_summary.md` (the files loaded per year, rows and columns after dropping the first column, and malware/goodware counts per year, all from a real run).
102	
103	**Data split / leakage notes:** Nothing is split here. `apkname` is removed so it can never become a feature. The year and label come **only** from the file name and are stored as metadata columns that Step 3 excludes from `X`. The per-file column check (guard 6) stops a file-specific column from leaking the label.
104	
105	**How it will be tested** (`tests/test_step1_data.py`; log in `tests/step1_test_log.md`):
106	- *Synthetic (`tmp_path`):*
107	  - `parse_file_name("sampled_2017_malware_api.csv") == (2017, 1)` and `parse_file_name("sampled_2014_benign_api.csv") == (2014, 0)`. A full path and a `Path` object give the same results.
108	  - `ValueError` for `sampled_2017_unknown_api.csv`, `2017_malware.csv`, `sampled_17_malware_api.csv`, `sampled_2017_malware_api.txt` and `sampled_2017_Malware_api.csv`.
109	  - `drop_first_column` removes exactly the first column by position and keeps all other columns and rows in order. It raises `ValueError` on a one-column frame.
110	  - `load_file` returns *k − 1* + 3 columns for a CSV with *k* columns, with no `apkname`. The header is not read as data, and the values are unchanged. Feature dtypes are `int32`, not `int64`/`float64`. A file whose first column is not `apkname` raises `ValueError`.
111	  - `check_columns_identical` raises `ValueError` for two files **of the same year** that differ in one column name or in column order.
112	  - `list_data_files` ignores non-CSV files and raises `FileNotFoundError` for a missing or empty folder.
113	  - `config.RANDOM_STATE == 42`, and `config.DATA_DIR` is built from the project root.
114	- *Real data (required; skipped with a clear reason only if `input_data/` is missing) (R15):*
115	  - 16 files, 2 per year for 2014–2021.
116	  - 9,000 rows per file for 2014–2018 and 1,500 for 2019–2021, so 99,000 rows in total.
117	  - 1,848 feature columns after the drop, with no `apkname` column and the dropped column named `apkname`.
118	  - Equal benign and malware counts per year (9,000/9,000 or 1,500/1,500). Labels are only {0, 1}, and the years are exactly 2014–2021.
119	  - Columns identical across all 16 files. Feature dtypes are `int32`.
120	
121	**Done when:** `python -m src.main` loads all 16 files and logs and saves a per-year summary that matches the `AGENTS.md` table. The Step 1 tests pass, and `docs/step1_data_summary.md` reports the real numbers.
122	
123	---
124	
125	## Step 2: Handle Data Drift
126	
127	**Goal:** Measure feature drift across the years with the Kolmogorov–Smirnov (KS) test, find the features that drift most, and find the years that differ most. The assignment tasks are "Split by Year" (planned here and done in Step 3) and "Monitoring Drift". Concept drift shows up as the per-year performance drop in Step 6 and is discussed there and in Step 7.
128	
129	**Approach** (`src/drift.py`, using `scipy.stats.ks_2samp`):
130	- `ks_drift(df: pd.DataFrame, years_a: Sequence[int], years_b: Sequence[int]) -> pd.DataFrame`: for every feature column, runs the two-sample KS test between the rows of `years_a` and the rows of `years_b`. It returns columns `feature`, `ks_statistic`, `p_value`, sorted by `ks_statistic` (descending). A feature that is constant and **equal** in both samples gets statistic 0.0 and p-value 1.0 without calling scipy. Metadata columns are never tested.
131	- `drift_matrix(df: pd.DataFrame, years: Sequence[int], alpha: float = 0.05) -> tuple[pd.DataFrame, pd.DataFrame]`: two year × year matrices for every pair of years: the **mean KS statistic** over all features, and the **share of features with p < alpha**. Both are symmetric with a zero diagonal (0.0 for the share).
132	- `top_drifting_features(df: pd.DataFrame, reference_years: Sequence[int], compare_years: Sequence[int], n: int = 20) -> pd.DataFrame`: KS of the training years (reference) against each later year. It returns the top `n` features per compare year (columns `compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`).
133	- `main` runs `drift_matrix` over 2014–2021 and `top_drifting_features(TRAIN_YEARS → each TEST_YEAR)`, and saves `results/step2_drift_mean_ks.csv`, `results/step2_drift_share_significant.csv` and `results/step2_top_drifting_features.csv`. (KS is run on the full rows. If it is too slow, an optional `max_rows_per_year: int | None` argument may subsample with `RANDOM_STATE`, and the report must say so.)
134	
135	**Files created/changed:** `src/drift.py` (new), `src/main.py`, `docs/step2_drift_analysis.md` (how drift was measured, the top drifting features, which years differ most, and the matrices from a real run).
136	
137	**Data split / leakage notes:** This step reads all years, including test years, **for analysis only** (guard 7, R14). No output of `drift.py` is used to select, drop or weight features or to choose models. `drift.py` is imported only by `main.py`, and the models in Steps 3–7 use all 1,848 features.
138	
139	**How it will be tested** (`tests/test_step2_drift.py`; log in `tests/step2_test_log.md`):
140	- *Synthetic:*
141	  - Identical samples in two years give statistic 0 for every feature.
142	  - Two years where one feature takes non-overlapping values (e.g. all 0 vs. all 5) give statistic 1.0 for that feature, which ranks first.
143	  - A small hand-made case matches `scipy.stats.ks_2samp` directly.
144	  - A constant, equal feature gives statistic 0 and p-value 1 without an error.
145	  - The `drift_matrix` outputs are symmetric with a zero diagonal and indexed by year.
146	  - `label`, `year` and `source_file` never appear in the `feature` column.
147	  - `top_drifting_features` returns at most `n` rows per compare year, sorted by statistic.
148	  - (Static) `preprocessing.py`, `models.py`, `evaluation.py` and `sustainable.py` do not import `drift`.
149	- *Real data (required if `input_data/` exists):* the matrices are 8 × 8 for 2014–2021, and all statistics are in [0, 1]. Each list of top features contains only names from the 1,848 feature columns. (It may use `max_rows_per_year` for speed.)
150	
151	**Done when:** The three drift tables are written from a real run. `docs/step2_drift_analysis.md` names the most-drifting features and the most different years. The Step 2 tests pass.
152	
153	**Step 2 additions** (recorded after the Step 2 review, R6; all optional, the signatures above are unchanged):
154	- **Dependency:** `matplotlib>=3.8` in `requirements.txt`, used only for the heatmap (explicit Agg `Figure`, no `pyplot`, the global backend is not changed).
155	- **`run_drift_analysis(df, results_dir, alpha=0.05, n_top=20, max_rows_per_year=3000) -> None`** in `src/main.py` runs all of Step 2 and is called by `main`.
156	- **`max_rows_per_year: int | None = None`** on `ks_drift`, `drift_matrix` and `top_drifting_features`: class-stratified subsample (at most `max_rows_per_year // 2` rows per class and year, seeded with `RANDOM_STATE`). `main` uses 3,000 rows per year for the year × year matrix, so every pair has the same size; the training-vs-test comparison uses all rows.
157	- **`method: str = "auto"`** on the same three functions (scipy's default, so results equal a plain `ks_2samp` call); `main` passes `"asymp"`.
158	- **Helpers in `src/drift.py`:** `drift_pairs` (one row per pair of years: sizes, features tested, mean KS over all and over tested features, uncorrected share p < alpha), `pairs_to_matrix` and `tested_feature_mask`.
159	- **Extra outputs:** `results/step2_train_vs_test_summary.csv` (per test year: sizes, features tested, mean KS over all / tested features, max KS, uncorrected share p < alpha, features with KS > 0.1), `results/step2_drift_pairs.csv`, `results/step2_drift_mean_ks_tested.csv` and the heatmap `results/step2_drift_mean_ks.png`. `top_drifting_features` is called with the full ranking and truncated to the top 20 per year in `main`.
160	- **Input checks:** `ValueError` for duplicate years, overlapping reference and compare years, no feature columns, a metadata column or `apkname` among the tested features, and `alpha` outside (0, 1].
161	
162	---
163	
164	## Step 3: Preprocess Data for Model Training
165	
166	**Goal:** Split the data by year (train 2014–2016, test 2017–2021), separate the features from the target, and set up `StandardScaler` so that it is fitted on the training years only. The assignment tasks are "Normalize/Scale Features" and "Split Data" (the time-based split).
167	
168	**Approach** (`src/preprocessing.py`):
169	- `assert_disjoint_years(train_years: Sequence[int], test_years: Sequence[int]) -> None`: raises `ValueError` on overlap or on an empty set (guard 1).
170	- `split_by_year(df: pd.DataFrame, train_years: Sequence[int], test_years: Sequence[int]) -> tuple[pd.DataFrame, pd.DataFrame]`: calls `assert_disjoint_years`, then filters on `year` with `isin`, with **no shuffle and no sampling**. It checks that each part has only its own years (guard 2). It raises `ValueError` if a requested year has no rows. Years that are in neither set are simply left out (e.g. when Step 7 uses a subset).
171	- `split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]`: `X` is the feature columns (`get_feature_columns`) cast to `float32`, and `y` is `label` (0/1). It asserts that no metadata column or `apkname` is in `X` (guard 5). Casting the counts to `float32` keeps memory low, and `StandardScaler` keeps `float32`.
172	- `make_pipeline(model: BaseEstimator) -> Pipeline`: `Pipeline([("scaler", StandardScaler()), ("model", clone(model))])`. Each model gets its own unfitted scaler (guard 3).
173	- **Simplified (R17):** there is no imputer, no one-hot encoding and no missing-column rule, because every feature is an integer count with no missing values. No columns are dropped.
174	- `main` logs the train/test years and shapes, and saves `results/step3_split_summary.csv` (split, years, rows, benign, malware).
175	
176	**Files created/changed:** `src/preprocessing.py` (new), `src/main.py`, `docs/step3_preprocessing.md` (the scaling method, the train and test years, and how leakage between years is prevented).
177	
178	**Data split / leakage notes:** This step is the leakage boundary. The split uses only `year` from the file names. Scaling happens inside the `Pipeline`, so `pipeline.fit(X_train, y_train)` learns the means and standard deviations from 2014–2016 only, and `pipeline.predict(X_test)` only transforms. No random splitters are used (guard 4).
179	
180	**How it will be tested** (`tests/test_step3_preprocessing.py`; log in `tests/step3_test_log.md`):
181	- *Synthetic:*
182	  - `assert_disjoint_years` raises on overlap and on an empty train or test set.
183	  - `split_by_year` returns only train years in train and only test years in test. No test-year row is in train (checked by `year` and by index). Row order within a year is kept, and the function is deterministic. A requested year with no rows raises.
184	  - `split_features_target` gives an `X` with no `label`, `year`, `source_file` or `apkname`, with dtype `float32`. `y` is 0/1, and `len(X) == len(y)`.
185	  - After `make_pipeline(LogisticRegression()).fit(X_train, y_train)`, the scaler's `mean_` and `scale_` equal the hand-computed training-only values, not the train + test values, even when the test frame has very different values.
186	  - Two pipelines from `make_pipeline` do not share a scaler object.
187	  - (Static) `src/` contains no `train_test_split` and no `shuffle=True`.
188	- *Real data (required if `input_data/` exists):* train is 54,000 × 1,848 with years {2014, 2015, 2016}. Test is 45,000 × 1,848 with years 2017–2021: 18,000, 18,000, 3,000, 3,000 and 3,000 rows. Each part is class-balanced.
189	
190	**Done when:** The split and its guards are in the code and logged. The scaler lives only inside the `Pipeline`. `docs/step3_preprocessing.md` is written, and the Step 3 tests pass.
191	
192	**Step 3 additions** (recorded by the builder while building Step 3; all additive, the signatures above are unchanged):
193	- **CLI option `--skip-drift`:** `python -m src.main --skip-drift` runs every step except the Step 2 drift analysis (about 1.5 min). Step 2 is for reporting only (guard 7) and nothing later depends on it, so this is a faster way to run Steps 3–7. It maps to a new keyword argument, `main(data_dir=None, results_dir=None, run_drift: bool = True)`, parsed by `parse_args(argv: list[str] | None = None) -> argparse.Namespace` in `src/main.py`. Plain `python -m src.main` still runs everything.
194	- **`run_preprocessing(df, results_dir, train_years=TRAIN_YEARS, test_years=TEST_YEARS) -> tuple[pd.DataFrame, pd.DataFrame]`** in `src/main.py` runs the split part of Step 3 (guard 1 check, `split_by_year`, logging, saving the summary) and returns `(train_df, test_df)` with the metadata columns kept, so later steps can score each test year separately. After the Step 3 review (comment 1) it no longer builds `X`/`y` only to log their shapes; `main` builds them **once** with `build_model_inputs` and keeps them for Step 4.
195	- **Helpers in `src/preprocessing.py`:** `format_years(years) -> str` (`"2014-2016"` for consecutive years, `"2014,2016"` otherwise, `"2017"` for one year; `ValueError` if empty; meant for reuse in Step 7's `train_years` column) and `summarize_split(train_df, test_df) -> pd.DataFrame`. Constants `MODEL_DTYPE = np.float32`, `SCALER_STEP = "scaler"`, `MODEL_STEP = "model"`.
196	- **`results/step3_split_summary.csv` columns:** `split` (`train`/`test`), `level` (`total`/`year`), `years`, `rows`, `benign`, `malware`, `n_features`. One `total` row per part, then one `year` row per year of that part.
197	- **Helpers added after the Step 3 review** (additive): `build_model_inputs(train_df, test_df) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]` returns `X_train, y_train, X_test, y_test` (calls `split_features_target` on each part, then `assert_same_columns`) (comment 1). `assert_same_columns(X_train, X_test) -> None` raises `ValueError` if the feature columns differ in names or order (comment 3).
198	- **Extra input checks:** `split_by_year` raises `ValueError` if `df` has no `year` column, if `df` has a non-unique index (comment 5), or if the two parts share an index label. `split_features_target` raises `ValueError` if `label` is missing, if there are no feature columns, if a feature column is not numeric (comment 2), or if `label` has values other than 0/1. Its metadata/`apkname` check is a double check of `get_feature_columns`, which already excludes those columns. All guard checks use explicit `ValueError`, not `assert`, so they also run under `python -O`.
199	
200	---
201	
202	## Step 4: Apply Machine Learning Classifiers
203	
204	**Goal:** Train at least two real scikit-learn classifiers on the training years (2014–2016). The assignment tasks are "Select Classifiers" and "Train Models".
205	
206	**Approach** (`src/models.py`):
207	- `get_classifiers(random_state: int = RANDOM_STATE, include_dummy: bool = False) -> dict[str, BaseEstimator]` (R8):
208	  - `"logistic_regression"`: `LogisticRegression(max_iter=1000, class_weight="balanced", random_state=random_state)`. This is a fast, linear and interpretable baseline that benefits from scaling.
209	  - `"random_forest"`: `RandomForestClassifier(n_estimators=100, class_weight="balanced", n_jobs=-1, random_state=random_state)`. It is non-linear and handles sparse count features well.
210	  - `class_weight="balanced"` is kept. It has no effect on the balanced data here, but it keeps the models correct if a Step 7 window becomes imbalanced (R18 rejected).
211	  - Optional extra, only if `include_dummy=True`: `"dummy"`: `DummyClassifier(strategy="most_frequent")` as a reference floor. It does **not** count as one of the two classifiers.
212	- `train_classifiers(classifiers: Mapping[str, BaseEstimator], X_train: pd.DataFrame, y_train: pd.Series) -> dict[str, Pipeline]`: for each classifier, `make_pipeline(clf).fit(X_train, y_train)`. It logs the training time.
213	- The hyperparameters are fixed (no tuning), so the test years cannot influence them. There is no validation year.
214	- `main` trains both models on 2014–2016 and keeps the fitted pipelines in memory for Steps 5–6 (no model files are saved).
215	
216	**Files created/changed:** `src/models.py` (new), `src/main.py`, `docs/step4_models.md` (the classifiers chosen, why, and their hyperparameters).
217	
218	**Data split / leakage notes:** `fit` is called only with the 2014–2016 rows. Each classifier has its own pipeline and scaler, and every random estimator uses `random_state=42`.
219	
220	**How it will be tested** (`tests/test_step4_models.py`; log in `tests/step4_test_log.md`):
221	- *Synthetic (small data over a few years with a learnable signal):*
222	  - `get_classifiers()` returns at least two non-Dummy classifiers. A `DummyClassifier` is present only when `include_dummy=True`. Every estimator that has `random_state` has it set to 42.
223	  - `train_classifiers` returns fitted `Pipeline`s whose first step is a `StandardScaler`.
224	  - Training twice gives identical predictions.
225	  - A spy on `fit` (or the scaler's `n_samples_seen_`) shows that only the training rows were used.
226	  - Both real models beat the most-frequent baseline on the learnable synthetic data.
227	- *Real data (required if `input_data/` exists; may be marked slow):* both pipelines fit on the 54,000 × 1,848 training set, and the scaler's `n_samples_seen_ == 54000`.
228	
229	**Done when:** Both classifiers train on 2014–2016 with a fixed seed. `docs/step4_models.md` is written, and the Step 4 tests pass.
230	
231	**Step 4 additions** (recorded by the builder while building Step 4; additive, the signatures above are unchanged):
232	- **`run_training(X_train, y_train, results_dir, train_years=TRAIN_YEARS) -> dict[str, Pipeline]`** in `src/main.py` runs Step 4: it calls `train_classifiers` once with all classifiers from `get_classifiers()`, and returns the fitted pipelines keyed by name. `main` re-checks guard 1 (`assert_disjoint_years`) before calling it, and keeps the pipelines in memory for Steps 5–6.
233	- **After the Step 4 review** (comments 1–3; no signature changed, CSV columns unchanged):
234	  - Comment 1: `run_training` logs a WARNING when Logistic Regression's `n_iter >= max_iter` (not converged) and an INFO line when it converged. No `converged` column was added, because the tests check the exact CSV column list.
235	  - Comment 2: `main` runs the guard-1 check on the `year` values actually present in `train_df` and `test_df` (not on the config constants) and passes the train years derived from `train_df` to `run_training`. `train_years` in `run_training` is only a label and must describe the rows in `X_train`.
236	  - Comment 3: `train_classifiers` times each fit once and attaches it to the pipeline as `FIT_SECONDS_ATTR = "fit_seconds_"` (new constant in `src/models.py`); `run_training` writes that value to `fit_seconds`, so the log and the CSV agree.
237	- **`results/step4_training_summary.csv`**, one row per classifier, with columns `classifier`, `estimator`, `train_years`, `n_rows`, `n_features`, `scaler_n_samples_seen`, `fit_seconds`, `n_iter`, `max_iter` (`n_iter`/`max_iter` only for Logistic Regression; empty otherwise).
238	- **Name constants in `src/models.py`:** `LOGISTIC_REGRESSION = "logistic_regression"`, `RANDOM_FOREST = "random_forest"`, `DUMMY = "dummy"`.
239	- **Input checks:** `train_classifiers` raises `ValueError` if `classifiers` is empty or if `X_train` and `y_train` have different lengths.
240	
241	---
242	
243	## Step 5: Evaluate Classifier Performance
244	
245	**Goal:** Evaluate each classifier on the test data, with **accuracy as the primary metric**, plus precision, recall and F1 for malware = 1. The assignment tasks are "Accuracy Comparison" and "Additional Metrics".
246	
247	**Approach:**
248	- `src/metrics.py` (no project imports, P2):
249	  - `compute_metrics(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, float]`: `accuracy`, `precision`, `recall`, `f1`, with `pos_label=1` and `zero_division=0` (R5).
250	  - `confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]`: `tn`, `fp`, `fn`, `tp`, with `labels=[0, 1]`.
251	- `src/evaluation.py`:
252	  - `evaluate_overall(models: Mapping[str, Pipeline], X_test: pd.DataFrame, y_test: pd.Series) -> pd.DataFrame`: one row per classifier, with the columns `classifier`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`. It calls only `predict`.
253	  - `save_table(df: pd.DataFrame, path: Path) -> None`: writes a CSV and creates the parent folder.
254	- `main` evaluates both models on all of 2017–2021 together and saves `results/step5_overall_metrics.csv`. It also logs the training-set accuracy for reference.
255	- The overall pooled score is weighted toward 2017–2018 (18,000 rows each, vs. 3,000 for 2019–2021). The report notes this and points to Step 6 for the per-year view.
256	
257	**Files created/changed:** `src/metrics.py` (new), `src/evaluation.py` (new), `src/main.py`, `docs/step5_evaluation.md` (a table of accuracy, precision, recall and F1 for each classifier).
258	
259	**Data split / leakage notes:** The test rows go only through `predict` on pipelines that are already fitted. Test results never change the models, features or hyperparameters.
260	
261	**How it will be tested** (`tests/test_step5_evaluation.py`; log in `tests/step5_test_log.md`):
262	- *Synthetic:*
263	  - `compute_metrics([1,0,1,1,0], [1,0,0,1,1])` gives accuracy 0.6, precision 2/3, recall 2/3 and F1 2/3. It matches the `sklearn.metrics` functions with `pos_label=1`.
264	  - Malware (1) is the positive class: swapping the labels changes precision and recall as expected.
265	  - All-wrong predictions do not crash (`zero_division=0`).
266	  - `confusion_counts` is correct.
267	  - `evaluate_overall` does not fit: a pipeline whose `fit` is mocked to raise still evaluates. It has one row per classifier with all the metric columns.
268	  - (Static) `metrics.py` imports nothing from `src`.
269	- *Real data (required if `input_data/` exists; may read `results/step5_overall_metrics.csv` after `python -m src.main`):* `n_rows == 45000` for each classifier, there are at least two classifiers, every metric is in [0, 1], and accuracy is above 0.5.
270	
271	**Done when:** `results/step5_overall_metrics.csv` and the table in `docs/step5_evaluation.md` come from a real run, and the Step 5 tests pass.
272	
273	**Step 5 additions** (recorded by the builder while building Step 5; additive, the signatures above are unchanged):
274	- **`run_evaluation(models, X_train, y_train, X_test, y_test, results_dir) -> pd.DataFrame`** in `src/main.py` runs Step 5: it logs each pipeline's training-set accuracy (reference only, not saved), calls `evaluate_overall` on the pooled test rows, saves the table with `save_table` and returns it. It reuses the `X_test`/`y_test` that `main` built once in Step 3.
275	- **`results/step5_overall_metrics.csv`**, one row per classifier, with exactly the `evaluate_overall` columns in this order: `classifier`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`.
276	- **Name constants:** `src/metrics.py` has `POSITIVE_LABEL = 1`, `LABELS = (0, 1)`, `METRIC_NAMES = ("accuracy", "precision", "recall", "f1")` and `CONFUSION_NAMES = ("tn", "fp", "fn", "tp")` (its own copy of the positive label, so it keeps no project imports, P2). `src/evaluation.py` has `OVERALL_COLUMNS`, the column order above.
277	- **Input checks:** `compute_metrics` and `confusion_counts` raise `ValueError` if `y_true` is empty or `y_true` and `y_pred` differ in length. `evaluate_overall` raises `ValueError` if `models` is empty or `X_test` and `y_test` differ in length.
278	
279	---
280	
281	## Step 6: Test Data Prediction
282	
283	**Goal:** Predict on the test data with each classifier and break the results down **by year** (2017, 2018, 2019, 2020 and 2021 separately) to show how performance changes as the data drifts. The assignment tasks are "Test Each Classifier" and "Analyze Performance on Drifted Data".
284	
285	**Approach** (`src/evaluation.py`):
286	- `evaluate_per_year(models: Mapping[str, Pipeline], test_df: pd.DataFrame) -> pd.DataFrame`: for each classifier and each year in `test_df`, it runs `split_features_target` and `predict`, then `compute_metrics`. It returns a long table with the columns `classifier`, `year`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`.
287	- `accuracy_by_year_table(per_year: pd.DataFrame) -> pd.DataFrame`: a wide table (rows = years, columns = classifiers, values = accuracy). It is used in the report and in Step 7.
288	- `main` saves `results/step6_per_year_metrics.csv` and `results/step6_accuracy_by_year.csv`. The report relates the per-year drop to the Step 2 drift matrix (as a description only, with no feedback into the models).
289	
290	**Files created/changed:** `src/evaluation.py`, `src/main.py`, `docs/step6_test_results.md` (per-year results for each classifier and how performance changes as the data drifts).
291	
292	**Data split / leakage notes:** These are the same frozen models as in Step 5, trained on 2014–2016. Each test year is scored separately with `predict` only. No year in 2017–2021 is used to fit anything.
293	
294	**How it will be tested** (`tests/test_step6_per_year.py`; log in `tests/step6_test_log.md`):
295	- *Synthetic:*
296	  - `evaluate_per_year` returns one row per (classifier, year), and the years equal the years in `test_df`. Each row's metrics equal `compute_metrics` on that year's rows alone.
297	  - It does not call `fit`.
298	  - A frame that includes a training year produces a row for that year (so `main` must pass only test years). Then check that `main`'s output years are exactly `TEST_YEARS`.
299	  - `accuracy_by_year_table` has the expected shape.
300	- *Real data (required if `input_data/` exists; may read `results/step6_per_year_metrics.csv`):* the years are exactly 2017–2021 for every classifier, with `n_rows` of 18,000, 18,000, 3,000, 3,000 and 3,000. The sum over years equals the Step 5 `n_rows` (45,000). The row-weighted mean of per-year accuracy equals the Step 5 overall accuracy (within 1e-9).
301	
302	**Done when:** The per-year tables come from a real run, `docs/step6_test_results.md` describes the trend over the years, and the Step 6 tests pass.
303	
304	**Step 6 additions** (recorded by the builder while building Step 6; additive, the signatures above are unchanged):
305	- **Figure (student request):** the assignment's submission asks for "tables or figures ... including performance across years", so Step 6 also saves **`results/step6_accuracy_by_year.png`**: accuracy per test year, one line per classifier, with a dashed 0.5 reference line (the score of always predicting one class on these balanced years). It is drawn by `plot_accuracy_by_year(table: pd.DataFrame, path: Path, title: str) -> None` in `src/evaluation.py` from the `accuracy_by_year_table` output, with an explicit `Figure` and the Agg canvas like Step 2's heatmap, so the global matplotlib backend is not changed. Lines differ in color and marker; at most 4 classifiers (`ValueError` otherwise).
306	- **`run_per_year_evaluation(models, test_df, results_dir, overall=None) -> pd.DataFrame`** in `src/main.py` runs Step 6 on the Step 3 `test_df` (2017–2021 only). It checks that the scored years are disjoint from `TRAIN_YEARS` (guard 1), calls `evaluate_per_year` and `accuracy_by_year_table`, and saves `step6_per_year_metrics.csv`, `step6_accuracy_by_year.csv` (columns `year`, then one per classifier) and the PNG. Given the Step 5 table (`overall`), it raises `ValueError` unless, per classifier, the per-year `n_rows`/`tn`/`fp`/`fn`/`tp` sum to the pooled values and the row-weighted mean of the per-year accuracies equals the pooled accuracy (within 1e-9).
307	- **`PER_YEAR_COLUMNS`** in `src/evaluation.py` is the column order of the long table: `classifier`, `year`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`. Rows are in `models` order, then by year ascending. `accuracy_by_year_table` returns index `year` (ascending) and the classifiers as columns in input order.
308	- **Input checks:** `evaluate_per_year` raises `ValueError` if `models` is empty or `test_df` is empty or has no `year` column; `accuracy_by_year_table` raises `ValueError` on a missing column or a duplicate (classifier, year) row.
309	- **Import:** `evaluation` now imports `split_features_target` from `preprocessing` (as the approach above requires) and `YEAR_COLUMN` from `config`. This adds the edge `preprocessing` ← `evaluation`; there is still no cycle.
310	- **Changes after the Step 6 review** (comments 1–4, accepted in `reviews/step6_review.md`):
311	  - **Signature change (comment 1):** `run_per_year_evaluation(models, test_df, results_dir, overall=None, train_years=config.TRAIN_YEARS) -> pd.DataFrame`. `train_years` are the years the pipelines were actually trained on; `main` passes `data_train_years` (the years present in `train_df`, as in Step 4). They are used for the leakage guard and the figure title instead of `config.TRAIN_YEARS`. The default keeps older callers (and the existing tests) working.
312	  - **Temporal guard (comment 2):** new `assert_train_before_test(train_years: Sequence[int], test_years: Sequence[int]) -> None` in `src/preprocessing.py` raises `ValueError` if either set is empty or `max(train_years) >= min(test_years)`. `run_per_year_evaluation` calls it after `assert_disjoint_years`, so every training year must come before every scored year.
313	  - **Classifier check (comment 3):** the Step 5 cross-check raises `ValueError` if the per-year table and the Step 5 table do not list the same set of classifiers.
314	  - **Figure (comment 4):** in `plot_accuracy_by_year` the reference-line text is at the left end; only one classifier per edge year (the first with the highest accuracy) is labelled above its point, the others beside it (left of the first year, right of the last), so labels never sit on the 0.5 line and ties do not overlap; the lower y-limit is `min(0.45, lowest accuracy − 0.03)`. Output CSV columns are unchanged.
315	
316	---
317	
318	## Step 7: Sustainable ML Approach
319	
320	**Goal:** Compare a **static** model (trained once on 2014–2016 and never updated) with a **periodically retrained** model, and optionally an **incremental** one, on each year from 2017 to 2021. The assignment tasks are "Periodic Retraining" and "Adaptive Algorithms" (incremental training).
321	
322	**Approach** (`src/sustainable.py`):
323	- `assert_trained_before(train_years: Iterable[int], eval_year: int) -> None`: raises `ValueError` if `train_years` is empty or if `max(train_years) >= eval_year` (guard 8, R4).
324	- `static_evaluation(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], train_years: Sequence[int], eval_years: Sequence[int]) -> pd.DataFrame`: fits each pipeline once on `train_years`, then for each `Y` in `eval_years` calls `assert_trained_before` and evaluates on `Y`.
325	- `periodic_retraining(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], eval_years: Sequence[int], first_train_year: int = 2014, window: int | None = None) -> pd.DataFrame`: for each `Y`, `train_years` are all years from `first_train_year` to `Y − 1` (an **expanding** window), or only the last `window` years before `Y` (a **sliding** window). It calls `assert_trained_before(train_years, Y)`, fits a **new** `make_pipeline(clf)` (a new scaler and model) on those years, and evaluates on `Y`. For `Y = 2017` the expanding window equals the static model.
326	- Optional `incremental_learning(df: pd.DataFrame, initial_train_years: Sequence[int], eval_years: Sequence[int], random_state: int = RANDOM_STATE) -> pd.DataFrame`: uses `StandardScaler.partial_fit` and `SGDClassifier(loss="log_loss", random_state=random_state).partial_fit(classes=[0, 1])` on the initial years. Then for each `Y` it **first** calls `assert_trained_before(seen_years, Y)` and evaluates on `Y`, and **only then** calls `partial_fit` on `Y`. Because each file is a block of one class, the rows of each training year are permuted **within that year** with `np.random.default_rng(random_state)` before `partial_fit`. This never mixes years. `class_weight` is not used here, because `partial_fit` does not support `"balanced"`. A static `SGDClassifier` (fitted only on the initial years) is the matching never-updated baseline.
327	- Every function returns rows with the columns `approach` (`static`, `retrain_expanding`, `retrain_window3`, `incremental`), `classifier`, `eval_year`, `train_years` (as a string, e.g. `"2014-2018"`), `n_train_rows`, `n_eval_rows`, `accuracy`, `precision`, `recall`, `f1`.
328	- `compare_approaches(results: pd.DataFrame) -> pd.DataFrame`: a wide accuracy table (year × approach/classifier), plus the mean accuracy over 2017–2021 per approach.
329	- `main` runs static, expanding retraining and sliding (`window=3`) retraining for both classifiers, and optionally incremental learning. It saves `results/step7_sustainable_results.csv` and `results/step7_comparison.csv`.
330	
331	**Files created/changed:** `src/sustainable.py` (new), `src/main.py`, `docs/step7_sustainable_approach.md` (the approaches tried, the per-year results compared with the static model, and conclusions for the one-page report).
332	
333	**Data split / leakage notes:** A model evaluated on year `Y` has only been trained, scaled or `partial_fit` on years `< Y`. This is asserted in code before every evaluation. Each retrained model gets a new scaler fitted on its own training years. The incremental learner evaluates `Y` **before** it updates on `Y`. The within-year permutation for SGD only touches rows that are already allowed for training.
334	
335	**How it will be tested** (`tests/test_step7_sustainable.py`; log in `tests/step7_test_log.md`):
336	- *Synthetic (a few years, small data):*
337	  - `assert_trained_before` raises for `([2016, 2017], 2017)`, for `([2018], 2017)` and for `([], 2017)`, and passes for `([2014, 2015, 2016], 2017)`.
338	  - For every output row of every approach, every year in `train_years` is less than `eval_year`.
339	  - Expanding window: for eval year Y the training years are `first_train_year … Y−1`. With `window=3` there are exactly 3 years, ending at Y−1.
340	  - A spy on `fit`/`partial_fit` records the years of the rows passed in, and no rows of year Y are seen before Y is predicted.
341	  - The static approach fits exactly once per classifier.
342	  - Each retraining uses a new scaler: its `mean_` equals the mean over that window's years only.
343	  - The incremental learner's prediction for Y is the same whether or not Y's rows are present in the data after Y.
344	  - Results are reproducible with `RANDOM_STATE`.
345	- *Real data (required if `input_data/` exists; may read `results/step7_sustainable_results.csv`):*
346	  - Eval years are 2017–2021 for each approach.
347	  - The expanding window's `n_train_rows` are 54,000 (2017), 72,000 (2018), 90,000 (2019), 93,000 (2020) and 96,000 (2021).
348	  - The static `n_train_rows` are always 54,000.
349	  - `n_eval_rows` are 18,000, 18,000, 3,000, 3,000 and 3,000.
350	  - The static accuracies equal the Step 6 per-year accuracies.
351	
352	**Done when:** The comparison tables come from a real run, `docs/step7_sustainable_approach.md` compares the static and updated models per year and gives conclusions, and the Step 7 tests pass.
353	
354	**Step 7 decisions** (recorded by the builder before building Step 7, at the student's request; the signatures above are unchanged, only keyword arguments are added):
355	- **Incremental learning is no longer optional.** `main` runs all of: static, expanding-window retraining and sliding 3-year-window retraining for **both** classifiers, **and** `incremental_learning` (SGD `partial_fit`) together with its static SGD baseline. In the output the baseline rows have `approach="static"`, `classifier="sgd"`; the updated rows have `approach="incremental"`, `classifier="sgd"`. Open question 2 below is closed by this.
356	- **Incremental details:** the scaler is `partial_fit` on every initial year first, then the SGD model is `partial_fit` on each initial year in order (rows permuted within the year). The static SGD baseline is a copy of that state. For each eval year `Y` (ascending) both are scored on `Y` first; only then are the scaler and the incremental model `partial_fit` on `Y`. The learner is updated only on the eval years it has scored, so `eval_years` should be consecutive and start right after the initial years.
357	- **Runtime:** every function takes an optional `timings: list[dict] | None = None`; each fit (or `partial_fit` update) appends `approach`, `classifier`, `eval_year`, `train_years`, `n_train_rows`, `fit_seconds`. The result columns stay exactly as listed above. `main` saves the per-approach totals to `results/step7_runtime.csv` (`approach`, `classifier`, `n_fits`, `rows_fitted`, `fit_seconds`) and logs them.
358	- **Extra outputs:** `results/step7_gain_vs_static.csv` from `accuracy_gain_vs_static(results) -> pd.DataFrame` (columns `approach`, `classifier`, `eval_year`, `accuracy`, `static_accuracy`, `gain`; the never-updated model of the same classifier is the reference), and the figure **`results/step7_accuracy_by_year.png`** (accuracy per eval year; one panel per classifier, one line per approach, colors fixed per approach, dashed 0.5 line), drawn by `plot_sustainable_accuracy(results, path, title) -> None` in `src/sustainable.py` with an explicit `Figure` and the Agg canvas like Steps 2 and 6, so the global matplotlib backend is not changed.
359	- **`compare_approaches`** returns index `eval_year` (2017-2021, then a final row `"mean"` = the unweighted mean over the eval years) and one column per `"<approach>/<classifier>"`, in approach order (`static`, `retrain_expanding`, `retrain_window3`, `incremental`), then classifier order.
360	- **`run_sustainable(df, results_dir, step6_per_year=None) -> pd.DataFrame`** in `src/main.py` runs Step 7 and saves the outputs. Given the Step 6 long table it raises `ValueError` unless the static accuracy of each Step 6 classifier equals the Step 6 accuracy for every year (within 1e-9).
361	
362	---
363	
364	## Workflow: build → review → test → decide → fix (R9, R10, R19)
365	
366	Each of Steps 1–7 gets **its own cycle** and its own required files: `docs/stepN_*.md`, `reviews/stepN_review.md` and `tests/stepN_test_log.md`.
367	
368	1. **Build:** a fresh builder session implements step N and writes `docs/stepN_*.md` from a real run. Commit `[builder] ...`.
369	2. **Review:** `git diff <commit before step N> HEAD -- src/ > reviews/stepN.diff`. A fresh reviewer session (seeing only `AGENTS.md`, `PLAN.md` and the diff) writes `reviews/stepN_review.md`. Commit `[reviewer] Step N review`.
370	3. **Test:** a fresh tester session (seeing only `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` and the `src/` signatures) writes `tests/test_stepN_<topic>.py`, runs it, and writes `tests/stepN_test_log.md`. Commit `[tester] ...`.
371	4. **Decide:** the lead records every review finding and every failing test as Accepted or Rejected, with a reason, in the decision log at the end of `reviews/stepN_review.md`. Commit `[lead] Step N decision log`.
372	5. **Fix:** a builder session gets only the accepted items and fixes them. It never edits `tests/`. Commit `[builder] Fix step N review/test findings`.
373	6. **Re-test:** the tester re-runs the tests and **appends** the new run to `tests/stepN_test_log.md`, keeping the failed runs.
374	
375	- **Commits** start with `[builder]`, `[reviewer]`, `[tester]` or `[lead]`. History is never squashed or rewritten.
376	- **Step 0:** the original `PLAN.md` (v1) and this revised `PLAN.md` (v2) are both committed, separately, **before** Step 1 starts.
377	- **Transcripts:** every agent session is exported to `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`, unedited except for removing secrets or personal information.
378	- If a signature has to change while building, the builder says so in its report, and the lead updates this plan before the tester session.
379	
380	## Open questions
381	
382	None block Step 1. The facts that were open in v1 (data location, file names, labels, years, shapes, metric, Python version, entry point) are now answered by `AGENTS.md` and `ASSIGNMENT.md` (R11). Two choices are left to the evidence from real runs and will be recorded in the step reports:
383	1. **Runtime (Steps 2 and 7):** if the full KS runs or the Random Forest retraining on up to 96,000 rows are too slow, use the `max_rows_per_year` subsample (Step 2) or fewer trees (Step 7), and say so in the report.
384	2. **Incremental learning (Step 7):** originally optional; now required (student decision, see "Step 7 decisions").
385	
````

### Tool result (2026-11-01T20:58:47.709Z)

```
<persisted-output>
Output too large (35.4KB). Full output saved to: C:\Users\micha\.claude\projects\C--Users-micha-IT348-Project2\a1b33e50-ca43-480f-a22c-2aab4d3f6138\tool-results\by648pofl.txt

Preview (first 2KB):
     1	diff --git a/src/main.py b/src/main.py
     2	index c563e9f..9148ad2 100644
     3	--- a/src/main.py
     4	+++ b/src/main.py
     5	@@ -2,8 +2,9 @@
     6	 
     7	 Runs the project steps in order. So far Step 1 (Prepare the Data),
     8	 Step 2 (Handle Data Drift), Step 3 (Preprocess Data), Step 4 (Apply
     9	-Machine Learning Classifiers), Step 5 (Evaluate Classifier Performance)
    10	-and Step 6 (Test Data Prediction) are implemented.
    11	+Machine Learning Classifiers), Step 5 (Evaluate Classifier Performance),
    12	+Step 6 (Test Data Prediction) and Step 7 (Sustainable ML Approach) are
    13	+implemented.
    14	 
    15	 Usage::
    16	 
    17	@@ -57,6 +58,17 @@ from src.preprocessing import (
    18	     split_by_year,
    19	     summarize_split,
    20	 )
    21	+from src.sustainable import (
    22	+    RETRAIN_EXPANDING,
    23	+    STATIC,
    24	+    accuracy_gain_vs_static,
    25	+    compare_approaches,
    26	+    incremental_learning,
    27	+    periodic_retraining,
    28	+    plot_sustainable_accuracy,
    29	+    static_evaluation,
    30	+    summarize_timings,
    31	+)
    32	 
    33	 logger = logging.getLogger(__name__)
    34	 
    35	@@ -156,11 +168,20 @@ def main(
    36	     # The guard and the figure title use the years actually present in the
    37	     # training rows (data_train_years), not the config constant (Step 6
    38	     # review comment 1).
    39	-    run_per_year_evaluation(
    40	+    per_year = run_per_year_evaluation(
    41	         models, test_df, results_dir, overall=overall,
    42	         train_years=data_train_years,
    43	     )
    44	 
    45	+    # --- Step 7: Sustainable ML Approach -------------------------------------
    46	+    # Compare the never-updated models with periodic retraining (expanding
    47	+    # and 3-year sliding window) and an incremental SGD learner, on each year
...
</persisted-output>
```

### Tool call: Read (2026-11-01T20:58:49.694Z)

```
{
  "file_path": "C:\\Users\\micha\\.claude\\projects\\C--Users-micha-IT348-Project2\\a1b33e50-ca43-480f-a22c-2aab4d3f6138\\tool-results\\by648pofl.txt"
}
```

### Tool result (2026-11-01T20:58:49.916Z)

```
1	     1	diff --git a/src/main.py b/src/main.py
2	     2	index c563e9f..9148ad2 100644
3	     3	--- a/src/main.py
4	     4	+++ b/src/main.py
5	     5	@@ -2,8 +2,9 @@
6	     6	 
7	     7	 Runs the project steps in order. So far Step 1 (Prepare the Data),
8	     8	 Step 2 (Handle Data Drift), Step 3 (Preprocess Data), Step 4 (Apply
9	     9	-Machine Learning Classifiers), Step 5 (Evaluate Classifier Performance)
10	    10	-and Step 6 (Test Data Prediction) are implemented.
11	    11	+Machine Learning Classifiers), Step 5 (Evaluate Classifier Performance),
12	    12	+Step 6 (Test Data Prediction) and Step 7 (Sustainable ML Approach) are
13	    13	+implemented.
14	    14	 
15	    15	 Usage::
16	    16	 
17	    17	@@ -57,6 +58,17 @@ from src.preprocessing import (
18	    18	     split_by_year,
19	    19	     summarize_split,
20	    20	 )
21	    21	+from src.sustainable import (
22	    22	+    RETRAIN_EXPANDING,
23	    23	+    STATIC,
24	    24	+    accuracy_gain_vs_static,
25	    25	+    compare_approaches,
26	    26	+    incremental_learning,
27	    27	+    periodic_retraining,
28	    28	+    plot_sustainable_accuracy,
29	    29	+    static_evaluation,
30	    30	+    summarize_timings,
31	    31	+)
32	    32	 
33	    33	 logger = logging.getLogger(__name__)
34	    34	 
35	    35	@@ -156,11 +168,20 @@ def main(
36	    36	     # The guard and the figure title use the years actually present in the
37	    37	     # training rows (data_train_years), not the config constant (Step 6
38	    38	     # review comment 1).
39	    39	-    run_per_year_evaluation(
40	    40	+    per_year = run_per_year_evaluation(
41	    41	         models, test_df, results_dir, overall=overall,
42	    42	         train_years=data_train_years,
43	    43	     )
44	    44	 
45	    45	+    # --- Step 7: Sustainable ML Approach -------------------------------------
46	    46	+    # Compare the never-updated models with periodic retraining (expanding
47	    47	+    # and 3-year sliding window) and an incremental SGD learner, on each year
48	    48	+    # 2017-2021. Every model scored on year Y has only seen years < Y. The
49	    49	+    # Step 3-6 matrices and pipelines are no longer needed; free them first,
50	    50	+    # because Step 7 builds its own per-year inputs from df.
51	    51	+    del X_train, y_train, X_test, y_test, models, train_df, test_df
52	    52	+    run_sustainable(df, results_dir, step6_per_year=per_year)
53	    53	+
54	    54	 
55	    55	 # Rows per year for the year x year matrix. 3,000 is the size of the smallest
56	    56	 # years (2019-2021), so every pair is compared at the same sample size and the
57	    57	@@ -510,6 +531,109 @@ def _check_per_year_against_overall(per_year: pd.DataFrame, overall: pd.DataFram
58	    58	     logger.info("Step 6: per-year results add up to the Step 5 pooled results")
59	    59	 
60	    60	 
61	    61	+# Sliding-window size for periodic retraining (approach retrain_window3).
62	    62	+RETRAIN_WINDOW = 3
63	    63	+
64	    64	+
65	    65	+def run_sustainable(
66	    66	+    df: pd.DataFrame,
67	    67	+    results_dir: Path,
68	    68	+    step6_per_year: pd.DataFrame | None = None,
69	    69	+    train_years: Sequence[int] = config.TRAIN_YEARS,
70	    70	+    eval_years: Sequence[int] = config.TEST_YEARS,
71	    71	+) -> pd.DataFrame:
72	    72	+    """Step 7: never-updated vs. retrained vs. incremental models, per eval year.
73	    73	+
74	    74	+    Runs, for both classifiers from ``get_classifiers``: ``static_evaluation``
75	    75	+    (fit once on ``train_years``), ``periodic_retraining`` with an expanding
76	    76	+    window and with a ``RETRAIN_WINDOW``-year sliding window; and
77	    77	+    ``incremental_learning`` (SGD ``partial_fit`` plus its frozen SGD
78	    78	+    baseline). Writes ``step7_sustainable_results.csv`` (long),
79	    79	+    ``step7_comparison.csv`` (accuracy, eval year x approach/classifier, plus
80	    80	+    the mean), ``step7_gain_vs_static.csv``, ``step7_runtime.csv`` and
81	    81	+    ``step7_accuracy_by_year.png`` to ``results_dir`` and returns the long
82	    82	+    table.
83	    83	+
84	    84	+    If ``step6_per_year`` is given, the static accuracy of every Step 6
85	    85	+    classifier must equal its Step 6 accuracy in every year (within 1e-9),
86	    86	+    otherwise ``ValueError``: both steps fit the same pipeline on the same
87	    87	+    rows, so a difference would mean they did not.
88	    88	+    """
89	    89	+    train_years = tuple(sorted(int(y) for y in train_years))
90	    90	+    eval_years = tuple(sorted(int(y) for y in eval_years))
91	    91	+    # Guards 1 and 8 up front; each approach also checks guard 8 before
92	    92	+    # every single evaluation.
93	    93	+    assert_disjoint_years(train_years, eval_years)
94	    94	+    assert_train_before_test(train_years, eval_years)
95	    95	+    classifiers = get_classifiers()
96	    96	+    timings: list[dict] = []
97	    97	+
98	    98	+    # Each approach is timed as a whole (fits + predictions), and every fit
99	    99	+    # is also recorded in ``timings`` for the per-approach cost table.
100	   100	+    parts = []
101	   101	+    runs = (
102	   102	+        (STATIC, lambda: static_evaluation(
103	   103	+            df, classifiers, train_years, eval_years, timings=timings)),
104	   104	+        (RETRAIN_EXPANDING, lambda: periodic_retraining(
105	   105	+            df, classifiers, eval_years, first_train_year=train_years[0],
106	   106	+            timings=timings)),
107	   107	+        (f"retrain_window{RETRAIN_WINDOW}", lambda: periodic_retraining(
108	   108	+            df, classifiers, eval_years, first_train_year=train_years[0],
109	   109	+            window=RETRAIN_WINDOW, timings=timings)),
110	   110	+        ("incremental (+ static sgd)", lambda: incremental_learning(
111	   111	+            df, train_years, eval_years, random_state=config.RANDOM_STATE,
112	   112	+            timings=timings)),
113	   113	+    )
114	   114	+    for label, run in runs:
115	   115	+        start = time.perf_counter()
116	   116	+        parts.append(run())
117	   117	+        logger.info("Step 7: %s done in %.1f s (wall clock, fits + predictions)",
118	   118	+                    label, time.perf_counter() - start)
119	   119	+    results = pd.concat(parts, ignore_index=True)
120	   120	+    logger.info("Step 7 results:\n%s", results.round(4).to_string(index=False))
121	   121	+
122	   122	+    if step6_per_year is not None:
123	   123	+        _check_static_against_step6(results, step6_per_year)
124	   124	+
125	   125	+    # Wide accuracy table, gain over the never-updated model, and fit cost.
126	   126	+    comparison = compare_approaches(results)
127	   127	+    gain = accuracy_gain_vs_static(results)
128	   128	+    runtime = summarize_timings(timings)
129	   129	+    logger.info("Step 7 accuracy by eval year:\n%s", comparison.round(4).to_string())
130	   130	+    logger.info("Step 7 accuracy gain vs. static:\n%s",
131	   131	+                gain.round(4).to_string(index=False))
132	   132	+    logger.info("Step 7 fit cost per approach:\n%s",
133	   133	+                runtime.round(2).to_string(index=False))
134	   134	+
135	   135	+    save_table(results, results_dir / "step7_sustainable_results.csv")
136	   136	+    save_table(comparison.reset_index(), results_dir / "step7_comparison.csv")
137	   137	+    save_table(gain, results_dir / "step7_gain_vs_static.csv")
138	   138	+    save_table(runtime, results_dir / "step7_runtime.csv")
139	   139	+    plot_sustainable_accuracy(
140	   140	+        results,
141	   141	+        results_dir / "step7_accuracy_by_year.png",
142	   142	+        f"Accuracy per eval year: never updated (static, trained on "
143	   143	+        f"{format_years(train_years)}) vs. retrained vs. incremental",
144	   144	+    )
145	   145	+    return results
146	   146	+
147	   147	+
148	   148	+def _check_static_against_step6(results: pd.DataFrame, per_year: pd.DataFrame) -> None:
149	   149	+    """Raise ``ValueError`` if a static Step 7 accuracy differs from Step 6."""
150	   150	+    static = results[results["approach"] == STATIC].set_index(["classifier", "eval_year"])
151	   151	+    for _, row in per_year.iterrows():
152	   152	+        key = (row["classifier"], int(row["year"]))
153	   153	+        if key not in static.index:
154	   154	+            raise ValueError(f"Step 7 has no static row for {key}")
155	   155	+        step7 = float(static.loc[key, "accuracy"])
156	   156	+        if abs(step7 - float(row["accuracy"])) > _POOLED_ACCURACY_TOLERANCE:
157	   157	+            raise ValueError(
158	   158	+                f"Step 7 static accuracy {step7:.10f} for {key} != Step 6 "
159	   159	+                f"accuracy {float(row['accuracy']):.10f}"
160	   160	+            )
161	   161	+    logger.info("Step 7: static accuracies equal the Step 6 per-year accuracies")
162	   162	+
163	   163	+
164	   164	 def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
165	   165	     """Parse the command-line options of ``python -m src.main``."""
166	   166	     parser = argparse.ArgumentParser(
167	   167	diff --git a/src/sustainable.py b/src/sustainable.py
168	   168	new file mode 100644
169	   169	index 0000000..146768b
170	   170	--- /dev/null
171	   171	+++ b/src/sustainable.py
172	   172	@@ -0,0 +1,552 @@
173	   173	+"""Step 7: Sustainable ML Approach.
174	   174	+
175	   175	+Compares a model that is never updated with models that keep learning as
176	   176	+new years of data arrive:
177	   177	+
178	   178	+- ``static``: trained once on the initial years (2014-2016), never updated
179	   179	+  (the Step 6 baseline).
180	   180	+- ``retrain_expanding``: before each eval year ``Y``, a new pipeline (new
181	   181	+  scaler + new model) is fitted on every year from ``first_train_year`` to
182	   182	+  ``Y - 1`` (periodic retraining, expanding window).
183	   183	+- ``retrain_window3``: the same, but only on the last 3 years before ``Y``
184	   184	+  (periodic retraining, sliding window).
185	   185	+- ``incremental``: an ``SGDClassifier`` (log loss) and a ``StandardScaler``
186	   186	+  updated with ``partial_fit`` after each year has been scored (adaptive /
187	   187	+  incremental learning). Its never-updated twin is reported as ``static``
188	   188	+  with ``classifier="sgd"``.
189	   189	+
190	   190	+Leakage guard 8 (PLAN.md): a model scored on year ``Y`` has only been fitted,
191	   191	+scaled or ``partial_fit`` on years ``< Y``. ``assert_trained_before`` runs
192	   192	+before every evaluation.
193	   193	+"""
194	   194	+
195	   195	+from __future__ import annotations
196	   196	+
197	   197	+import copy
198	   198	+import logging
199	   199	+import time
200	   200	+from collections.abc import Iterable, Mapping, Sequence
201	   201	+from pathlib import Path
202	   202	+
203	   203	+import numpy as np
204	   204	+import pandas as pd
205	   205	+from sklearn.base import BaseEstimator
206	   206	+from sklearn.linear_model import SGDClassifier
207	   207	+from sklearn.preprocessing import StandardScaler
208	   208	+
209	   209	+from src.config import LABEL_MAP, RANDOM_STATE, YEAR_COLUMN
210	   210	+from src.metrics import METRIC_NAMES, compute_metrics
211	   211	+from src.preprocessing import format_years, make_pipeline, split_features_target
212	   212	+
213	   213	+logger = logging.getLogger(__name__)
214	   214	+
215	   215	+# Approach names (the ``approach`` column), in report order.
216	   216	+STATIC = "static"
217	   217	+RETRAIN_EXPANDING = "retrain_expanding"
218	   218	+RETRAIN_WINDOW3 = "retrain_window3"
219	   219	+INCREMENTAL = "incremental"
220	   220	+APPROACH_ORDER = (STATIC, RETRAIN_EXPANDING, RETRAIN_WINDOW3, INCREMENTAL)
221	   221	+
222	   222	+# Classifier name of the incremental learner (and of its static baseline).
223	   223	+SGD = "sgd"
224	   224	+
225	   225	+# Column order of every Step 7 result table.
226	   226	+RESULT_COLUMNS = (
227	   227	+    "approach", "classifier", "eval_year", "train_years",
228	   228	+    "n_train_rows", "n_eval_rows", *METRIC_NAMES,
229	   229	+)
230	   230	+
231	   231	+# Column order of the per-fit runtime records (the optional ``timings`` list).
232	   232	+TIMING_COLUMNS = (
233	   233	+    "approach", "classifier", "eval_year", "train_years", "n_train_rows", "fit_seconds",
234	   234	+)
235	   235	+
236	   236	+
237	   237	+def assert_trained_before(train_years: Iterable[int], eval_year: int) -> None:
238	   238	+    """Check that a model scored on ``eval_year`` saw only earlier years.
239	   239	+
240	   240	+    Leakage guard 8 (R4).
241	   241	+
242	   242	+    Raises:
243	   243	+        ValueError: if ``train_years`` is empty or
244	   244	+            ``max(train_years) >= eval_year``.
245	   245	+    """
246	   246	+    years = {int(y) for y in train_years}
247	   247	+    if not years:
248	   248	+        raise ValueError("train_years must not be empty")
249	   249	+    if max(years) >= int(eval_year):
250	   250	+        raise ValueError(
251	   251	+            f"Model trained on year {max(years)} cannot be evaluated on "
252	   252	+            f"{int(eval_year)}: only years before the eval year are allowed"
253	   253	+        )
254	   254	+
255	   255	+
256	   256	+# --- Helpers -----------------------------------------------------------------
257	   257	+
258	   258	+def _year_inputs(df: pd.DataFrame, years: Iterable[int]) -> dict[int, tuple[pd.DataFrame, pd.Series]]:
259	   259	+    """Build ``X, y`` once per requested year (float32 features, 0/1 labels).
260	   260	+
261	   261	+    Raises:
262	   262	+        ValueError: if ``df`` has no ``year`` column or a requested year has
263	   263	+            no rows.
264	   264	+    """
265	   265	+    if YEAR_COLUMN not in df.columns:
266	   266	+        raise ValueError(f"df has no {YEAR_COLUMN!r} column")
267	   267	+    wanted = sorted({int(y) for y in years})
268	   268	+    present = {int(y) for y in df[YEAR_COLUMN].unique()}
269	   269	+    missing = [y for y in wanted if y not in present]
270	   270	+    if missing:
271	   271	+        raise ValueError(f"Requested year(s) {missing} have no rows in df")
272	   272	+    return {
273	   273	+        year: split_features_target(df.loc[df[YEAR_COLUMN] == year])
274	   274	+        for year in wanted
275	   275	+    }
276	   276	+
277	   277	+
278	   278	+def _stack(inputs: Mapping[int, tuple[pd.DataFrame, pd.Series]], years: Sequence[int]) -> tuple[pd.DataFrame, pd.Series]:
279	   279	+    """Concatenate the ``X, y`` of ``years`` in ascending year order."""
280	   280	+    ordered = sorted(int(y) for y in years)
281	   281	+    if len(ordered) == 1:
282	   282	+        return inputs[ordered[0]]
283	   283	+    X = pd.concat([inputs[y][0] for y in ordered])
284	   284	+    y = pd.concat([inputs[y][1] for y in ordered])
285	   285	+    return X, y
286	   286	+
287	   287	+
288	   288	+def _result_row(
289	   289	+    approach: str,
290	   290	+    classifier: str,
291	   291	+    eval_year: int,
292	   292	+    train_years: Sequence[int],
293	   293	+    n_train_rows: int,
294	   294	+    y_true: pd.Series,
295	   295	+    y_pred: np.ndarray,
296	   296	+) -> dict:
297	   297	+    """One row of a Step 7 result table (see ``RESULT_COLUMNS``)."""
298	   298	+    return {
299	   299	+        "approach": approach,
300	   300	+        "classifier": classifier,
301	   301	+        "eval_year": int(eval_year),
302	   302	+        "train_years": format_years(train_years),
303	   303	+        "n_train_rows": int(n_train_rows),
304	   304	+        "n_eval_rows": int(len(y_true)),
305	   305	+        **compute_metrics(y_true, y_pred),
306	   306	+    }
307	   307	+
308	   308	+
309	   309	+def _record_timing(
310	   310	+    timings: list[dict] | None,
311	   311	+    approach: str,
312	   312	+    classifier: str,
313	   313	+    eval_year: int | None,
314	   314	+    train_years: Sequence[int],
315	   315	+    n_train_rows: int,
316	   316	+    seconds: float,
317	   317	+) -> None:
318	   318	+    """Append one fit's runtime to ``timings`` (if a list was given) and log it."""
319	   319	+    logger.info(
320	   320	+        "Step 7: %s %s fitted on %s (%d rows) in %.1f s%s",
321	   321	+        approach, classifier, format_years(train_years), n_train_rows, seconds,
322	   322	+        f" for eval year {eval_year}" if eval_year is not None else "",
323	   323	+    )
324	   324	+    if timings is not None:
325	   325	+        timings.append({
326	   326	+            "approach": approach,
327	   327	+            "classifier": classifier,
328	   328	+            "eval_year": eval_year,
329	   329	+            "train_years": format_years(train_years),
330	   330	+            "n_train_rows": int(n_train_rows),
331	   331	+            "fit_seconds": float(seconds),
332	   332	+        })
333	   333	+
334	   334	+
335	   335	+def _check_classifiers(classifiers: Mapping[str, BaseEstimator]) -> None:
336	   336	+    if not classifiers:
337	   337	+        raise ValueError("classifiers must not be empty")
338	   338	+
339	   339	+
340	   340	+def _check_eval_years(eval_years: Sequence[int]) -> list[int]:
341	   341	+    years = sorted({int(y) for y in eval_years})
342	   342	+    if not years:
343	   343	+        raise ValueError("eval_years must not be empty")
344	   344	+    return years
345	   345	+
346	   346	+
347	   347	+# --- Approaches --------------------------------------------------------------
348	   348	+
349	   349	+def static_evaluation(
350	   350	+    df: pd.DataFrame,
351	   351	+    classifiers: Mapping[str, BaseEstimator],
352	   352	+    train_years: Sequence[int],
353	   353	+    eval_years: Sequence[int],
354	   354	+    timings: list[dict] | None = None,
355	   355	+) -> pd.DataFrame:
356	   356	+    """Fit each classifier once on ``train_years`` and score every eval year.
357	   357	+
358	   358	+    This is the never-updated model: one ``make_pipeline(clf)`` per
359	   359	+    classifier, fitted once, then only ``predict`` on each eval year.
360	   360	+
361	   361	+    Returns:
362	   362	+        One row per (classifier, eval year) with ``RESULT_COLUMNS``.
363	   363	+
364	   364	+    Raises:
365	   365	+        ValueError: if ``classifiers`` or a year list is empty, a year has no
366	   366	+            rows, or an eval year is not after every training year (guard 8).
367	   367	+    """
368	   368	+    _check_classifiers(classifiers)
369	   369	+    train = sorted({int(y) for y in train_years})
370	   370	+    evals = _check_eval_years(eval_years)
371	   371	+    if not train:
372	   372	+        raise ValueError("train_years must not be empty")
373	   373	+    # Check guard 8 for every eval year before any work is done.
374	   374	+    for year in evals:
375	   375	+        assert_trained_before(train, year)
376	   376	+
377	   377	+    inputs = _year_inputs(df, [*train, *evals])
378	   378	+    X_train, y_train = _stack(inputs, train)
379	   379	+
380	   380	+    rows = []
381	   381	+    for name, classifier in classifiers.items():
382	   382	+        # 1. Fit once on the initial years only (new scaler + model).
383	   383	+        pipeline = make_pipeline(classifier)
384	   384	+        start = time.perf_counter()
385	   385	+        pipeline.fit(X_train, y_train)
386	   386	+        _record_timing(timings, STATIC, name, None, train, len(y_train),
387	   387	+                       time.perf_counter() - start)
388	   388	+        # 2. Score each later year with predict only; the model never changes.
389	   389	+        for year in evals:
390	   390	+            assert_trained_before(train, year)
391	   391	+            X_eval, y_eval = inputs[year]
392	   392	+            rows.append(_result_row(STATIC, name, year, train, len(y_train),
393	   393	+                                    y_eval, pipeline.predict(X_eval)))
394	   394	+    return pd.DataFrame(rows, columns=list(RESULT_COLUMNS))
395	   395	+
396	   396	+
397	   397	+def periodic_retraining(
398	   398	+    df: pd.DataFrame,
399	   399	+    classifiers: Mapping[str, BaseEstimator],
400	   400	+    eval_years: Sequence[int],
401	   401	+    first_train_year: int = 2014,
402	   402	+    window: int | None = None,
403	   403	+    timings: list[dict] | None = None,
404	   404	+) -> pd.DataFrame:
405	   405	+    """Retrain a new pipeline before each eval year on the years before it.
406	   406	+
407	   407	+    For eval year ``Y`` the training years are ``first_train_year .. Y-1``
408	   408	+    (expanding window, ``window=None``, approach ``retrain_expanding``) or
409	   409	+    only the last ``window`` of those years (sliding window, approach
410	   410	+    ``retrain_window<window>``). Each retraining builds a new scaler and a
411	   411	+    new model with ``make_pipeline``, so nothing carries over between years.
412	   412	+
413	   413	+    Returns:
414	   414	+        One row per (classifier, eval year) with ``RESULT_COLUMNS``.
415	   415	+
416	   416	+    Raises:
417	   417	+        ValueError: if ``classifiers`` or ``eval_years`` is empty, ``window``
418	   418	+            is below 1, an eval year has no earlier training year, a year has
419	   419	+            no rows, or guard 8 fails.
420	   420	+    """
421	   421	+    _check_classifiers(classifiers)
422	   422	+    evals = _check_eval_years(eval_years)
423	   423	+    if window is not None and int(window) < 1:
424	   424	+        raise ValueError(f"window must be at least 1, got {window}")
425	   425	+    approach = RETRAIN_EXPANDING if window is None else f"retrain_window{int(window)}"
426	   426	+
427	   427	+    # 1. Work out the training years of every eval year first.
428	   428	+    plan: dict[int, list[int]] = {}
429	   429	+    for year in evals:
430	   430	+        start_year = int(first_train_year) if window is None else max(
431	   431	+            int(first_train_year), year - int(window)
432	   432	+        )
433	   433	+        train = list(range(start_year, year))
434	   434	+        assert_trained_before(train, year)  # also rejects an empty window
435	   435	+        plan[year] = train
436	   436	+
437	   437	+    all_years = {y for train in plan.values() for y in train} | set(evals)
438	   438	+    inputs = _year_inputs(df, all_years)
439	   439	+
440	   440	+    rows = []
441	   441	+    for year in evals:
442	   442	+        train = plan[year]
443	   443	+        X_train, y_train = _stack(inputs, train)
444	   444	+        X_eval, y_eval = inputs[year]
445	   445	+        for name, classifier in classifiers.items():
446	   446	+            # 2. A new pipeline fitted only on the years before Y (guard 8).
447	   447	+            assert_trained_before(train, year)
448	   448	+            pipeline = make_pipeline(classifier)
449	   449	+            start = time.perf_counter()
450	   450	+            pipeline.fit(X_train, y_train)
451	   451	+            _record_timing(timings, approach, name, year, train, len(y_train),
452	   452	+                           time.perf_counter() - start)
453	   453	+            # 3. Score Y with predict only.
454	   454	+            rows.append(_result_row(approach, name, year, train, len(y_train),
455	   455	+                                    y_eval, pipeline.predict(X_eval)))
456	   456	+        del X_train, y_train
457	   457	+    return pd.DataFrame(rows, columns=list(RESULT_COLUMNS))
458	   458	+
459	   459	+
460	   460	+def incremental_learning(
461	   461	+    df: pd.DataFrame,
462	   462	+    initial_train_years: Sequence[int],
463	   463	+    eval_years: Sequence[int],
464	   464	+    random_state: int = RANDOM_STATE,
465	   465	+    timings: list[dict] | None = None,
466	   466	+) -> pd.DataFrame:
467	   467	+    """Incremental SGD learner vs. the same learner never updated.
468	   468	+
469	   469	+    1. The ``StandardScaler`` is ``partial_fit`` on every initial year, then
470	   470	+       ``SGDClassifier(loss="log_loss")`` is ``partial_fit`` on each initial
471	   471	+       year in order. Each file is one class, so the rows of a year are
472	   472	+       permuted **within that year** (``np.random.default_rng(random_state)``)
473	   473	+       before ``partial_fit``; years are never mixed.
474	   474	+    2. A copy of that state is the never-updated baseline (``static``/``sgd``).
475	   475	+    3. For each eval year ``Y`` (ascending) both models are scored on ``Y``
476	   476	+       first; only then are the scaler and the incremental model updated
477	   477	+       with ``partial_fit`` on ``Y``.
478	   478	+
479	   479	+    ``class_weight`` is not used: ``partial_fit`` does not support
480	   480	+    ``"balanced"`` (every year here is balanced anyway).
481	   481	+
482	   482	+    Returns:
483	   483	+        Rows for ``incremental``/``sgd`` and ``static``/``sgd``, one per eval
484	   484	+        year each, with ``RESULT_COLUMNS``.
485	   485	+
486	   486	+    Raises:
487	   487	+        ValueError: if a year list is empty, a year has no rows, or guard 8
488	   488	+            fails for an eval year.
489	   489	+    """
490	   490	+    initial = sorted({int(y) for y in initial_train_years})
491	   491	+    evals = _check_eval_years(eval_years)
492	   492	+    if not initial:
493	   493	+        raise ValueError("initial_train_years must not be empty")
494	   494	+    for year in evals:
495	   495	+        assert_trained_before(initial, year)
496	   496	+
497	   497	+    inputs = _year_inputs(df, [*initial, *evals])
498	   498	+    rng = np.random.default_rng(random_state)
499	   499	+    classes = np.array(sorted(LABEL_MAP.values()))
500	   500	+
501	   501	+    def permuted(year: int) -> tuple[pd.DataFrame, pd.Series]:
502	   502	+        # Shuffle only inside one already-allowed training year (guard 4
503	   503	+        # exception in PLAN.md), so SGD does not see a block of one class.
504	   504	+        X, y = inputs[year]
505	   505	+        order = rng.permutation(len(y))
506	   506	+        return X.iloc[order], y.iloc[order]
507	   507	+
508	   508	+    # 1. Initial training on the initial years only.
509	   509	+    scaler = StandardScaler()
510	   510	+    model = SGDClassifier(loss="log_loss", random_state=random_state)
511	   511	+    start = time.perf_counter()
512	   512	+    for year in initial:
513	   513	+        scaler.partial_fit(inputs[year][0])
514	   514	+    for year in initial:
515	   515	+        X, y = permuted(year)
516	   516	+        model.partial_fit(scaler.transform(X), y, classes=classes)
517	   517	+    n_initial = sum(len(inputs[y][1]) for y in initial)
518	   518	+    _record_timing(timings, STATIC, SGD, None, initial, n_initial,
519	   519	+                   time.perf_counter() - start)
520	   520	+
521	   521	+    # 2. The never-updated baseline is a frozen copy of the initial state.
522	   522	+    static_scaler, static_model = copy.deepcopy(scaler), copy.deepcopy(model)
523	   523	+
524	   524	+    static_rows: list[dict] = []
525	   525	+    incremental_rows: list[dict] = []
526	   526	+    seen = list(initial)
527	   527	+    n_seen = n_initial
528	   528	+    for year in evals:
529	   529	+        X_eval, y_eval = inputs[year]
530	   530	+        # 3a. Score Y before the learner has seen any row of Y (guard 8).
531	   531	+        assert_trained_before(seen, year)
532	   532	+        incremental_rows.append(_result_row(INCREMENTAL, SGD, year, seen, n_seen, y_eval,
533	   533	+                                model.predict(scaler.transform(X_eval))))
534	   534	+        assert_trained_before(initial, year)
535	   535	+        static_rows.append(_result_row(STATIC, SGD, year, initial, n_initial, y_eval,
536	   536	+                                static_model.predict(static_scaler.transform(X_eval))))
537	   537	+        # 3b. Only now update the scaler and the model on Y.
538	   538	+        start = time.perf_counter()
539	   539	+        scaler.partial_fit(X_eval)
540	   540	+        X, y = permuted(year)
541	   541	+        model.partial_fit(scaler.transform(X), y)
542	   542	+        seen.append(year)
543	   543	+        n_seen += len(y_eval)
544	   544	+        _record_timing(timings, INCREMENTAL, SGD, year, [year], len(y_eval),
545	   545	+                       time.perf_counter() - start)
546	   546	+
547	   547	+    # Static baseline rows first, then the incremental rows (approach order).
548	   548	+    return pd.DataFrame(static_rows + incremental_rows, columns=list(RESULT_COLUMNS))
549	   549	+
550	   550	+
551	   551	+# --- Comparison tables -------------------------------------------------------
552	   552	+
553	   553	+def _approach_rank(approach: str) -> int:
554	   554	+    return APPROACH_ORDER.index(approach) if approach in APPROACH_ORDER else len(APPROACH_ORDER)
555	   555	+
556	   556	+
557	   557	+def compare_approaches(results: pd.DataFrame) -> pd.DataFrame:
558	   558	+    """Wide accuracy table: eval years x ``"<approach>/<classifier>"``.
559	   559	+
560	   560	+    The last row, ``"mean"``, is the unweighted mean accuracy over the eval
561	   561	+    years (each year counts once, whatever its size).
562	   562	+
563	   563	+    Raises:
564	   564	+        ValueError: if a needed column is missing or an (approach,
565	   565	+            classifier, eval_year) row is duplicated.
566	   566	+    """
567	   567	+    needed = ("approach", "classifier", "eval_year", "accuracy")
568	   568	+    missing = [c for c in needed if c not in results.columns]
569	   569	+    if missing:
570	   570	+        raise ValueError(f"results is missing column(s) {missing}")
571	   571	+    if results.duplicated(["approach", "classifier", "eval_year"]).any():
572	   572	+        raise ValueError("results has duplicate (approach, classifier, eval_year) rows")
573	   573	+
574	   574	+    data = results.assign(series=results["approach"] + "/" + results["classifier"])
575	   575	+    table = data.pivot(index="eval_year", columns="series", values="accuracy").sort_index()
576	   576	+    # Approach order first, then the classifiers in the order they appear.
577	   577	+    classifier_order = list(pd.unique(results["classifier"]))
578	   578	+    pairs = data[["approach", "classifier", "series"]].drop_duplicates()
579	   579	+    pairs = pairs.assign(
580	   580	+        a=pairs["approach"].map(_approach_rank),
581	   581	+        c=pairs["classifier"].map(classifier_order.index),
582	   582	+    ).sort_values(["a", "c"])
583	   583	+    table = table[list(pairs["series"])]
584	   584	+    table.columns.name = None
585	   585	+    table.index = table.index.astype(object)
586	   586	+    table.loc["mean"] = table.mean(axis=0)
587	   587	+    table.index.name = "eval_year"
588	   588	+    return table
589	   589	+
590	   590	+
591	   591	+def accuracy_gain_vs_static(results: pd.DataFrame) -> pd.DataFrame:
592	   592	+    """Accuracy of every updated approach minus the static model's accuracy.
593	   593	+
594	   594	+    The reference is the ``static`` row of the **same classifier** and eval
595	   595	+    year (``sgd`` incremental vs. ``sgd`` static, and so on).
596	   596	+
597	   597	+    Returns:
598	   598	+        Columns ``approach``, ``classifier``, ``eval_year``, ``accuracy``,
599	   599	+        ``static_accuracy``, ``gain``; static rows are left out.
600	   600	+
601	   601	+    Raises:
602	   602	+        ValueError: if an updated row has no matching static row.
603	   603	+    """
604	   604	+    static = results.loc[results["approach"] == STATIC,
605	   605	+                         ["classifier", "eval_year", "accuracy"]]
606	   606	+    static = static.rename(columns={"accuracy": "static_accuracy"})
607	   607	+    updated = results.loc[results["approach"] != STATIC,
608	   608	+                          ["approach", "classifier", "eval_year", "accuracy"]]
609	   609	+    merged = updated.merge(static, on=["classifier", "eval_year"], how="left")
610	   610	+    if merged["static_accuracy"].isna().any():
611	   611	+        bad = merged.loc[merged["static_accuracy"].isna(), ["approach", "classifier", "eval_year"]]
612	   612	+        raise ValueError(f"No static row for: {bad.to_dict('records')}")
613	   613	+    merged["gain"] = merged["accuracy"] - merged["static_accuracy"]
614	   614	+    return merged.reset_index(drop=True)
615	   615	+
616	   616	+
617	   617	+def summarize_timings(timings: Sequence[Mapping]) -> pd.DataFrame:
618	   618	+    """Total fit cost per (approach, classifier).
619	   619	+
620	   620	+    Returns:
621	   621	+        Columns ``approach``, ``classifier``, ``n_fits``, ``rows_fitted``
622	   622	+        (rows passed to fit/partial_fit, summed) and ``fit_seconds``.
623	   623	+    """
624	   624	+    columns = ["approach", "classifier", "n_fits", "rows_fitted", "fit_seconds"]
625	   625	+    if not timings:
626	   626	+        return pd.DataFrame(columns=columns)
627	   627	+    data = pd.DataFrame(list(timings), columns=list(TIMING_COLUMNS))
628	   628	+    summary = (
629	   629	+        data.groupby(["approach", "classifier"], sort=False)
630	   630	+        .agg(n_fits=("fit_seconds", "size"), rows_fitted=("n_train_rows", "sum"),
631	   631	+             fit_seconds=("fit_seconds", "sum"))
632	   632	+        .reset_index()
633	   633	+    )
634	   634	+    return summary[columns]
635	   635	+
636	   636	+
637	   637	+# --- Figure ------------------------------------------------------------------
638	   638	+
639	   639	+# One fixed color and marker per approach (the Step 6 palette), never cycled,
640	   640	+# so an approach looks the same in every panel.
641	   641	+_APPROACH_STYLE = {
642	   642	+    STATIC: ("#2a78d6", "o"),
643	   643	+    RETRAIN_EXPANDING: ("#eb6834", "s"),
644	   644	+    RETRAIN_WINDOW3: ("#1baf7a", "^"),
645	   645	+    INCREMENTAL: ("#eda100", "D"),
646	   646	+}
647	   647	+
648	   648	+
649	   649	+# Smallest vertical gap (in accuracy units) between two end-of-line labels.
650	   650	+_LABEL_GAP = 0.022
651	   651	+
652	   652	+
653	   653	+def plot_sustainable_accuracy(results: pd.DataFrame, path: Path, title: str) -> None:
654	   654	+    """Save accuracy per eval year: one panel per classifier, one line per approach.
655	   655	+
656	   656	+    Drawn like the Step 6 figure (explicit ``Figure`` + Agg canvas, so the
657	   657	+    global matplotlib backend is not changed; dashed 0.5 reference line).
658	   658	+
659	   659	+    Raises:
660	   660	+        ValueError: if ``results`` is empty or has an unknown approach.
661	   661	+    """
662	   662	+    from matplotlib.backends.backend_agg import FigureCanvasAgg
663	   663	+    from matplotlib.figure import Figure
664	   664	+
665	   665	+    if results.empty:
666	   666	+        raise ValueError("results must not be empty")
667	   667	+    unknown = sorted(set(results["approach"]) - set(_APPROACH_STYLE))
668	   668	+    if unknown:
669	   669	+        raise ValueError(f"No style for approach(es) {unknown}")
670	   670	+
671	   671	+    path = Path(path)
672	   672	+    path.parent.mkdir(parents=True, exist_ok=True)
673	   673	+    classifiers = list(pd.unique(results["classifier"]))
674	   674	+    years = sorted(int(y) for y in results["eval_year"].unique())
675	   675	+    lowest = float(results["accuracy"].min())
676	   676	+
677	   677	+    fig = Figure(figsize=(4.2 * len(classifiers), 4.4))
678	   678	+    FigureCanvasAgg(fig)
679	   679	+    axes = fig.subplots(1, len(classifiers), sharey=True, squeeze=False)[0]
680	   680	+    for ax, name in zip(axes, classifiers):
681	   681	+        part = results[results["classifier"] == name]
682	   682	+        end_labels: list[tuple[float, int]] = []
683	   683	+        for approach in APPROACH_ORDER:
684	   684	+            rows = part[part["approach"] == approach].sort_values("eval_year")
685	   685	+            if rows.empty:
686	   686	+                continue
687	   687	+            color, marker = _APPROACH_STYLE[approach]
688	   688	+            ax.plot(rows["eval_year"], rows["accuracy"], color=color, marker=marker,
689	   689	+                    linewidth=2, markersize=7, label=approach)
690	   690	+            last = rows.iloc[-1]
691	   691	+            end_labels.append((float(last["accuracy"]), int(last["eval_year"])))
692	   692	+        # Direct labels on the last year only (not on every point), pushed
693	   693	+        # apart so close values (e.g. 0.939 and 0.931) do not overlap.
694	   694	+        placed: list[float] = []
695	   695	+        for value, year in sorted(end_labels, reverse=True):
696	   696	+            y_text = value if not placed else min(value, placed[-1] - _LABEL_GAP)
697	   697	+            placed.append(y_text)
698	   698	+            ax.text(year + 0.12, y_text, f"{value:.3f}", fontsize=8,
699	   699	+                    color="#333333", ha="left", va="center")
700	   700	+        ax.axhline(0.5, color="#999999", linewidth=1, linestyle="--")
701	   701	+        ax.text(years[0], 0.49, "always one class (0.5)", fontsize=8,
702	   702	+                color="#666666", ha="left", va="top")
703	   703	+        ax.set_xticks(years, labels=[str(y) for y in years])
704	   704	+        ax.set_xlim(years[0] - 0.4, years[-1] + 0.8)
705	   705	+        ax.set_xlabel("Eval year")
706	   706	+        ax.set_title(name, fontsize=10)
707	   707	+        ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
708	   708	+        ax.set_axisbelow(True)
709	   709	+        for side in ("top", "right"):
710	   710	+            ax.spines[side].set_visible(False)
711	   711	+    axes[0].set_ylabel("Accuracy")
712	   712	+    axes[0].set_ylim(min(0.45, lowest - 0.03), 1.02)
713	   713	+    fig.suptitle(title, fontsize=10)
714	   714	+    # One shared legend below the panels (colors are fixed per approach), so
715	   715	+    # it never covers a line or the 0.5 reference text.
716	   716	+    handles = {}
717	   717	+    for ax in axes:
718	   718	+        for handle, label in zip(*ax.get_legend_handles_labels()):
719	   719	+            handles.setdefault(label, handle)
720	   720	+    fig.legend(handles.values(), handles.keys(), loc="lower center",
721	   721	+               ncol=len(handles), frameon=False, fontsize=9)
722	   722	+    fig.tight_layout(rect=(0, 0.07, 1, 1))
723	   723	+    fig.savefig(path, dpi=120)
724	   724	+    logger.info("Saved %s", path)
725	
```

### Tool call: Bash (2026-11-01T20:59:36.613Z)

```
{
  "command": "grep -n \"def \\|scaler.partial_fit\\|model.partial_fit\\|_check_static_against_step6(results\\|RETRAIN_WINDOW\\b\\|retrain_window\\|del X_train\\|static_evaluation(\\|assert_trained_before(seen\" src/sustainable.py src/main.py; awk 'length > 99 {print FILENAME\": \"FNR\": \"length}' src/sustainable.py",
  "description": "Find line numbers of key functions"
}
```

### Tool result (2026-11-01T20:59:38.212Z)

```
src/sustainable.py:11:- ``retrain_window3``: the same, but only on the last 3 years before ``Y``
src/sustainable.py:46:RETRAIN_WINDOW3 = "retrain_window3"
src/sustainable.py:65:def assert_trained_before(train_years: Iterable[int], eval_year: int) -> None:
src/sustainable.py:86:def _year_inputs(df: pd.DataFrame, years: Iterable[int]) -> dict[int, tuple[pd.DataFrame, pd.Series]]:
src/sustainable.py:106:def _stack(inputs: Mapping[int, tuple[pd.DataFrame, pd.Series]], years: Sequence[int]) -> tuple[pd.DataFrame, pd.Series]:
src/sustainable.py:116:def _result_row(
src/sustainable.py:137:def _record_timing(
src/sustainable.py:163:def _check_classifiers(classifiers: Mapping[str, BaseEstimator]) -> None:
src/sustainable.py:168:def _check_eval_years(eval_years: Sequence[int]) -> list[int]:
src/sustainable.py:177:def static_evaluation(
src/sustainable.py:225:def periodic_retraining(
src/sustainable.py:238:    ``retrain_window<window>``). Each retraining builds a new scaler and a
src/sustainable.py:253:    approach = RETRAIN_EXPANDING if window is None else f"retrain_window{int(window)}"
src/sustainable.py:284:        del X_train, y_train
src/sustainable.py:288:def incremental_learning(
src/sustainable.py:329:    def permuted(year: int) -> tuple[pd.DataFrame, pd.Series]:
src/sustainable.py:341:        scaler.partial_fit(inputs[year][0])
src/sustainable.py:344:        model.partial_fit(scaler.transform(X), y, classes=classes)
src/sustainable.py:359:        assert_trained_before(seen, year)
src/sustainable.py:367:        scaler.partial_fit(X_eval)
src/sustainable.py:369:        model.partial_fit(scaler.transform(X), y)
src/sustainable.py:381:def _approach_rank(approach: str) -> int:
src/sustainable.py:385:def compare_approaches(results: pd.DataFrame) -> pd.DataFrame:
src/sustainable.py:419:def accuracy_gain_vs_static(results: pd.DataFrame) -> pd.DataFrame:
src/sustainable.py:445:def summarize_timings(timings: Sequence[Mapping]) -> pd.DataFrame:
src/sustainable.py:481:def plot_sustainable_accuracy(results: pd.DataFrame, path: Path, title: str) -> None:
src/main.py:76:def main(
src/main.py:182:    del X_train, y_train, X_test, y_test, models, train_df, test_df
src/main.py:193:def run_drift_analysis(
src/main.py:294:def run_preprocessing(
src/main.py:335:def run_training(
src/main.py:406:def run_evaluation(
src/main.py:446:def run_per_year_evaluation(
src/main.py:504:def _check_per_year_against_overall(per_year: pd.DataFrame, overall: pd.DataFrame) -> None:
src/main.py:534:# Sliding-window size for periodic retraining (approach retrain_window3).
src/main.py:535:RETRAIN_WINDOW = 3
src/main.py:538:def run_sustainable(
src/main.py:549:    window and with a ``RETRAIN_WINDOW``-year sliding window; and
src/main.py:575:        (STATIC, lambda: static_evaluation(
src/main.py:580:        (f"retrain_window{RETRAIN_WINDOW}", lambda: periodic_retraining(
src/main.py:582:            window=RETRAIN_WINDOW, timings=timings)),
src/main.py:596:        _check_static_against_step6(results, step6_per_year)
src/main.py:621:def _check_static_against_step6(results: pd.DataFrame, per_year: pd.DataFrame) -> None:
src/main.py:637:def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
src/sustainable.py: 86: 102
src/sustainable.py: 106: 121
```

### Tool call: Write (2026-11-01T21:00:06.926Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step7_review.md",
  "content": "# Step 7 Review: Sustainable ML Approach\n\n- Reviewer transcript: transcripts/36_2026-11-01_reviewer_step7.md\n- What was reviewed: the diff from step7-start to commit 2cd06f9 (`.harness/diffs/step7_diff.patch`: `src/main.py`, `src/sustainable.py`), checked against `AGENTS.md` and `PLAN.md` (Step 7 and \"Step 7 decisions\").\n\nSummary of the three focus questions:\n\n- **Time-forward evaluation: yes.** `static_evaluation`, `periodic_retraining` and `incremental_learning` all call `assert_trained_before` before every prediction. Retraining builds a new `make_pipeline` (new scaler and model) on years `< Y` only. The incremental learner scores `Y` before it calls `partial_fit` on `Y`, for both the scaler and the model. I found no leakage path.\n- **Never-updated baseline: yes.** There is `static` for both LR and RF, and a frozen `deepcopy` of the SGD learner as `static`/`sgd`. `run_sustainable` also checks that the static LR and RF accuracies equal the Step 6 per-year accuracies.\n- **Fair comparison: yes for accuracy and metrics.** Every approach is scored on the same eval-year rows with the same `compute_metrics`, and `accuracy_gain_vs_static` compares each classifier only with its own static model. The issues below are about edge cases, the runtime table and robustness. None of them changes the main results.\n\n## Comments (reviewer)\n\nOne row per issue. Number the rows 1, 2, 3, ...\n\n| # | Severity | Location | Issue | Suggested fix |\n| --- | --- | --- | --- | --- |\n| 1 | Medium | `src/sustainable.py` `incremental_learning` (lines 288-376) | PLAN.md (\"Step 7 decisions\") says the incremental learner \"should\" get eval years that are consecutive and start right after the initial years, but the code does not check this. With a gap, for example `initial=[2014, 2015, 2016]` and `eval_years=[2018, 2020]`, the learner never sees 2017 or 2019, while `retrain_expanding` trains on them. The incremental rows would then be compared with retrained models that had more data, and nothing would warn about it. This is not leakage, and the default run (2014-2016 then 2017-2021) is not affected. | Raise `ValueError` (or at least log a WARNING) unless `evals == list(range(max(initial) + 1, max(initial) + 1 + len(evals)))`. Optionally make the same check for `train_years` in `run_sustainable`, because `periodic_retraining` uses `range(first_train_year, Y)` and would fill in a year that is missing from a non-contiguous `train_years`. |\n| 2 | Low | `src/sustainable.py` `incremental_learning`, lines 366-373 | The loop also runs `scaler.partial_fit` and `model.partial_fit` on the **last** eval year (2021). No later year is scored, so this update cannot change any result. It is still recorded in `timings`, so `step7_runtime.csv` gives the incremental approach one more update and 3,000 more `rows_fitted` than it really needed. The retraining approaches are not charged for a model after the last year, so the cost comparison is slightly unfair to the incremental learner. | Skip the update after the last eval year (for example `if year != evals[-1]:`), or leave it in but do not record it in `timings`. |\n| 3 | Low | `src/sustainable.py` `incremental_learning`, lines 367-369 | After `scaler.partial_fit(X_eval)` the scaler's `mean_`/`var_` change, so the SGD weights learned on earlier years are now applied to inputs scaled in a different way, before the new update. PLAN.md specifies this design, so it is not a deviation, and I am not sure how much it affects accuracy. It does mean that the incremental result mixes \"learning from new data\" with \"re-scaling old weights\", and the static SGD twin does not have this effect. | No code change is required. Mention it in the Step 7 report as a limitation. If you want to check it, run a variant with the scaler frozen after the initial years and compare the two. |\n| 4 | Low | `src/main.py` `run_sustainable` / `_check_static_against_step6` (lines 596, 621-634) | The Step 6 consistency check runs only after every approach has finished, including about 15 Random Forest fits on up to 96,000 rows, and it runs before anything is saved. If it fails, the whole Step 7 run is lost and no CSV is left to debug with. | Save `step7_sustainable_results.csv` before calling `_check_static_against_step6`. Or run `static_evaluation` first, check it, and only then run the expensive approaches. |\n| 5 | Low | `src/main.py` lines 535, 580-582, and `src/sustainable.py` lines 46, 469-474 (`_APPROACH_STYLE`), 381-382 (`_approach_rank`) | The window size is set in `main.py` (`RETRAIN_WINDOW = 3`), but the approach name `retrain_window3` is hard-coded in `sustainable.py` as `RETRAIN_WINDOW3`, `APPROACH_ORDER` and `_APPROACH_STYLE`. If `RETRAIN_WINDOW` is changed, `periodic_retraining` produces `retrain_window<n>`. `compare_approaches` then sorts it last, and `plot_sustainable_accuracy` raises `ValueError` (\"No style for approach\") **after** all the fits have run. | Define the window size once in `sustainable.py` (for example `RETRAIN_WINDOW = 3` and `RETRAIN_WINDOW3 = f\"retrain_window{RETRAIN_WINDOW}\"`) and import it in `main.py`. Or derive the style key from the `retrain_window` prefix. |\n| 6 | Low | `src/main.py` line 182 and `run_sustainable` (lines 575-582) | `main` deletes the Step 4 pipelines, and Step 7 then fits the same LR and RF on 2014-2016 again (`static`). `retrain_expanding` and `retrain_window3` for 2017 also each fit the same pipeline on the same 2014-2016 rows. That is 3 identical fits per classifier, including 3 identical Random Forest fits on 54,000 rows. It is correct (and the Step 6 check depends on the static refit), but it adds runtime, and the 2017 retraining rows are counted in `step7_runtime.csv` as extra cost. | Optional: reuse the static pipeline for the 2017 retraining rows, or document that the 2017 rows of the retraining approaches are by construction identical to `static`. Mention it in the runtime discussion in either case. |\n| 7 | Low | `src/sustainable.py` `_year_inputs` / `_stack`, called separately in each approach | Each of the 4 approach runs rebuilds float32 `X` for every year it needs (up to all 8 years, about 730 MB), and `_stack` then concatenates a further copy of up to 96,000 rows, while `df` (int32) is still in memory. The runs are sequential, so peak memory is around 2 GB rather than 4 times that, but the per-year matrices are built 4 times. | Optional: build `inputs = _year_inputs(df, all_years)` once in `run_sustainable` and pass it to the approach functions (keeping `df` as the public argument for tests), or note the memory need in the report. |\n| 8 | Low | `src/sustainable.py` `plot_sustainable_accuracy`, lines 520-527 | The end-of-line labels show only the number, in grey (`#333333`). Once they have been pushed apart by `_LABEL_GAP`, a label can sit next to a different line than its own, so the reader cannot tell which approach it belongs to. Nothing stops the pushed labels from going below the y-limit either. | Color each label with its approach color (`_APPROACH_STYLE[approach][0]`) and clamp `y_text` to the axis range. |\n| 9 | Low | `src/sustainable.py` lines 86 and 106 | Two signature lines are 102 and 121 characters long, which goes against PEP 8 (`AGENTS.md` coding conventions). | Wrap the parameters and return type over several lines, as the other functions do. |\n\n## Decision log (student)\n\nOne row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.\n\n| # | Decision | Reason | Fixed in commit |\n| --- | --- | --- | --- |\n"
}
```

### Tool result (2026-11-01T21:00:07.066Z)

```
File created successfully at: C:\Users\micha\IT348_Project2\reviews\step7_review.md (file state is current in your context — no need to Read it back)
```

### Tool call: Bash (2026-11-01T21:00:08.852Z)

```
{
  "command": "git add reviews/step7_review.md && git commit -m \"[reviewer] Step 7 review\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline -1",
  "description": "Commit the Step 7 review"
}
```

### Tool result (2026-11-01T21:00:10.895Z)

```
warning: in the working copy of 'reviews/step7_review.md', LF will be replaced by CRLF the next time Git touches it
[master 7ab19d8] [reviewer] Step 7 review
 1 file changed, 33 insertions(+)
 create mode 100644 reviews/step7_review.md
7ab19d8 [reviewer] Step 7 review
```

### Tool call: SubagentHandback (2026-11-01T21:00:20.367Z)

```
{
  "message": "The Step 7 review is written and committed as `C:\\Users\\micha\\IT348_Project2\\reviews\\step7_review.md` (commit 7ab19d8, \"[reviewer] Step 7 review\"). It found no leakage and no High-severity issues: 1 Medium and 8 Low comments. The decision log table is left empty for you to fill in, and no code or other files were changed.\n\nI reviewed only `AGENTS.md`, `PLAN.md` and `.harness/diffs/step7_diff.patch`, which covers `src/main.py` and `src/sustainable.py`.\n\n**The three things you asked about:**\n- **Time-forward evaluation: yes.** Before every prediction, each approach checks that the model was trained only on earlier years. Retrained models get a new scaler and a new model fitted only on years before the eval year. The incremental learner scores a year before it updates on that year.\n- **Never-updated baseline: yes.** There is a static model for Logistic Regression, for Random Forest, and a frozen copy of the incremental SGD learner. The code also checks that the static accuracies match the Step 6 per-year results.\n- **Fair comparison: yes.** Every approach is scored on the same eval-year rows with the same metrics, and each is compared only with the static model of the same classifier.\n\n**Comments:**\n1. **Medium:** the plan says the incremental learner's eval years should be consecutive and start right after the training years, but the code doesn't check this. With a gap, the incremental learner would be compared with retrained models that saw more years, without any warning. The default run (2014–2016, then 2017–2021) is not affected.\n2. **Low:** the incremental learner also updates on 2021, the last year, which nothing scores afterwards. That update is still counted in the runtime table, so its cost looks slightly higher than it really is.\n3. **Low:** when the scaler updates on a new year, the weights learned earlier are applied to differently scaled inputs. The plan specifies this design, so it's a limitation for the report rather than a bug. I'm not sure how much it affects accuracy.\n4. **Low:** the Step 6 consistency check runs after all the expensive fits and before anything is saved. If it fails, the whole Step 7 run is lost with no CSV to debug.\n5. **Low:** the window size is set in `main.py`, but the name `retrain_window3` is hard-coded in `sustainable.py`. Changing the window would make the figure step fail after all the fits have run.\n6. **Low:** the same Logistic Regression and Random Forest are fitted on 2014–2016 three times, for static and for each retraining approach's 2017 row. This adds runtime and counts as extra cost in the runtime table.\n7. **Low:** each approach rebuilds the per-year feature matrices from scratch, so they are built 4 times. Peak memory is about 2 GB.\n8. **Low:** the end-of-line labels in the figure are grey numbers. After being pushed apart, a label can sit next to the wrong line.\n9. **Low:** two signature lines are 102 and 121 characters long, which goes against PEP 8."
}
```

### Tool result (2026-11-01T21:00:21.160Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
