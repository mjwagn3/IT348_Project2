# Session 32: Reviewer, Step 6 (per-year test results)

_Exported from `agent-a2850275ae0f93da8.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-11-01T20:30:29.878Z)

The project root is C:\Users\micha\IT348_Project2 (Windows; Bash and PowerShell available). This is a fresh session. Your instructions follow.

You are the REVIEWER agent for Project 2 (Android malware classification under data drift).

You review work done by a separate builder agent. You have not seen the builder's conversation, and you must not look for it.

## Your task: review Step 6, Test Data Prediction

Read only: AGENTS.md, PLAN.md, and the code changes in .harness/diffs/step6_diff.patch (the diff from step6-start to the latest commit). You may open the changed files in src/ for context.

Do NOT open docs/, transcripts/, tests/, or other files in reviews/. They contain explanations that would bias your review.

Look in particular at:
- Are results reported per test year and per classifier?
- Is any model trained on a year before that year is predicted?

Also look for bugs, anything that does not match ASSIGNMENT.md or PLAN.md, unclear code, and missing error handling.

## Output

1. Create reviews/step6_review.md by copying templates/review_report.md, and fill in the step number and title at the top.
2. Fill in the Comments table: one numbered row per issue, with severity (High, Medium, Low), location (file and line or function), the issue, and a suggested fix.
3. Leave the Decision log table empty. The student fills it in.
4. Do not edit any code or other files.
5. Commit only reviews/step6_review.md with a message starting with [reviewer], e.g., "[reviewer] Step 6 review".

Be specific and honest. Report only real problems; do not pad the list. If you are unsure, say so in the comment.

This session's transcript will be saved as transcripts/32_2026-11-01_reviewer_step6.md.

Note: a git commit-msg hook enforces the role tag; end the commit message with the line: Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

## User (2026-11-01T20:30:29.895Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

### Tool call: Bash (2026-11-01T20:30:32.186Z)

```
{
  "command": "wc -l .harness/diffs/step6_diff.patch PLAN.md && cat templates/review_report.md && git diff --stat step6-start HEAD",
  "description": "Check sizes of diff, plan, template"
}
```

### Tool result (2026-11-01T20:30:33.503Z)

```
  330 .harness/diffs/step6_diff.patch
  371 PLAN.md
  701 total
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
 PLAN.md                                    |    7 +
 docs/step6_test_results.md                 |  131 ++
 src/evaluation.py                          |  174 ++-
 src/main.py                                |   91 +-
 transcripts/31_2026-11-01_builder_step6.md | 2183 ++++++++++++++++++++++++++++
 5 files changed, 2580 insertions(+), 6 deletions(-)
```

### Tool call: Bash (2026-11-01T20:30:35.179Z)

```
{
  "command": "cat .harness/diffs/step6_diff.patch && git rev-parse --short HEAD",
  "description": "Show step 6 diff"
}
```

### Tool call: Read (2026-11-01T20:30:35.531Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md"
}
```

### Tool result (2026-11-01T20:30:35.852Z)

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
310	
311	---
312	
313	## Step 7: Sustainable ML Approach
314	
315	**Goal:** Compare a **static** model (trained once on 2014–2016 and never updated) with a **periodically retrained** model, and optionally an **incremental** one, on each year from 2017 to 2021. The assignment tasks are "Periodic Retraining" and "Adaptive Algorithms" (incremental training).
316	
317	**Approach** (`src/sustainable.py`):
318	- `assert_trained_before(train_years: Iterable[int], eval_year: int) -> None`: raises `ValueError` if `train_years` is empty or if `max(train_years) >= eval_year` (guard 8, R4).
319	- `static_evaluation(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], train_years: Sequence[int], eval_years: Sequence[int]) -> pd.DataFrame`: fits each pipeline once on `train_years`, then for each `Y` in `eval_years` calls `assert_trained_before` and evaluates on `Y`.
320	- `periodic_retraining(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], eval_years: Sequence[int], first_train_year: int = 2014, window: int | None = None) -> pd.DataFrame`: for each `Y`, `train_years` are all years from `first_train_year` to `Y − 1` (an **expanding** window), or only the last `window` years before `Y` (a **sliding** window). It calls `assert_trained_before(train_years, Y)`, fits a **new** `make_pipeline(clf)` (a new scaler and model) on those years, and evaluates on `Y`. For `Y = 2017` the expanding window equals the static model.
321	- Optional `incremental_learning(df: pd.DataFrame, initial_train_years: Sequence[int], eval_years: Sequence[int], random_state: int = RANDOM_STATE) -> pd.DataFrame`: uses `StandardScaler.partial_fit` and `SGDClassifier(loss="log_loss", random_state=random_state).partial_fit(classes=[0, 1])` on the initial years. Then for each `Y` it **first** calls `assert_trained_before(seen_years, Y)` and evaluates on `Y`, and **only then** calls `partial_fit` on `Y`. Because each file is a block of one class, the rows of each training year are permuted **within that year** with `np.random.default_rng(random_state)` before `partial_fit`. This never mixes years. `class_weight` is not used here, because `partial_fit` does not support `"balanced"`. A static `SGDClassifier` (fitted only on the initial years) is the matching never-updated baseline.
322	- Every function returns rows with the columns `approach` (`static`, `retrain_expanding`, `retrain_window3`, `incremental`), `classifier`, `eval_year`, `train_years` (as a string, e.g. `"2014-2018"`), `n_train_rows`, `n_eval_rows`, `accuracy`, `precision`, `recall`, `f1`.
323	- `compare_approaches(results: pd.DataFrame) -> pd.DataFrame`: a wide accuracy table (year × approach/classifier), plus the mean accuracy over 2017–2021 per approach.
324	- `main` runs static, expanding retraining and sliding (`window=3`) retraining for both classifiers, and optionally incremental learning. It saves `results/step7_sustainable_results.csv` and `results/step7_comparison.csv`.
325	
326	**Files created/changed:** `src/sustainable.py` (new), `src/main.py`, `docs/step7_sustainable_approach.md` (the approaches tried, the per-year results compared with the static model, and conclusions for the one-page report).
327	
328	**Data split / leakage notes:** A model evaluated on year `Y` has only been trained, scaled or `partial_fit` on years `< Y`. This is asserted in code before every evaluation. Each retrained model gets a new scaler fitted on its own training years. The incremental learner evaluates `Y` **before** it updates on `Y`. The within-year permutation for SGD only touches rows that are already allowed for training.
329	
330	**How it will be tested** (`tests/test_step7_sustainable.py`; log in `tests/step7_test_log.md`):
331	- *Synthetic (a few years, small data):*
332	  - `assert_trained_before` raises for `([2016, 2017], 2017)`, for `([2018], 2017)` and for `([], 2017)`, and passes for `([2014, 2015, 2016], 2017)`.
333	  - For every output row of every approach, every year in `train_years` is less than `eval_year`.
334	  - Expanding window: for eval year Y the training years are `first_train_year … Y−1`. With `window=3` there are exactly 3 years, ending at Y−1.
335	  - A spy on `fit`/`partial_fit` records the years of the rows passed in, and no rows of year Y are seen before Y is predicted.
336	  - The static approach fits exactly once per classifier.
337	  - Each retraining uses a new scaler: its `mean_` equals the mean over that window's years only.
338	  - The incremental learner's prediction for Y is the same whether or not Y's rows are present in the data after Y.
339	  - Results are reproducible with `RANDOM_STATE`.
340	- *Real data (required if `input_data/` exists; may read `results/step7_sustainable_results.csv`):*
341	  - Eval years are 2017–2021 for each approach.
342	  - The expanding window's `n_train_rows` are 54,000 (2017), 72,000 (2018), 90,000 (2019), 93,000 (2020) and 96,000 (2021).
343	  - The static `n_train_rows` are always 54,000.
344	  - `n_eval_rows` are 18,000, 18,000, 3,000, 3,000 and 3,000.
345	  - The static accuracies equal the Step 6 per-year accuracies.
346	
347	**Done when:** The comparison tables come from a real run, `docs/step7_sustainable_approach.md` compares the static and updated models per year and gives conclusions, and the Step 7 tests pass.
348	
349	---
350	
351	## Workflow: build → review → test → decide → fix (R9, R10, R19)
352	
353	Each of Steps 1–7 gets **its own cycle** and its own required files: `docs/stepN_*.md`, `reviews/stepN_review.md` and `tests/stepN_test_log.md`.
354	
355	1. **Build:** a fresh builder session implements step N and writes `docs/stepN_*.md` from a real run. Commit `[builder] ...`.
356	2. **Review:** `git diff <commit before step N> HEAD -- src/ > reviews/stepN.diff`. A fresh reviewer session (seeing only `AGENTS.md`, `PLAN.md` and the diff) writes `reviews/stepN_review.md`. Commit `[reviewer] Step N review`.
357	3. **Test:** a fresh tester session (seeing only `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` and the `src/` signatures) writes `tests/test_stepN_<topic>.py`, runs it, and writes `tests/stepN_test_log.md`. Commit `[tester] ...`.
358	4. **Decide:** the lead records every review finding and every failing test as Accepted or Rejected, with a reason, in the decision log at the end of `reviews/stepN_review.md`. Commit `[lead] Step N decision log`.
359	5. **Fix:** a builder session gets only the accepted items and fixes them. It never edits `tests/`. Commit `[builder] Fix step N review/test findings`.
360	6. **Re-test:** the tester re-runs the tests and **appends** the new run to `tests/stepN_test_log.md`, keeping the failed runs.
361	
362	- **Commits** start with `[builder]`, `[reviewer]`, `[tester]` or `[lead]`. History is never squashed or rewritten.
363	- **Step 0:** the original `PLAN.md` (v1) and this revised `PLAN.md` (v2) are both committed, separately, **before** Step 1 starts.
364	- **Transcripts:** every agent session is exported to `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`, unedited except for removing secrets or personal information.
365	- If a signature has to change while building, the builder says so in its report, and the lead updates this plan before the tester session.
366	
367	## Open questions
368	
369	None block Step 1. The facts that were open in v1 (data location, file names, labels, years, shapes, metric, Python version, entry point) are now answered by `AGENTS.md` and `ASSIGNMENT.md` (R11). Two choices are left to the evidence from real runs and will be recorded in the step reports:
370	1. **Runtime (Steps 2 and 7):** if the full KS runs or the Random Forest retraining on up to 96,000 rows are too slow, use the `max_rows_per_year` subsample (Step 2) or fewer trees (Step 7), and say so in the report.
371	2. **Incremental learning (Step 7):** it is optional. It is done if time allows, after the required periodic retraining.
372	
````

### Tool result (2026-11-01T20:30:37.615Z)

```
diff --git a/src/evaluation.py b/src/evaluation.py
index c5060dc..19a1713 100644
--- a/src/evaluation.py
+++ b/src/evaluation.py
@@ -4,8 +4,10 @@ Scores already-fitted pipelines on the test data. Evaluation only ever calls
 ``predict``: the test rows never reach ``fit``, so they cannot change the
 scaler, the models or any hyperparameter.
 
-Step 5 is the overall (pooled 2017-2021) evaluation. The per-year view is
-Step 6.
+Step 5 is the overall (pooled 2017-2021) evaluation (``evaluate_overall``).
+Step 6 is the per-year view (``evaluate_per_year``, ``accuracy_by_year_table``
+and ``plot_accuracy_by_year``): the same frozen pipelines score each test
+year on its own, which shows how performance changes as the data drifts.
 """
 
 from __future__ import annotations
@@ -17,13 +19,19 @@ from pathlib import Path
 import pandas as pd
 from sklearn.pipeline import Pipeline
 
+from src.config import YEAR_COLUMN
 from src.metrics import CONFUSION_NAMES, METRIC_NAMES, compute_metrics, confusion_counts
+from src.preprocessing import split_features_target
 
 logger = logging.getLogger(__name__)
 
 # Column order of the Step 5 overall table.
 OVERALL_COLUMNS = ("classifier", "n_rows", *METRIC_NAMES, *CONFUSION_NAMES)
 
+# Column order of the Step 6 per-year table (long format: one row per
+# classifier and year).
+PER_YEAR_COLUMNS = ("classifier", "year", "n_rows", *METRIC_NAMES, *CONFUSION_NAMES)
+
 
 def evaluate_overall(
     models: Mapping[str, Pipeline],
@@ -65,6 +73,168 @@ def evaluate_overall(
     return pd.DataFrame(rows, columns=list(OVERALL_COLUMNS))
 
 
+def evaluate_per_year(
+    models: Mapping[str, Pipeline],
+    test_df: pd.DataFrame,
+) -> pd.DataFrame:
+    """Score each fitted pipeline on every year in ``test_df`` separately.
+
+    Every year present in the ``year`` column of ``test_df`` gets its own
+    row; the caller decides which years are passed in (``main`` passes only
+    the test years 2017-2021).
+
+    Args:
+        models: fitted pipelines keyed by classifier name (from Step 4).
+        test_df: rows to score, with the feature columns, ``label`` and
+            ``year`` (e.g. the Step 3 ``test_df``).
+
+    Returns:
+        A long table with one row per (classifier, year), sorted by
+        classifier (in ``models`` order) and then year, with the columns
+        ``classifier``, ``year``, ``n_rows``, ``accuracy``, ``precision``,
+        ``recall``, ``f1``, ``tn``, ``fp``, ``fn``, ``tp``.
+
+    Raises:
+        ValueError: if ``models`` is empty, ``test_df`` has no ``year``
+            column or no rows, or from ``split_features_target``.
+    """
+    if not models:
+        raise ValueError("models must not be empty")
+    if YEAR_COLUMN not in test_df.columns:
+        raise ValueError(f"test_df has no {YEAR_COLUMN!r} column")
+    if test_df.empty:
+        raise ValueError("test_df must not be empty")
+
+    # Build X/y once per year (not once per classifier), then let every
+    # classifier predict on that year's rows only.
+    per_year_inputs = {
+        int(year): split_features_target(year_df)
+        for year, year_df in test_df.groupby(YEAR_COLUMN, sort=True)
+    }
+
+    rows = []
+    for name, pipeline in models.items():
+        for year, (X_year, y_year) in per_year_inputs.items():
+            # Predict only (no fit): the pipeline keeps the scaler and model
+            # fitted on the training years.
+            y_pred = pipeline.predict(X_year)
+            rows.append({
+                "classifier": name,
+                "year": year,
+                "n_rows": int(len(y_year)),
+                **compute_metrics(y_year, y_pred),
+                **confusion_counts(y_year, y_pred),
+            })
+    return pd.DataFrame(rows, columns=list(PER_YEAR_COLUMNS))
+
+
+def accuracy_by_year_table(per_year: pd.DataFrame) -> pd.DataFrame:
+    """Reshape the long per-year table into accuracy by year.
+
+    Args:
+        per_year: output of ``evaluate_per_year``.
+
+    Returns:
+        A wide table with one row per year (index ``year``, ascending) and
+        one column per classifier (in the order they first appear), holding
+        the accuracy.
+
+    Raises:
+        ValueError: if a needed column is missing or a (year, classifier)
+            pair appears more than once.
+    """
+    missing = [c for c in ("classifier", "year", "accuracy") if c not in per_year.columns]
+    if missing:
+        raise ValueError(f"per_year is missing column(s) {missing}")
+    if per_year.duplicated(["classifier", "year"]).any():
+        raise ValueError("per_year has duplicate (classifier, year) rows")
+
+    table = per_year.pivot(index="year", columns="classifier", values="accuracy")
+    # Keep the classifier order of the input instead of pivot's sorted order.
+    table = table[list(pd.unique(per_year["classifier"]))].sort_index()
+    table.columns.name = None
+    return table
+
+
+# Fixed series colors and markers for the accuracy-by-year figure, assigned
+# in classifier order (never cycled). The markers differ too, so the lines
+# can be told apart without color (colorblind readers, grayscale print).
+_SERIES_COLORS = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100")
+_SERIES_MARKERS = ("o", "s", "^", "D")
+
+
+def plot_accuracy_by_year(table: pd.DataFrame, path: Path, title: str) -> None:
+    """Save a line chart of accuracy per test year, one line per classifier.
+
+    Args:
+        table: output of ``accuracy_by_year_table`` (index = year, one
+            column per classifier).
+        path: where to write the PNG (the parent folder is created).
+        title: figure title.
+
+    Uses an explicit ``Figure`` with the Agg canvas instead of ``pyplot`` (as
+    Step 2's heatmap does), so no display is needed and the global
+    matplotlib backend is not changed.
+
+    Raises:
+        ValueError: if ``table`` is empty or has more classifiers than the
+            fixed palette (4).
+    """
+    from matplotlib.backends.backend_agg import FigureCanvasAgg
+    from matplotlib.figure import Figure
+
+    if table.empty:
+        raise ValueError("table must not be empty")
+    if table.shape[1] > len(_SERIES_COLORS):
+        raise ValueError(
+            f"at most {len(_SERIES_COLORS)} classifiers can be plotted, "
+            f"got {table.shape[1]}"
+        )
+
+    path = Path(path)
+    path.parent.mkdir(parents=True, exist_ok=True)
+    years = [int(y) for y in table.index]
+
+    fig = Figure(figsize=(7, 4.5))
+    FigureCanvasAgg(fig)
+    ax = fig.add_subplot()
+    for i, name in enumerate(table.columns):
+        values = table[name].to_numpy(dtype=float)
+        ax.plot(
+            years, values, color=_SERIES_COLORS[i], marker=_SERIES_MARKERS[i],
+            linewidth=2, markersize=7, label=name,
+        )
+        # Direct labels on the first and last year only (not on every point):
+        # above the point for the best classifier in that year, below it for
+        # the others, so the labels of close lines do not overlap.
+        for x in (years[0], years[-1]):
+            v = float(table.loc[x, name])
+            is_top = v >= float(table.loc[x].max())
+            ax.annotate(
+                f"{v:.3f}", (x, v), textcoords="offset points",
+                xytext=(0, 9 if is_top else -16), ha="center", fontsize=8,
+                color="#333333",
+            )
+    # Reference line: a classifier that always predicts one class scores 0.5
+    # on these balanced years.
+    ax.axhline(0.5, color="#999999", linewidth=1, linestyle="--")
+    ax.text(years[-1], 0.49, "always one class (0.5)", fontsize=8,
+            color="#666666", ha="right", va="top")
+    ax.set_xticks(years, labels=[str(y) for y in years])
+    ax.set_xlabel("Test year")
+    ax.set_ylabel("Accuracy")
+    ax.set_ylim(0.45, 1.02)
+    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
+    ax.set_axisbelow(True)
+    for side in ("top", "right"):
+        ax.spines[side].set_visible(False)
+    ax.legend(frameon=False, loc="upper right")
+    ax.set_title(title, fontsize=10)
+    fig.tight_layout()
+    fig.savefig(path, dpi=120)
+    logger.info("Saved %s", path)
+
+
 def save_table(df: pd.DataFrame, path: Path) -> None:
     """Write ``df`` to ``path`` as CSV (no index), creating the parent folder."""
     path = Path(path)
diff --git a/src/main.py b/src/main.py
index 922353e..9f2e442 100644
--- a/src/main.py
+++ b/src/main.py
@@ -2,8 +2,8 @@
 
 Runs the project steps in order. So far Step 1 (Prepare the Data),
 Step 2 (Handle Data Drift), Step 3 (Preprocess Data), Step 4 (Apply
-Machine Learning Classifiers) and Step 5 (Evaluate Classifier Performance)
-are implemented.
+Machine Learning Classifiers), Step 5 (Evaluate Classifier Performance)
+and Step 6 (Test Data Prediction) are implemented.
 
 Usage::
 
@@ -38,7 +38,13 @@ from src.drift import (
     tested_feature_mask,
     top_drifting_features,
 )
-from src.evaluation import evaluate_overall, save_table
+from src.evaluation import (
+    accuracy_by_year_table,
+    evaluate_overall,
+    evaluate_per_year,
+    plot_accuracy_by_year,
+    save_table,
+)
 from src.metrics import compute_metrics
 from src.models import FIT_SECONDS_ATTR, get_classifiers, train_classifiers
 from src.preprocessing import (
@@ -140,8 +146,13 @@ def main(
     # --- Step 5: Evaluate Classifier Performance -----------------------------
     # Score the frozen Step 4 pipelines on all test years pooled (2017-2021)
     # with predict only. The per-year breakdown is Step 6.
-    run_evaluation(models, X_train, y_train, X_test, y_test, results_dir)
+    overall = run_evaluation(models, X_train, y_train, X_test, y_test, results_dir)
 
+    # --- Step 6: Test Data Prediction ----------------------------------------
+    # Score the same frozen pipelines on each test year separately (predict
+    # only). Only test_df (2017-2021) is passed, so no training year is
+    # scored here.
+    run_per_year_evaluation(models, test_df, results_dir, overall=overall)
 
 
 # Rows per year for the year x year matrix. 3,000 is the size of the smallest
@@ -399,6 +410,78 @@ def run_evaluation(
     return overall
 
 
+# Tolerance for the check that the per-year results add up to the Step 5
+# pooled results (row-weighted mean of the per-year accuracies).
+_POOLED_ACCURACY_TOLERANCE = 1e-9
+
+
+def run_per_year_evaluation(
+    models: Mapping[str, Pipeline],
+    test_df: pd.DataFrame,
+    results_dir: Path,
+    overall: pd.DataFrame | None = None,
+) -> pd.DataFrame:
+    """Step 6: evaluate every fitted pipeline on each test year separately.
+
+    Writes ``step6_per_year_metrics.csv`` (long: one row per classifier and
+    year, the ``evaluate_per_year`` columns), ``step6_accuracy_by_year.csv``
+    (wide: rows = years, columns = classifiers) and
+    ``step6_accuracy_by_year.png`` to ``results_dir`` and returns the long
+    table.
+
+    If ``overall`` (the Step 5 table) is given, the per-year rows are checked
+    against it: per classifier, the year row counts and confusion counts must
+    sum to the pooled ones, and the row-weighted mean of the per-year
+    accuracies must equal the pooled accuracy. A mismatch raises
+    ``ValueError``, because it would mean the two steps scored different rows.
+    """
+    # Leakage guard: the years scored here must not include a training year.
+    scored_years = tuple(sorted(int(y) for y in test_df[config.YEAR_COLUMN].unique()))
+    assert_disjoint_years(config.TRAIN_YEARS, scored_years)
+
+    # One row per (classifier, year); predict only, on each year's rows.
+    per_year = evaluate_per_year(models, test_df)
+    logger.info("Step 6 per-year test metrics:\n%s",
+                per_year.round(4).to_string(index=False))
+
+    if overall is not None:
+        _check_per_year_against_overall(per_year, overall)
+
+    # Wide accuracy table (primary metric) for the report and for Step 7.
+    accuracy = accuracy_by_year_table(per_year)
+    logger.info("Step 6 accuracy by test year:\n%s", accuracy.round(4).to_string())
+
+    save_table(per_year, results_dir / "step6_per_year_metrics.csv")
+    save_table(accuracy.reset_index(), results_dir / "step6_accuracy_by_year.csv")
+    plot_accuracy_by_year(
+        accuracy,
+        results_dir / "step6_accuracy_by_year.png",
+        f"Accuracy per test year (models trained on "
+        f"{format_years(config.TRAIN_YEARS)}, never updated)",
+    )
+    return per_year
+
+
+def _check_per_year_against_overall(per_year: pd.DataFrame, overall: pd.DataFrame) -> None:
+    """Raise ``ValueError`` if the per-year rows do not add up to the Step 5 rows."""
+    for _, pooled in overall.iterrows():
+        name = pooled["classifier"]
+        rows = per_year[per_year["classifier"] == name]
+        for column in ("n_rows", "tn", "fp", "fn", "tp"):
+            if int(rows[column].sum()) != int(pooled[column]):
+                raise ValueError(
+                    f"Step 6 {name}: per-year {column} sums to "
+                    f"{int(rows[column].sum())}, Step 5 has {int(pooled[column])}"
+                )
+        weighted = float((rows["accuracy"] * rows["n_rows"]).sum() / rows["n_rows"].sum())
+        if abs(weighted - float(pooled["accuracy"])) > _POOLED_ACCURACY_TOLERANCE:
+            raise ValueError(
+                f"Step 6 {name}: row-weighted per-year accuracy {weighted:.10f} "
+                f"!= Step 5 accuracy {float(pooled['accuracy']):.10f}"
+            )
+    logger.info("Step 6: per-year results add up to the Step 5 pooled results")
+
+
 def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
     """Parse the command-line options of ``python -m src.main``."""
     parser = argparse.ArgumentParser(
9218aba
```

### Tool call: Bash (2026-11-01T20:30:48.409Z)

```
{
  "command": "sed -n 1,160p src/main.py && grep -n \"assert_disjoint_years\\|import\\|format_years\" src/main.py | head -40; ls results/ 2>/dev/null; cat results/step6_accuracy_by_year.csv results/step6_per_year_metrics.csv 2>/dev/null",
  "description": "View main.py context and results"
}
```

### Tool result (2026-11-01T20:30:49.660Z)

```
"""Entry point: ``python -m src.main``.

Runs the project steps in order. So far Step 1 (Prepare the Data),
Step 2 (Handle Data Drift), Step 3 (Preprocess Data), Step 4 (Apply
Machine Learning Classifiers), Step 5 (Evaluate Classifier Performance)
and Step 6 (Test Data Prediction) are implemented.

Usage::

    python -m src.main               # all implemented steps
    python -m src.main --skip-drift  # skip the slow Step 2 drift analysis
"""

from __future__ import annotations

import argparse
import logging
import time
from collections.abc import Mapping
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline

from src import config
from src.data_loading import (
    get_feature_columns,
    load_dataset,
    summarize_dataset,
    validate_dataset,
)
from src.drift import (
    LARGE_KS_THRESHOLD,
    PIPELINE_KS_METHOD,
    drift_pairs,
    pairs_to_matrix,
    plot_drift_heatmap,
    tested_feature_mask,
    top_drifting_features,
)
from src.evaluation import (
    accuracy_by_year_table,
    evaluate_overall,
    evaluate_per_year,
    plot_accuracy_by_year,
    save_table,
)
from src.metrics import compute_metrics
from src.models import FIT_SECONDS_ATTR, get_classifiers, train_classifiers
from src.preprocessing import (
    MODEL_STEP,
    SCALER_STEP,
    assert_disjoint_years,
    build_model_inputs,
    format_years,
    split_by_year,
    summarize_split,
)

logger = logging.getLogger(__name__)


def main(
    data_dir: Path | None = None,
    results_dir: Path | None = None,
    run_drift: bool = True,
) -> None:
    """Run the pipeline.

    Args:
        data_dir: folder with the CSV files (default: ``config.DATA_DIR``).
        results_dir: folder for output tables (default: ``config.RESULTS_DIR``).
        run_drift: run the Step 2 drift analysis (about 1.5 min). Step 2 is
            for reporting only and nothing later depends on it, so it can be
            skipped (``--skip-drift``) when only the later steps are needed.
    """
    # Resolve the default paths at call time, so tests can pass tmp paths.
    data_dir = Path(data_dir) if data_dir is not None else config.DATA_DIR
    results_dir = Path(results_dir) if results_dir is not None else config.RESULTS_DIR

    # --- Step 1: Prepare the Data --------------------------------------------
    # Load all files, drop apkname, add the labels from the file names, combine.
    df = load_dataset(data_dir)
    logger.info(
        "Step 1: %d rows, %d feature columns (+ %d metadata columns), %.1f MB",
        len(df),
        len(get_feature_columns(df)),
        len(config.META_COLUMNS),
        df.memory_usage(deep=True).sum() / 1e6,
    )

    # Check the loaded data against the verified facts (years, files per
    # year, rows per file, feature count); stop with ValueError on a mismatch.
    validate_dataset(df)

    # Summarize per year and save the table used by docs/step1_data_summary.md.
    summary = summarize_dataset(df)
    logger.info("Step 1 per-year summary:\n%s", summary.to_string(index=False))
    results_dir.mkdir(parents=True, exist_ok=True)
    summary_path = results_dir / "step1_data_summary.csv"
    summary.to_csv(summary_path, index=False)
    logger.info("Saved %s", summary_path)

    # --- Step 2: Handle Data Drift -------------------------------------------
    # Leakage guard 7: the drift results below use every year, including the
    # test years, and are for analysis/reporting only. Nothing here is passed
    # on to the later steps, which always use all feature columns.
    if run_drift:
        run_drift_analysis(df, results_dir)
    else:
        logger.info("Step 2: skipped (run_drift=False / --skip-drift)")

    # --- Step 3: Preprocess Data ---------------------------------------------
    # Split by year (train 2014-2016, test 2017-2021), separate X and y. The
    # StandardScaler is not fitted here: it lives inside each model's
    # Pipeline (preprocessing.make_pipeline), so it is fitted in Step 4 on
    # the training rows only.
    train_df, test_df = run_preprocessing(df, results_dir)

    # Separate the features from the target once (float32 X, 0/1 y). This
    # also checks that no metadata column or apkname is a feature (guard 5)
    # and that y is 0/1. Step 4 trains on X_train/y_train; the test parts
    # are reused by Steps 5-6 instead of being cast again (review comment 1).
    X_train, y_train, X_test, y_test = build_model_inputs(train_df, test_df)

    # --- Step 4: Apply Machine Learning Classifiers --------------------------
    # Train Logistic Regression and Random Forest, each in its own
    # StandardScaler + model Pipeline, on the training years only. The
    # fitted pipelines stay in memory for Steps 5-6.
    # Guard 1 re-check on the data itself (review comment 2): compare the
    # year values actually present in the train and test rows, not the config
    # constants. The train_years label for the summary is derived from the
    # same rows, so it always describes what X_train really contains.
    data_train_years = tuple(
        sorted(int(y) for y in train_df[config.YEAR_COLUMN].unique())
    )
    data_test_years = tuple(
        sorted(int(y) for y in test_df[config.YEAR_COLUMN].unique())
    )
    assert_disjoint_years(data_train_years, data_test_years)
    models = run_training(
        X_train, y_train, results_dir, train_years=data_train_years
    )
    logger.info("Step 4: %d fitted pipelines ready: %s", len(models), list(models))

    # --- Step 5: Evaluate Classifier Performance -----------------------------
    # Score the frozen Step 4 pipelines on all test years pooled (2017-2021)
    # with predict only. The per-year breakdown is Step 6.
    overall = run_evaluation(models, X_train, y_train, X_test, y_test, results_dir)

    # --- Step 6: Test Data Prediction ----------------------------------------
    # Score the same frozen pipelines on each test year separately (predict
    # only). Only test_df (2017-2021) is passed, so no training year is
    # scored here.
    run_per_year_evaluation(models, test_df, results_dir, overall=overall)


# Rows per year for the year x year matrix. 3,000 is the size of the smallest
# years (2019-2021), so every pair is compared at the same sample size and the
# cells are comparable (review R1). Class-stratified: 1,500 benign + 1,500
14:from __future__ import annotations
16:import argparse
17:import logging
18:import time
19:from collections.abc import Mapping
20:from pathlib import Path
22:import pandas as pd
23:from sklearn.pipeline import Pipeline
25:from src import config
26:from src.data_loading import (
32:from src.drift import (
41:from src.evaluation import (
48:from src.metrics import compute_metrics
49:from src.models import FIT_SECONDS_ATTR, get_classifiers, train_classifiers
50:from src.preprocessing import (
53:    assert_disjoint_years,
55:    format_years,
140:    assert_disjoint_years(data_train_years, data_test_years)
280:    assert_disjoint_years(train_years, test_years)
358:            "train_years": format_years(train_years),
440:    assert_disjoint_years(config.TRAIN_YEARS, scored_years)
460:        f"{format_years(config.TRAIN_YEARS)}, never updated)",
step1_data_summary.csv
step2_drift_mean_ks.csv
step2_drift_mean_ks.png
step2_drift_mean_ks_tested.csv
step2_drift_pairs.csv
step2_drift_share_significant.csv
step2_top_drifting_features.csv
step2_train_vs_test_summary.csv
step3_split_summary.csv
step4_training_summary.csv
step5_overall_metrics.csv
step6_accuracy_by_year.csv
step6_accuracy_by_year.png
step6_per_year_metrics.csv
year,logistic_regression,random_forest
2017,0.9012777777777777,0.9580555555555555
2018,0.919,0.9426666666666667
2019,0.5556666666666666,0.5826666666666667
2020,0.534,0.5616666666666666
2021,0.5373333333333333,0.5703333333333334
classifier,year,n_rows,accuracy,precision,recall,f1,tn,fp,fn,tp
logistic_regression,2017,18000,0.9012777777777777,0.9839206753316361,0.8158888888888889,0.8920609852396283,8880,120,1657,7343
logistic_regression,2018,18000,0.919,0.9577567370721048,0.8766666666666667,0.9154194222067525,8652,348,1110,7890
logistic_regression,2019,3000,0.5556666666666666,0.5298320828867452,0.9886666666666667,0.6899278902070249,184,1316,17,1483
logistic_regression,2020,3000,0.534,0.5178821879382889,0.9846666666666667,0.6787683823529411,125,1375,23,1477
logistic_regression,2021,3000,0.5373333333333333,0.5201438848920863,0.964,0.6757009345794392,166,1334,54,1446
random_forest,2017,18000,0.9580555555555555,0.9974659104621697,0.9184444444444444,0.9563255625614624,8979,21,734,8266
random_forest,2018,18000,0.9426666666666667,0.9715909090909091,0.912,0.9408528198074277,8760,240,792,8208
random_forest,2019,3000,0.5826666666666667,0.5455882352941176,0.9893333333333333,0.7033175355450237,264,1236,16,1484
random_forest,2020,3000,0.5616666666666666,0.5330948121645797,0.9933333333333333,0.6938300349243306,195,1305,10,1490
random_forest,2021,3000,0.5703333333333334,0.5384615384615384,0.9846666666666667,0.6962055149658261,234,1266,23,1477
```

### Tool call: Read (2026-11-01T20:30:55.865Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\results\\step6_accuracy_by_year.png"
}
```

### Tool result (2026-11-01T20:30:55.933Z)

```
[image]
```

### Tool call: Write (2026-11-01T20:31:18.660Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step6_review.md",
  "content": "# Step 6 Review: Test Data Prediction\n\n- Reviewer transcript: transcripts/32_2026-11-01_reviewer_step6.md\n- What was reviewed: the diff from step6-start to commit 9218aba (`.harness/diffs/step6_diff.patch`: `src/evaluation.py`, `src/main.py`), checked against `AGENTS.md` and `PLAN.md` (Step 6 and \"Step 6 additions\"). For context I also read the rest of `src/main.py` and the generated `results/step6_*.csv` and `results/step6_accuracy_by_year.png`.\n\nOverall: the step does what the plan asks. Results are reported per test year **and** per classifier (`step6_per_year_metrics.csv`, long format with accuracy, precision, recall, F1 and confusion counts; `step6_accuracy_by_year.csv`, wide). Evaluation calls only `predict` on the Step 4 pipelines, which were fit on 2014-2016 only, so every predicted year (2017-2021) comes after every training year. The cross-check against the Step 5 pooled table is a good addition. The comments below are small. None of them is a leakage bug.\n\n## Comments (reviewer)\n\nOne row per issue. Number the rows 1, 2, 3, ...\n\n| # | Severity | Location | Issue | Suggested fix |\n| --- | --- | --- | --- | --- |\n| 1 | Medium | `src/main.py`, `run_per_year_evaluation` (leakage guard, about line 440; plot title, about line 460) | The guard compares the scored years with `config.TRAIN_YEARS`, and the figure title also uses `config.TRAIN_YEARS`. They do not use the years the models were actually trained on. After the Step 4 review (comment 2), `main` deliberately checks the years present in `train_df` and passes them on as `data_train_years`. Step 6 goes back to the config constant. If the split ever changes (for example `run_preprocessing` is called with other `train_years`), the guard could pass and the title could be wrong while the models were trained on different years. | Add a `train_years: Sequence[int]` parameter to `run_per_year_evaluation`. Have `main` pass `data_train_years`, and use it for both the guard and the title. Record the signature change in PLAN.md \"Step 6 additions\". |\n| 2 | Low | `src/main.py`, `run_per_year_evaluation`, the `assert_disjoint_years` call | \"Disjoint\" is weaker than the temporal rule this step is meant to show: a model is only tested on years after all of its training years. For example, train {2014, 2016} and test {2015} would pass. The current data cannot trigger this, and PLAN.md only asks for guard 1, so this is optional. | Also check `max(train_years) < min(scored_years)`, or reuse Step 7's planned `assert_trained_before` for each scored year once it exists. |\n| 3 | Low | `src/main.py`, `_check_per_year_against_overall` | The check loops over the classifiers in `overall` only. If `per_year` has a classifier that is not in the Step 5 table, nothing flags it. A classifier that is in `overall` but missing from `per_year` is caught only indirectly, by the `n_rows` sum being 0. | Before the loop, compare `set(per_year[\"classifier\"])` with `set(overall[\"classifier\"])` and raise `ValueError` with a clear message if they differ. |\n| 4 | Low | `src/evaluation.py`, `plot_accuracy_by_year` (direct labels and the reference-line text) | In the real figure, the 2021 label for logistic regression (\"0.537\", placed 16 pt below its point) sits right on the dashed 0.5 line, just above the \"always one class (0.5)\" text, so it is hard to read. Points that are tied (`v >= max`) all get the \"above\" offset, so their labels overlap. The y-axis floor is also fixed at 0.45, so an accuracy below 0.45 would be cut off without any warning. The current accuracies are 0.534 or higher, but these are the years where drift pushes accuracy toward 0.5. | Put the reference text at the left end (`years[0]`, `ha=\"left\"`), or place the lower label to the side. Set the lower y-limit to `min(0.45, table.min().min() - 0.03)`. Offsetting tied labels is optional. |\n| 5 | Low | `src/evaluation.py`, `evaluate_per_year` | The function scores every year in `test_df`, including training years (PLAN.md says so on purpose). The only protection is the guard in `main`. This is documented in the docstring and is fine as designed. I mention it so the tester's planned check (\"`main`'s output years are exactly `TEST_YEARS`\") is not skipped. | No code change needed. Make sure the Step 6 test checks that the years in the saved `step6_per_year_metrics.csv` are exactly 2017-2021. |\n\n## Decision log (student)\n\nOne row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.\n\n| # | Decision | Reason | Fixed in commit |\n| --- | --- | --- | --- |\n"
}
```

### Tool result (2026-11-01T20:31:18.795Z)

```
File created successfully at: C:\Users\micha\IT348_Project2\reviews\step6_review.md (file state is current in your context — no need to Read it back)
```

### Tool call: Bash (2026-11-01T20:31:20.727Z)

```
{
  "command": "git add reviews/step6_review.md && git commit -q -m \"[reviewer] Step 6 review\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline -1",
  "description": "Commit the review file"
}
```

### Tool result (2026-11-01T20:31:22.505Z)

```
warning: in the working copy of 'reviews/step6_review.md', LF will be replaced by CRLF the next time Git touches it
c00eb4d [reviewer] Step 6 review
```

### Tool call: SubagentHandback (2026-11-01T20:31:31.456Z)

```
{
  "message": "The Step 6 review is written and committed as `C:\\Users\\micha\\IT348_Project2\\reviews\\step6_review.md` (commit c00eb4d, \"[reviewer] Step 6 review\"). It found no leakage bug, and the step does what PLAN.md asks.\n\n**Your two questions:**\n- **Results per year and per classifier:** yes. `step6_per_year_metrics.csv` has one row per classifier and year with accuracy, precision, recall, F1 and tn/fp/fn/tp. `step6_accuracy_by_year.csv` is a wide accuracy table, and there is a line chart PNG. The code also checks the per-year rows against the Step 5 pooled table: the counts must sum to the pooled values, and the row-weighted accuracy must match within 1e-9.\n- **Training years before prediction years:** yes. Step 6 only calls `predict` on the Step 4 pipelines, which were fit on 2014–2016. The years scored are 2017–2021.\n\n**Comments in the table (5):**\n1. **Medium:** `run_per_year_evaluation` checks for leakage against `config.TRAIN_YEARS`, and the figure title uses it too, instead of the years actually in `train_df`. The Step 4 review fixed this same pattern in `main` with `data_train_years`. Suggested fix: add a `train_years` parameter and pass `data_train_years` to it.\n2. **Low:** the check only requires the training and test years to be disjoint. It does not require every training year to come before every scored year. Optional fix: check `max(train) < min(scored)`.\n3. **Low:** `_check_per_year_against_overall` does not notice a classifier that appears in only one of the two tables. Suggested fix: compare the two sets of classifier names first.\n4. **Low:** in the real figure, the 2021 logistic regression label (0.537) sits on the dashed 0.5 reference line. The y-axis floor is fixed at 0.45, so a lower accuracy would be cut off. Labels for tied points would overlap.\n5. **Low (no code change):** `evaluate_per_year` scores whatever years it is given, so only the guard in `main` keeps training years out. The Step 6 tests should check that the saved per-year CSV has exactly the years 2017–2021.\n\nFor context, the real per-year accuracies are 0.90–0.96 for 2017–2018 and 0.53–0.58 for 2019–2021. Recall for malware stays near 0.98 in those later years, but most benign apps are classified as malware.\n\nThe decision log table is empty for you to fill in. I did not change any code or other files, and I did not open `docs/`, `tests/`, `transcripts/` or the other reviews. I did look at the generated `results/step6_*` files and the PNG, which is where the figure findings in comment 4 come from."
}
```

### Tool result (2026-11-01T20:31:31.667Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
