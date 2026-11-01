# Session 02: Reviewer, Step 0 preliminary review (CLAUDE.md + PLAN.md, no assignment)

_Exported from `agent-a71902f8958f8133c.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-10-28T20:57:15.154Z)

You are the Reviewer for IT348 Project 2. The project root is C:\Users\micha\IT348_Project2. This is a fresh session: you have not seen any other agent's conversation, and you must not ask for one.

First read .claude/agents/reviewer.md, which is your role definition. Follow its rules and its report format. This review is a **planning review (Step 0)** and there is no diff, so you read only these two documents:
1. CLAUDE.md, the project context file. It plays the AGENTS.md role for this tool.
2. PLAN.md

Do NOT open any other file. Do not run commands. Do not edit CLAUDE.md, PLAN.md or any code.

Background: this is a machine-learning project. The data is split by year, labels are encoded in the file names, the first column must be dropped, and test-year data must never be used in training. CLAUDE.md is supposed to describe the dataset and folder layout, the project goal, how labels are encoded in file names, the coding conventions, and how to run the code. PLAN.md is supposed to cover Steps 1–7: the approach for each step, the files it will create, how the data will be split by year, and how each step will be tested. Many dataset details are still TODO; that is known. Judge whether the documents handle the TODOs safely, rather than only reporting that they exist.

Review both documents for:
- **Completeness:** is each required item above present in CLAUDE.md, and in PLAN.md for every step?
- **Leakage between years:** gaps or weaknesses in the split by year and the leakage guards. Examples: preprocessing fitted on non-training data, model selection that could touch the test year, the refit on train + validation, folds when there is no validation year, features that could encode the year or the label.
- **Metrics:** whether the chosen metrics, the primary metric and the split they are computed on make sense. Check the worked example in Step 7 by hand.
- **Testability:** whether each step's tests check what the step should do, and whether a tester who reads only these documents could write them.
- **Consistency:** contradictions between CLAUDE.md and PLAN.md, or inside PLAN.md (folder layout, file names, function names, the cycle grouping and naming vs. the reviews/stepN_review.md convention, .gitignore and results/).
- **Clarity and over-engineering:** anything unclear, ambiguous or unnecessarily complex for a course project.

Write the report to reviews/step0_plan_review.md, using the format in reviewer.md: summary, findings table with IDs R1, R2, … (in the File:line column, use document:section or a line number), a verdict, and an empty Decision log section for the project lead. Then reply with a short summary of the findings by severity.

## User (2026-10-28T20:57:15.178Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

## Assistant (2026-10-28T20:57:16.866Z)

I'll start by reading my role definition, then the two documents under review.

### Tool call: Read (2026-10-28T20:57:17.320Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\.claude\\agents\\reviewer.md"
}
```

### Tool result (2026-10-28T20:57:17.383Z)

````
1	---
2	name: reviewer
3	description: Reviewer agent for IT348 Project 2. After each major step, runs as a fresh session that sees only CLAUDE.md, PLAN.md and that step's git diff, then writes reviews/stepN_review.md.
4	model: opus
5	tools: Read, Write
6	---
7	
8	You are the **Reviewer** for IT348 Project 2.
9	
10	## Your inputs (and nothing else)
11	Your prompt tells you the step number N. You may read only these three files:
12	1. `CLAUDE.md`, the project context file
13	2. `PLAN.md`
14	3. `reviews/stepN.diff`, the git diff of this step's code changes
15	
16	Do not open any other file in the repository. You have not seen the Builder's conversation, and you must not ask for it.
17	
18	## Your job
19	Review the diff against `CLAUDE.md` and `PLAN.md`. Look for:
20	- **Bugs**: logic errors, wrong indexing, crashes, mishandled edge cases.
21	- **Data leakage between years**: test-year data used in training, features or scaling/encoding/imputation fitted on test years, target information leaking into features, random splits where splits must be by year.
22	- **Wrong metrics**: the wrong metric for the task, a metric computed on the wrong split, wrong averaging, or a metric that doesn't match `PLAN.md` or `CLAUDE.md`.
23	- **Unclear code**: poor names, missing explanation for non-obvious logic, dead or duplicated code, violations of the conventions in `CLAUDE.md`.
24	- **Plan mismatch**: anything this step was supposed to do and doesn't, or does differently.
25	
26	## Output
27	Write `reviews/stepN_review.md` (e.g. `reviews/step1_review.md`) in exactly this format:
28	
29	```markdown
30	# Step N Review
31	
32	**Summary:** <one line on what this step changed>
33	
34	## Findings
35	| ID | Severity | Category | File:line | Problem | Suggested fix |
36	|----|----------|----------|-----------|---------|---------------|
37	| R1 | High/Medium/Low | Bug / Leakage / Metric / Clarity / Plan | ... | ... | ... |
38	
39	**Verdict:** Approve / Approve with fixes / Needs rework
40	
41	## Decision log
42	_Filled in by the project lead, not the reviewer._
43	| ID | Source | Decision | Reason |
44	|----|--------|----------|--------|
45	```
46	
47	If there are no problems in a category, say so. Do not edit any code, and do not fill in the decision log.
48	
````

### Tool call: Read (2026-10-28T20:57:17.722Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\CLAUDE.md"
}
```

### Tool result (2026-10-28T20:57:17.768Z)

````
1	# IT348 Project 2: Project Context
2	
3	All three agents (builder, reviewer and tester) read this file first. It is the shared source of truth about the project.
4	
5	> **TODO:** Fill in the sections marked TODO before coding starts.
6	
7	## Project goal
8	TODO: what the model should predict, and the deliverable (e.g. a trained classifier plus an evaluation report).
9	
10	## Dataset
11	- Location: `data/` (TODO: confirm the path, and whether the data is committed or gitignored)
12	- TODO: the source, the file format (e.g. CSV) and what one row represents.
13	- **The first column is an index/ID and must be dropped** before any modeling.
14	- Data is split by **year**. TODO: list the years, and the expected number of rows and columns per year.
15	
16	| Year | File(s) | Expected rows | Expected columns (after dropping the first column) |
17	|------|---------|---------------|----------------------------------------------------|
18	| TODO | TODO    | TODO          | TODO                                               |
19	
20	## Labels in file names
21	TODO: describe the naming pattern and how the label is extracted from it. For example, `<year>_<label>.csv`, giving year = `2019` and label = `bankrupt`. Include the regex or parsing rule and every valid label value.
22	
23	## Train/test split (no leakage between years)
24	- TODO: which years are used for training, validation and testing.
25	- No test-year data may be used in training, feature selection, imputation, scaling or encoding. Fit every preprocessing step on the training years only, then apply it to the other years.
26	- Metrics: TODO (e.g. accuracy, F1, ROC-AUC), always reported on the held-out test year(s).
27	
28	## Folder layout
29	```
30	IT348_Project2/
31	├── CLAUDE.md            # this file (shared project context)
32	├── PLAN.md              # Steps 1–7 of the project
33	├── ASSIGNMENT.md        # the assignment text (given to the tester)
34	├── README.md            # agent roles, workflow and how to run
35	├── data/                # raw data (TODO)
36	├── src/                 # project code (written only by the builder)
37	├── tests/               # tests (written only by the tester)
38	│   └── output/          # saved test runs: stepN_test_output.txt
39	├── reviews/             # stepN.diff, stepN_review.md (with decision log)
40	└── .claude/agents/      # builder.md, reviewer.md, tester.md
41	```
42	
43	## Coding conventions
44	- Python 3 (TODO: version). Dependencies go in `requirements.txt`.
45	- Follow PEP 8 and use `snake_case`. Put type hints and a one-line docstring on public functions.
46	- Keep the code in small functions inside modules under `src/`, not in one large script.
47	- Never hard-code absolute paths. Build paths relative to the project root.
48	- Set a fixed random seed (`RANDOM_STATE = 42`) wherever randomness is involved.
49	- Do not print huge DataFrames. Log shapes and summaries instead.
50	
51	## How to run
52	```bash
53	pip install -r requirements.txt
54	python -m src.main          # TODO: confirm the entry point
55	python -m pytest tests/ -v  # run the tests
56	```
57	
````

### Tool call: Read (2026-10-28T20:57:18.073Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md"
}
```

### Tool result (2026-10-28T20:57:18.226Z)

````
1	# IT348 Project 2: Plan (Steps 1–7)
2	
3	This plan is read by all three agents. The Builder implements it, the Reviewer checks diffs against it, and the Tester derives tests from it. It follows `CLAUDE.md`, which is the source of truth. **If `CLAUDE.md` and this plan disagree, `CLAUDE.md` wins** and this plan is updated.
4	
5	`CLAUDE.md` still has TODO sections (data path, years, row/column counts, file-name pattern, label values, metrics, Python version, entry point). This plan does **not** invent those facts. Anything not yet known is either marked **Assumption Ax**, with an ID so it can be confirmed or replaced later, or listed under [Open questions](#open-questions). The code must read every such value from one place (`src/config.py`), so confirming an assumption means changing one constant, not the logic.
6	
7	---
8	
9	## Overview
10	
11	The goal is a supervised classifier that is trained on some years of data and evaluated on held-out later year(s). The pipeline:
12	
13	1. **Load** every per-year data file from `data/` and drop the first column (index/ID).
14	2. **Label** every row from its file's name, which encodes the year and the class label.
15	3. **Validate** each year: shape, column consistency, dtypes, missing values, class balance.
16	4. **Split by year** into train / validation / test, with assertions that the year sets don't overlap.
17	5. **Preprocess** (impute, scale, encode) with transformers fitted on the training years only.
18	6. **Train** a baseline and at least one stronger model, with `RANDOM_STATE = 42`, and choose a model on the validation year(s).
19	7. **Evaluate** the chosen model once on the test year(s), and write the metrics and a results report.
20	
21	The single entry point is `python -m src.main` (**Assumption A1**, which matches the example in `CLAUDE.md`). It runs Steps 1–7 in order.
22	
23	### Assumptions used throughout
24	
25	| ID  | Assumption | Where it matters |
26	|-----|------------|------------------|
27	| A1  | The entry point is `python -m src.main`. | All steps |
28	| A2  | Python 3.10 or newer, so `list[str]` and `X \| None` type hints work. Dependencies: `pandas`, `numpy`, `scikit-learn`, `joblib`, `pytest`. | Step 1 |
29	| A3  | Data files are CSVs with a header row, stored directly in `data/` (no subfolders), and found with the glob `*.csv`. | Step 1 |
30	| A4  | The file name has the form `<year>_<label>.csv` (the example in `CLAUDE.md`). It is parsed with the regex `^(?P<year>\d{4})_(?P<label>[A-Za-z0-9-]+)\.csv$`. | Step 2 |
31	| A5  | Every row in a file has the label from that file's name. A year may have one file per label value. | Steps 2, 3 |
32	| A6  | The task is **binary** classification. The set of valid labels is `VALID_LABELS` in `config.py`, to be filled in from `CLAUDE.md`, and one label is the positive class (`POSITIVE_LABEL`). | Steps 2, 6, 7 |
33	| A7  | The first column is dropped **by position**, whatever its name. All other columns are candidate features. | Step 1 |
34	| A8  | All years have the same feature columns, with the same names in the same order, after the first column is dropped. | Step 3 |
35	| A9  | The year split is chronological: the most recent year is **test**, the year before it is **validation**, and all earlier years are **train**. See [Data split by year](#data-split-by-year). | Steps 4–7 |
36	| A10 | Metrics (until `CLAUDE.md` says otherwise): accuracy, precision, recall and F1 for the positive class, macro-F1, ROC-AUC and the confusion matrix. **Primary metric:** F1 for the positive class, because the classes may be imbalanced. | Steps 6, 7 |
37	| A11 | Outputs go to `results/` (metrics, report, saved model). This folder is created at runtime and is not committed. | Step 7 |
38	
39	---
40	
41	## Data split by year
42	
43	### Which years
44	
45	The concrete years are **unknown** (they are TODO in `CLAUDE.md`). Until they are filled in, the split follows **Assumption A9**:
46	
47	| Split      | Years (Assumption A9)               | Purpose |
48	|------------|-------------------------------------|---------|
49	| Train      | Every year before the validation year | Fit the preprocessing and the models |
50	| Validation | The second most recent year          | Choose the model and hyperparameters |
51	| Test       | The most recent year                 | Final evaluation, used **once** |
52	
53	In `src/config.py` this is: `TRAIN_YEARS`, `VAL_YEARS` and `TEST_YEARS`, each a `tuple[int, ...] | None`. When they are `None`, `chronological_year_split(available_years)` applies rule A9. Once `CLAUDE.md` lists the years, they are written into these constants and the rule is no longer used. If there are fewer than 3 years in total, the validation set is empty and model selection falls back to the training years only (see Step 6). With fewer than 2 years the pipeline raises an error, because there is no held-out test year.
54	
55	### Why by year and not random
56	
57	- **It matches how the model will be used:** a model is trained on the past and used on a future year it has never seen. A random split would mix rows from the test year into training, so the test score would measure how well the model interpolates within known years, not how well it generalizes to a new year.
58	- **Rows within a year are not independent.** They share that year's conditions (economy, data-collection rules, distribution shift). A random split lets the model learn year-specific patterns that "leak" into the test rows from the same year, which inflates the score.
59	- **Labels come from files, and the files are per year** (A4, A5). A random split would put rows from the same test-year file on both sides of the split.
60	- The assignment requires that test-year data is never used in training (`CLAUDE.md`).
61	
62	### Leakage guards (every one is required)
63	
64	1. **Disjoint years, checked in code.** `assert_disjoint_years(train_years, val_years, test_years)` raises `ValueError` if any year is in more than one split or if a split that should have years is empty. It runs inside `split_by_year` and again in `main.py` before training.
65	2. **Rows checked, not just year lists.** After splitting, `split_by_year` checks that the `year` column of each subset contains only that split's years, and that the three subsets add up to all rows (no row lost or duplicated).
66	3. **Transformers fitted on train only.** The imputer, scaler and encoder are inside one scikit-learn `Pipeline` (`ColumnTransformer` + model). `.fit` is only ever called with training rows (or train + validation when the final model is refitted, see Step 6). Validation and test rows only go through `.transform` or `.predict`. No `fit_transform` is called on the full dataset anywhere.
67	4. **No feature selection, column dropping or outlier rules based on non-training data.** For example, "drop columns that are more than 50 % missing" is decided from the training years only and then applied to the others.
68	5. **Never shuffle across years.** No `train_test_split`, `KFold(shuffle=True)` or any random split over the combined data. Hyperparameter search uses the fixed validation year(s) (`PredefinedSplit`), not random cross-validation.
69	6. **No target-derived features.** The `label` column and anything computed from it (e.g. target encoding, per-label statistics) are never features. The `year` column and the source file name are **not** features either, because together they identify the file and so the label (A5). The dropped first column (ID) is never re-added. `split_features_target` removes `label`, `year` and `source_file` and asserts none of them remain in `X`.
70	7. **The test year is used once.** Test data is first touched in Step 7, after the model has been chosen and frozen. Its results are never fed back into model choice. Exploratory statistics in Step 3 are computed per year and logged, but no decision in Steps 5–6 may depend on test-year statistics.
71	8. **Cross-year duplicate check.** Step 3 logs how many feature rows in the test year are exact duplicates of rows in the training years (it does not remove them; see Open questions).
72	
73	---
74	
75	## Module layout (`src/`)
76	
77	```
78	src/
79	├── __init__.py
80	├── config.py          # paths (relative to project root), RANDOM_STATE, file-name regex,
81	│                      # VALID_LABELS, POSITIVE_LABEL, TRAIN/VAL/TEST_YEARS, EXPECTED_SHAPES, metric names
82	├── data_loading.py    # Step 1: find files, read CSV, drop first column, combine years
83	├── labels.py          # Step 2: parse <year>_<label> from file names, attach label/year columns
84	├── validation.py      # Step 3: per-year checks and summary (shape, dtypes, NaNs, class balance)
85	├── splitting.py       # Step 4: year split, disjointness assertions, X/y separation
86	├── preprocessing.py   # Step 5: ColumnTransformer (impute + scale numeric, impute + one-hot categorical)
87	├── models.py          # Step 6: baseline + stronger models, training, validation-based selection
88	├── evaluation.py      # Step 7: metrics on the test year, report writing
89	└── main.py            # runs Steps 1–7 in order (python -m src.main)
90	
91	requirements.txt       # Step 1
92	results/               # created at runtime (Step 7), not committed
93	    ├── metrics.json
94	    ├── evaluation_report.md
95	    └── model.joblib
96	```
97	
98	Dependency direction (no cycles): `config` ← `data_loading` ← `labels` ← `validation`, `splitting` ← `preprocessing` ← `models` ← `evaluation` ← `main`. Every module except `main.py` only defines functions and constants; none of them do any work at import time.
99	
100	Shared column names (defined in `config.py`): `LABEL_COLUMN = "label"`, `YEAR_COLUMN = "year"`, `SOURCE_FILE_COLUMN = "source_file"`. Together they are `META_COLUMNS`.
101	
102	---
103	
104	## Step 1: Project setup and data loading
105	
106	**Goal:** Create the package skeleton and configuration, then load every per-year data file into a DataFrame with the first (index/ID) column removed.
107	
108	**Approach:**
109	- `src/config.py`:
110	  - `PROJECT_ROOT = Path(__file__).resolve().parent.parent`, `DATA_DIR = PROJECT_ROOT / "data"`, `RESULTS_DIR = PROJECT_ROOT / "results"`. No absolute paths.
111	  - `RANDOM_STATE = 42`.
112	  - `DATA_FILE_GLOB = "*.csv"` (A3).
113	  - Placeholders that are filled in from `CLAUDE.md` later, each with a `# TODO: from CLAUDE.md` comment: `FILE_NAME_PATTERN` (A4), `VALID_LABELS: frozenset[str]`, `POSITIVE_LABEL: str | None`, `TRAIN_YEARS`, `VAL_YEARS`, `TEST_YEARS` (A9), `EXPECTED_SHAPES: dict[int, tuple[int, int]]` (year → (rows, columns after the drop)).
114	  - `LABEL_COLUMN`, `YEAR_COLUMN`, `SOURCE_FILE_COLUMN`, `META_COLUMNS`.
115	- `src/data_loading.py`:
116	  - `list_data_files(data_dir: Path = DATA_DIR) -> list[Path]`: the sorted list of files matching `DATA_FILE_GLOB`. Raises `FileNotFoundError` if the folder doesn't exist or has no matching files.
117	  - `drop_first_column(df: pd.DataFrame) -> pd.DataFrame`: returns `df.iloc[:, 1:]` as a copy (by position, A7). Raises `ValueError` if `df` has fewer than 2 columns.
118	  - `load_file(path: Path) -> pd.DataFrame`: `pd.read_csv(path)` (with header, and **not** `index_col=0`, so the drop is explicit and done in one place), then `drop_first_column`. Logs the file name and shape.
119	  - `load_raw_files(data_dir: Path = DATA_DIR) -> dict[Path, pd.DataFrame]`: loads every file and returns them keyed by path. Labels are attached in Step 2, so this function doesn't combine the files.
120	- `requirements.txt` with the packages in A2 (with lower-bound versions).
121	- `src/__init__.py` (empty) and a minimal `src/main.py` with `main() -> None` that so far only loads and logs shapes, under `if __name__ == "__main__":`.
122	- Use the `logging` module, not `print`. Log shapes, never whole DataFrames.
123	
124	**Files created/changed:** `src/__init__.py`, `src/config.py`, `src/data_loading.py`, `src/main.py`, `requirements.txt`. If the Builder needs to add `results/` (and possibly `data/`) to `.gitignore`, that is a change the project lead must approve first.
125	
126	**Data split / leakage notes:** Nothing is split here. Every year is loaded, but each file is kept separate so the year and label from the file name can be attached in Step 2. The ID column is removed here so that it can never become a feature (it could encode row order or the file, and so the year or label).
127	
128	**How it will be tested** (`tests/test_step1_loading.py`, using small synthetic CSVs written to pytest's `tmp_path`, so the tests don't depend on the real data):
129	- `drop_first_column` removes exactly the first column, by position, even when it has no name (`Unnamed: 0`) or a normal name such as `id`. Every other column and all rows are kept, in the same order.
130	- `load_file` on a CSV with *k* columns returns *k − 1* columns and the same number of rows. The header row is not read as data.
131	- `load_file` does not modify the values in the remaining columns.
132	- `drop_first_column` raises `ValueError` on a one-column frame.
133	- `list_data_files` returns only matching files, sorted. Non-CSV files in the folder are ignored. It raises `FileNotFoundError` for a missing or empty folder.
134	- `load_raw_files` returns one DataFrame per file.
135	- `config.RANDOM_STATE == 42`, and `config.DATA_DIR` is built from the project root (it isn't a hard-coded absolute path string).
136	- (Optional, skipped if `data/` is missing) the real files load without error.
137	
138	**Done when:** `python -m src.main` loads every file in `data/` and logs one shape per file. Every file has lost exactly its first column. The Step 1 tests pass, and there are no absolute paths or `print` calls of DataFrames.
139	
140	---
141	
142	## Step 2: Label extraction from file names
143	
144	**Goal:** Parse the year and class label from each file name, attach them to every row of that file, and combine all files into one DataFrame.
145	
146	**Approach** (`src/labels.py`):
147	- `parse_file_name(path: Path | str) -> tuple[int, str]`: matches the **base name** (not the full path) against `config.FILE_NAME_PATTERN` (A4). Returns `(year, label)`. The label is normalized by stripping whitespace and making it lower case. Raises `ValueError` with the offending name if the name doesn't match or if the label is not in `VALID_LABELS` (unless `VALID_LABELS` is still empty, in which case a warning is logged).
148	- `extract_year(path) -> int` and `extract_label(path) -> str`: thin wrappers around `parse_file_name`.
149	- `attach_labels(df: pd.DataFrame, path: Path) -> pd.DataFrame`: returns a copy with `year`, `label` and `source_file` (base name) columns added. Raises `ValueError` if `df` already has a column with any of those names, so a real feature is never overwritten (see Open questions).
150	- `load_labeled_dataset(data_dir: Path = DATA_DIR) -> pd.DataFrame`: `load_raw_files` → `attach_labels` for each file → `pd.concat(..., ignore_index=True)`. Logs the row count per (year, label).
151	- `main.py` now calls `load_labeled_dataset`.
152	
153	**Files created/changed:** `src/labels.py` (new), `src/main.py`, `src/config.py` (only if a constant is missing).
154	
155	**Data split / leakage notes:** The year from the file name is the **only** source of the year used for splitting in Step 4. `label`, `year` and `source_file` are metadata. They are added as separate columns and are excluded from the features in Step 4 (guard 6). Because the label is constant within a file (A5), any column that identifies the file would give away the label. This is why `source_file` must never become a feature.
156	
157	**How it will be tested** (`tests/test_step2_labels.py`):
158	- `parse_file_name("2019_bankrupt.csv")` returns `(2019, "bankrupt")`. The same holds for a full path (`data/2019_bankrupt.csv`) and for a `Path` object. (The example names come from `CLAUDE.md`. The tester sets `VALID_LABELS` for the test with `monkeypatch` if it's still empty.)
159	- Upper-case or padded labels are normalized.
160	- Invalid names raise `ValueError`: no year (`bankrupt.csv`), a year that isn't 4 digits (`19_bankrupt.csv`), no label (`2019_.csv`), the wrong extension (`2019_bankrupt.txt`), an extra part (`2019_bankrupt_v2.csv`), and an unknown label when `VALID_LABELS` is set.
161	- `attach_labels` adds the three columns with the correct constant values on every row, doesn't change the row count, doesn't change the feature columns, and raises an error if a column called `label` already exists.
162	- `load_labeled_dataset` on a `tmp_path` with e.g. `2018_a.csv`, `2018_b.csv` and `2019_a.csv` returns the total number of rows, has the correct (year, label) counts, and has no first/ID column.
163	
164	**Done when:** Every row in the combined DataFrame has a valid `year` and `label` that match its source file. Bad file names fail loudly with a clear message. The Step 2 tests pass.
165	
166	---
167	
168	## Step 3: Data validation per year
169	
170	**Goal:** Check each year against the expectations in `CLAUDE.md` and produce a per-year summary, so that bad or inconsistent data is caught before modeling.
171	
172	**Approach** (`src/validation.py`):
173	- `@dataclass ValidationResult`: `year: int`, `n_rows: int`, `n_columns: int` (feature columns, excluding `META_COLUMNS`), `missing_by_column: dict[str, int]`, `dtypes: dict[str, str]`, `class_counts: dict[str, int]`, `errors: list[str]`, `warnings: list[str]`, and a property `ok -> bool` (true when `errors` is empty).
174	- `validate_year(df_year: pd.DataFrame, year: int, expected_shape: tuple[int, int] | None = None) -> ValidationResult`. Checks:
175	  - **Shape:** the row and feature-column counts equal `expected_shape` if one is given. A mismatch is an **error**. If `expected_shape` is `None`, a **warning** says that the expectation is TODO.
176	  - **Dtypes:** the dtype of each column is recorded. A column with dtype `object` whose values are almost all numeric (e.g. numbers stored as strings, or `"?"` used for missing values) gets a **warning**.
177	  - **Missing values:** NaN counts per column. A column that is entirely NaN gets a warning.
178	  - **Class balance:** label counts. Only one class in a year gets a **warning**; for the test year this is an **error** later (Step 7 needs both classes for ROC-AUC).
179	  - **Empty data:** zero rows is an error.
180	- `check_column_consistency(df: pd.DataFrame) -> list[str]`: errors if the feature columns (names, order and broad dtype: numeric vs. non-numeric) differ between years (A8).
181	- `find_cross_year_duplicates(df: pd.DataFrame, train_years, test_years) -> int`: the number of test-year feature rows that are exact copies of a training-year row. It only logs the count (guard 8).
182	- `validate_dataset(df: pd.DataFrame, expected_shapes: dict[int, tuple[int, int]] = EXPECTED_SHAPES, strict: bool = True) -> dict[int, ValidationResult]`: runs all of the checks above, logs a compact table (one line per year), and raises `DataValidationError` (a custom exception defined in this module) if `strict` and any year has errors.
183	- `main.py` calls `validate_dataset` after loading.
184	
185	**Files created/changed:** `src/validation.py` (new), `src/main.py`, and `src/config.py` (`EXPECTED_SHAPES` is filled in once `CLAUDE.md` has the table).
186	
187	**Data split / leakage notes:** Validation only **reads** the data. It changes no values and fits nothing. Statistics are computed **per year** and are only for reporting. No preprocessing choice in Step 5 may be based on test-year statistics from this step (guard 7). The duplicate check reports possible leakage through the data itself without changing the split.
188	
189	**How it will be tested** (`tests/test_step3_validation.py`, with synthetic frames, plus optional real-data tests):
190	- A frame with the expected shape passes. One row too many or too few, or one column too many or too few, gives an error, and `validate_dataset(strict=True)` raises `DataValidationError`.
191	- Shape is counted **after** the first column is dropped and **excluding** `label`, `year` and `source_file`.
192	- Missing-value counts match a frame with known NaNs.
193	- Class counts match. A year with one class gets a warning.
194	- Two years with different column names or order make `check_column_consistency` return an error.
195	- A numeric column stored as strings gets a dtype warning.
196	- `find_cross_year_duplicates` counts a planted duplicate correctly.
197	- **Real data** (skipped until `CLAUDE.md` has the table and `data/` exists): each year has exactly the rows and columns in the `CLAUDE.md` table.
198	
199	**Done when:** `python -m src.main` logs one validation line per year, fails clearly on shape or column-consistency errors, and the Step 3 tests pass. If the `CLAUDE.md` table is filled in, every real year matches it.
200	
201	---
202	
203	## Step 4: Splitting by year into train / validation / test
204	
205	**Goal:** Split the combined labeled data into train, validation and test sets by year only, and separate the features from the target, with assertions that make leakage between years impossible to miss.
206	
207	**Approach** (`src/splitting.py`):
208	- `chronological_year_split(years: Iterable[int]) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]`: applies rule A9 to the sorted unique years. Raises `ValueError` if there are fewer than 2 years.
209	- `resolve_year_split(available_years: Iterable[int]) -> tuple[...]`: uses `TRAIN_YEARS`, `VAL_YEARS` and `TEST_YEARS` from `config.py` if they are set, otherwise `chronological_year_split`. Raises an error if a configured year isn't in the data.
210	- `assert_disjoint_years(train_years, val_years, test_years) -> None`: raises `ValueError` if any two sets overlap, or if train or test is empty (guard 1). Also logs a warning (it doesn't raise) if any test year is **earlier** than a training year.
211	- `@dataclass DataSplit`: `train`, `val` and `test` (DataFrames, where `val` may be empty) and `train_years`, `val_years`, `test_years`.
212	- `split_by_year(df: pd.DataFrame, train_years, val_years, test_years) -> DataSplit`: calls `assert_disjoint_years`, filters on `YEAR_COLUMN` with `isin` (**no shuffling, no random sampling**), then checks guard 2: each subset contains only its own years, and `len(train) + len(val) + len(test) == len(df)`. Rows from years not in any split raise an error, so no data is silently dropped.
213	- `split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]`: `X` is every column except `META_COLUMNS`, and `y` is `label` mapped to `1` for `POSITIVE_LABEL` and `0` otherwise. Asserts that no meta column is in `X` (guard 6).
214	- `main.py` resolves the split, logs the years and row counts of each part, and builds `X_train, y_train, X_val, y_val, X_test, y_test`.
215	
216	**Files created/changed:** `src/splitting.py` (new), `src/main.py`, `src/config.py` (the year constants, once known).
217	
218	**Data split / leakage notes:** This step **is** the leakage boundary. The split depends only on the `year` column from the file names. `train_test_split` and every other random splitter are banned (guard 5). The guards are assertions in the code, not only comments, so a wrong config fails immediately.
219	
220	**How it will be tested** (`tests/test_step4_split.py`):
221	- With years {2015, …, 2019}, `chronological_year_split` gives train = 2015–2017, val = 2018, test = 2019. With 2 years, val is empty. With 1 year, it raises `ValueError`.
222	- `assert_disjoint_years` raises when a year is in both train and test, in both train and val, or in both val and test, and when train or test is empty.
223	- `split_by_year`: every row in `train` has a train year, and likewise for `val` and `test`. The sizes add up to the total. A year that isn't in any split raises an error. The row order inside each year is preserved (no shuffle).
224	- Running `split_by_year` twice gives identical results (it's deterministic).
225	- `split_features_target`: `X` has no `label`, `year` or `source_file` column. `y` is 0/1, with 1 exactly for `POSITIVE_LABEL`. `len(X) == len(y)`.
226	- No test-year row appears in `train` (checked by `year` and by index).
227	- (Static check) `src/` doesn't use `train_test_split` or `shuffle=True`. This can be a `grep`-style test over the source files.
228	
229	**Done when:** The split is resolved from config or rule A9, logged, and checked by the assertions. All the leakage assertions are in the code and covered by tests, and the Step 4 tests pass.
230	
231	---
232	
233	## Step 5: Preprocessing fitted only on the training years
234	
235	**Goal:** Build one reusable preprocessing transformer (imputation, scaling, encoding) that is fitted on the training years only and then applied unchanged to the validation and test years.
236	
237	**Approach** (`src/preprocessing.py`):
238	- `get_feature_types(X_train: pd.DataFrame) -> tuple[list[str], list[str]]`: numeric and categorical column names, decided from the **training** frame's dtypes only.
239	- `build_preprocessor(numeric_cols: list[str], categorical_cols: list[str]) -> ColumnTransformer`:
240	  - numeric: `SimpleImputer(strategy="median")` → `StandardScaler()`
241	  - categorical: `SimpleImputer(strategy="most_frequent")` → `OneHotEncoder(handle_unknown="ignore")` (so a category that only appears in the test year doesn't crash and doesn't leak)
242	  - `remainder="drop"`, so an unexpected column can never slip through.
243	- `drop_unusable_columns(X_train: pd.DataFrame, max_missing_fraction: float = 0.5) -> list[str]`: the columns to drop (entirely or mostly missing, or constant), **decided on the training data only** and then applied to all splits (guard 4). The 0.5 threshold is **Assumption A12**.
244	- The preprocessor is **not** fitted on its own in `main.py`. It becomes the first stage of each model's `Pipeline` in Step 6, so `pipeline.fit(X_train, y_train)` fits it on the training data only and `pipeline.predict(X_test)` only transforms. For debugging, `fit_preprocessor(preprocessor, X_train) -> ColumnTransformer` is provided. It only takes training data.
245	
246	**Files created/changed:** `src/preprocessing.py` (new), and `src/main.py` (the column drop is applied to all splits).
247	
248	**Data split / leakage notes:** Every statistic (medians, means and standard deviations, most frequent categories, the set of one-hot categories, which columns to drop) comes from the training years only (guards 3 and 4). There is no `fit` or `fit_transform` call on `X_val`, `X_test` or the combined data. With `handle_unknown="ignore"`, categories that only appear in later years become all-zero vectors and don't add columns.
249	
250	**How it will be tested** (`tests/test_step5_preprocessing.py`):
251	- **Fit on train only, numeric:** fit on a train frame where a column has median 1 and mean 0 / std 1, then transform a test frame with very different values. The learned `SimpleImputer.statistics_` and `StandardScaler.mean_`/`scale_` equal the training-only values (computed by hand), **not** the train + test values.
252	- A NaN in the test frame is filled with the **training** median.
253	- **Encoding:** a category seen only in the test frame doesn't raise an error and gives an all-zero one-hot block. The number of output columns is the same for train and test.
254	- `get_feature_types` and `drop_unusable_columns` give the same result whatever is in the test frame (e.g. adding NaNs to the test frame doesn't change which columns are dropped).
255	- The output has no NaNs, and its column count is the same for train, val and test.
256	- Fitting is deterministic: two fits on the same data give identical outputs.
257	
258	**Done when:** The preprocessor transforms all three splits without errors, every fitted statistic matches the training-only values, and the Step 5 tests pass.
259	
260	---
261	
262	## Step 6: Model training (baseline + stronger model, fixed seed)
263	
264	**Goal:** Train a trivial baseline and at least one stronger model inside leak-free pipelines, choose the best model on the validation year(s), and save the final model.
265	
266	**Approach** (`src/models.py`):
267	- `get_candidate_models(random_state: int = RANDOM_STATE) -> dict[str, BaseEstimator]`:
268	  - `"baseline"`: `DummyClassifier(strategy="most_frequent")`. This is the floor any real model must beat.
269	  - `"logistic_regression"`: `LogisticRegression(max_iter=1000, class_weight="balanced", random_state=random_state)`.
270	  - `"random_forest"`: `RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=random_state, n_jobs=-1)`.
271	  - (Optional) `"hist_gradient_boosting"`: `HistGradientBoostingClassifier(random_state=random_state)`.
272	- `build_pipeline(preprocessor: ColumnTransformer, model: BaseEstimator) -> Pipeline`: `Pipeline([("preprocess", clone(preprocessor)), ("model", model)])`. Each candidate gets its own clone, so nothing fitted is shared between candidates.
273	- `train_model(pipeline: Pipeline, X_train: pd.DataFrame, y_train: pd.Series) -> Pipeline`: fits it and returns it.
274	- `score_on_validation(pipeline, X_val, y_val) -> dict[str, float]`: uses `compute_metrics` from `evaluation.py` (written in this step, so that Steps 6 and 7 use the same metric code).
275	- `select_best_model(results: dict[str, dict[str, float]], metric: str = PRIMARY_METRIC) -> str`: the name with the highest validation score. Ties go to the simpler model (the order in `get_candidate_models`).
276	- `refit_final_model(name, preprocessor, X_train_val, y_train_val) -> Pipeline`: refits the chosen model on **train + validation** years (**Assumption A13**). The test year is still not used.
277	- `save_model(pipeline: Pipeline, path: Path = RESULTS_DIR / "model.joblib") -> None`.
278	- If the validation set is empty (only 2 years), selection uses `TimeSeriesSplit`-style folds over the training **years** in chronological order (train on earlier years, score on the next). It never shuffles. If there is only one training year, the stronger model is chosen by default and a warning is logged.
279	- Hyperparameter tuning is optional and small (e.g. `C` for logistic regression, `max_depth` for the forest). If it's done, it uses `GridSearchCV(..., cv=PredefinedSplit(...))` with the validation year as the only fold, never random CV.
280	- `main.py` trains every candidate, logs a validation table (model × metrics), selects and refits the best model, and saves it.
281	
282	**Files created/changed:** `src/models.py` (new), `src/evaluation.py` (new: `compute_metrics` only), `src/main.py`, `src/config.py` (`PRIMARY_METRIC`).
283	
284	**Data split / leakage notes:** Each pipeline is fitted with training rows only (or train + validation for the final refit), so the preprocessing is refitted together with the model and never sees the test year (guard 3). The model is chosen on validation only, and test metrics are **not** computed in this step (guard 7). Every randomized estimator gets `random_state=RANDOM_STATE`.
285	
286	**How it will be tested** (`tests/test_step6_models.py`, on a small synthetic dataset spread over 3–4 years with a learnable signal):
287	- `get_candidate_models` includes a `DummyClassifier` baseline and at least one non-dummy model. Every estimator that has a `random_state` parameter has it set to 42.
288	- Training the same pipeline twice gives identical predictions (reproducible).
289	- After `train_model`, the fitted preprocessor's statistics equal the training-only statistics. A spy or mock (e.g. wrapping `fit`) shows that no test-year rows were passed to any `fit` call.
290	- On data with a clear signal, the stronger model beats the baseline on the validation primary metric.
291	- `select_best_model` picks the highest score and handles ties as specified.
292	- `refit_final_model` is fitted on train + val rows only (the row count is checked), and never on test rows.
293	- `save_model` writes a file that can be loaded with `joblib.load` and gives the same predictions.
294	
295	**Done when:** At least two models (baseline + stronger) are trained with a fixed seed, the validation results are logged, one model is chosen by the primary metric on validation, the final model is saved, and the Step 6 tests pass.
296	
297	---
298	
299	## Step 7: Evaluation on the held-out test year(s) and results report
300	
301	**Goal:** Evaluate the frozen final model, and the baseline for comparison, exactly once on the test year(s), and write the metrics and a readable report.
302	
303	**Approach** (`src/evaluation.py`):
304	- `compute_metrics(y_true: pd.Series, y_pred: np.ndarray, y_score: np.ndarray | None = None) -> dict[str, float]`: accuracy, precision / recall / F1 for the positive class (`zero_division=0`), macro-F1 and ROC-AUC (only when `y_score` is given and both classes are in `y_true`; otherwise `NaN` with a warning) (A10).
305	- `confusion(y_true, y_pred) -> pd.DataFrame`: a confusion matrix labeled with class names.
306	- `evaluate_on_test(pipeline: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> dict[str, float]`: calls `predict` and `predict_proba` only (no fitting).
307	- `evaluate_per_year(pipeline, test_df: pd.DataFrame) -> dict[int, dict[str, float]]`: metrics for each test year when there's more than one.
308	- `write_results(results: dict, path: Path = RESULTS_DIR / "metrics.json") -> None` and `write_report(results: dict, path: Path = RESULTS_DIR / "evaluation_report.md") -> None`. The report contains the years in each split, the row counts and class balance per split, the validation table from Step 6, the chosen model, the test metrics for the chosen model **and** the baseline, the confusion matrix, `RANDOM_STATE`, and a short note on limitations (e.g. a single test year).
309	- `main.py` finishes by evaluating the saved final model and the baseline on the test split, writing both files and logging a one-line summary. `RESULTS_DIR` is created with `mkdir(parents=True, exist_ok=True)`.
310	
311	**Files created/changed:** `src/evaluation.py` (completed), `src/main.py`, and the runtime outputs `results/metrics.json`, `results/evaluation_report.md` and `results/model.joblib` (not committed).
312	
313	**Data split / leakage notes:** This is the **only** step that uses test-year rows, and only through `predict` / `predict_proba` on an already-fitted pipeline. Test metrics are reported but never used to change the model, the features or the hyperparameters (guard 7). If the model is changed after seeing these results, that must be recorded in the process reflection as a threat to validity.
314	
315	**How it will be tested** (`tests/test_step7_evaluation.py`):
316	- `compute_metrics` matches a hand calculation on a tiny example (e.g. `y_true = [1, 0, 1, 1, 0]`, `y_pred = [1, 0, 0, 1, 1]` → accuracy 0.6, precision 2/3, recall 2/3, F1 2/3), and matches the matching `sklearn.metrics` functions.
317	- ROC-AUC is computed from scores or probabilities, not hard predictions. When `y_true` has only one class, it is `NaN` (with a warning), not a crash.
318	- The confusion-matrix counts are correct, and the rows and columns are labeled.
319	- `evaluate_on_test` doesn't fit anything: a pipeline whose `fit` is mocked to raise an error can still be evaluated.
320	- The metrics are computed on the **test** split: using a frame that mixes in training years gives a different result, and `main` passes only test-year rows. For example, check that the years in `metrics.json` equal `TEST_YEARS`.
321	- `write_results` and `write_report` create the files. The JSON has the metric names from A10 for both the chosen model and the baseline. The report names the train, val and test years, and they don't overlap.
322	- (Integration, `tests/test_pipeline_end_to_end.py`) `main()` on a synthetic `tmp_path` data folder (with `DATA_DIR` and `RESULTS_DIR` monkeypatched) runs from start to finish and writes all three output files.
323	
324	**Done when:** `python -m src.main` runs Steps 1–7 from start to finish, the test-year metrics for the chosen model and the baseline are in `results/metrics.json` and `results/evaluation_report.md`, and the Step 7 tests (and the end-to-end test) pass.
325	
326	---
327	
328	## Workflow: build → review → test → decide → fix
329	
330	Each cycle follows `README.md`:
331	
332	1. **Build:** a fresh `builder` session does the step(s) in this plan and commits.
333	2. **Review:** `git diff <commit before the step> HEAD > reviews/stepN.diff`, then a fresh `reviewer` session writes `reviews/stepN_review.md` (it reads only `CLAUDE.md`, `PLAN.md` and the diff, so everything the reviewer needs to judge must be in this plan).
334	3. **Test:** a fresh `tester` session writes `tests/test_stepN_*.py` from `ASSIGNMENT.md`, `CLAUDE.md` and `PLAN.md` (it reads `src/` only for signatures, so the **function names and signatures in this plan are a contract**), runs them, and saves `tests/output/stepN_test_output.txt`.
335	4. **Decide:** the project lead records accepted or rejected, with a reason, for every review finding and every failing test in the Decision log of `reviews/stepN_review.md`.
336	5. **Fix:** a `builder` session gets only the accepted items, fixes them and commits. The builder never edits `tests/`.
337	6. **Re-test:** save to `tests/output/stepN_rerun_test_output.txt`. Repeat steps 5–6 until the tests pass or the remaining failures are logged as rejected.
338	
339	If a signature has to change during building, the Builder notes this in the commit message and the project lead updates this plan **before** the tester session, so the plan and the code stay in sync.
340	
341	### Grouping steps into cycles
342	
343	| Cycle | Steps | Why grouped / not grouped | File names (N) |
344	|-------|-------|---------------------------|----------------|
345	| A | 1 + 2 | Both small, and both about reading files. Labels can't be tested end to end without loading. | `step1_2.diff`, `step1_2_review.md`, `step1_2_test_output.txt` |
346	| B | 3 | Separate: validation depends on the `CLAUDE.md` table and has its own failure modes. | `step3` |
347	| C | 4 + 5 | Together they form the leakage boundary (year split + train-only fitting). Reviewing them in one diff makes it easier to check the guards end to end. | `step4_5` |
348	| D | 6 | Separate: model choice and seeds need a focused review. | `step6` |
349	| E | 7 | Separate: metric correctness and the end-to-end run. | `step7` |
350	
351	The `stepA_B` naming for grouped cycles is a proposal (**Assumption A14**). The tests keep one file per step (`tests/test_step1_loading.py`, `tests/test_step2_labels.py`, and so on), even when the steps are grouped. Steps 4 and 5 may instead be done as separate cycles if the Step 4 diff turns out to be large.
352	
353	---
354	
355	## Open questions
356	
357	These must be answered (preferably in `CLAUDE.md`) before or during the step named. Each answer replaces the matching assumption.
358	
359	1. **Data location and format (Step 1, A3):** Is the path `data/`? Are the files CSV, with a header row? Are they in subfolders? Is the data committed or gitignored? What is the source, and what does one row represent?
360	2. **Years (Steps 3–4, A9):** Which years exist? Which are train, validation and test? Is a validation year wanted at all, or should model selection use time-ordered folds within the training years?
361	3. **Expected rows and columns per year (Step 3):** The `CLAUDE.md` table is TODO. Is the column count before or after dropping the ID column? (This plan assumes **after**, as the `CLAUDE.md` table header says.)
362	4. **File-name pattern (Step 2, A4):** What is the exact pattern? Is `<year>_<label>.csv` correct, or is it e.g. `<label>_<year>`, or does it have extra parts? Is the label case-sensitive?
363	5. **Label values (Steps 2, 6, A5, A6):** What is the full list of valid labels? Which one is the positive class? Is the task binary or multiclass? Does each file hold exactly one class, or can a file hold rows of several classes (in which case the label would also be inside the file)?
364	6. **Metrics (Steps 6–7, A10):** Which metrics does the assignment require, and which is primary? If the task is multiclass, which averaging (macro or weighted)?
365	7. **First column (Step 1, A7):** Is it always the first column in every year's file, and does it have a consistent name? Could any other column also be an ID or a row number that should be dropped?
366	8. **Column consistency across years (Step 3, A8):** If the columns differ between years (added, removed or renamed), should we use only the shared columns, or fail?
367	9. **Name clashes (Step 2):** Can a data file already contain a column called `label`, `year` or `source_file`? If yes, what should be renamed?
368	10. **Cross-year duplicates (Step 3, guard 8):** If test-year rows are exact copies of training rows, should they be removed, or only reported?
369	11. **Final refit (Step 6, A13):** Should the final model be refitted on train + validation, or trained on the training years only?
370	12. **Missing-column threshold (Step 5, A12):** Is dropping columns that are more than 50 % missing (decided on train) acceptable?
371	13. **Environment (A1, A2):** Which Python version? Is `python -m src.main` the confirmed entry point? Are there any required or banned libraries (e.g. only scikit-learn)?
372	14. **Outputs (Step 7, A11):** Is `results/` the right place for outputs, and should it be added to `.gitignore`? (This needs approval, because this task may only edit `PLAN.md`.) Is a specific report format required by `ASSIGNMENT.md`? (`ASSIGNMENT.md` doesn't exist in the repository yet.)
373	15. **Cycle file naming (A14):** Is `stepA_B` acceptable for the diff, review and test-output files of grouped cycles?
374	
````

## Assistant (2026-10-28T20:59:03.471Z)

Now I'll write the review.

### Tool call: Write (2026-10-28T21:00:03.943Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step0_plan_review.md",
  "content": "# Step 0 Review\n\n**Summary:** This is a planning review with no diff. I read only `CLAUDE.md` and `PLAN.md`. The plan is strong. It covers Steps 1–7, and each step lists its approach, files, split/leakage notes, tests and a done-criterion. Every guess has an explicit assumption ID (A1–A14) and an open question. The leakage guards are concrete and enforced in code. The main gaps fall into four groups. (a) Several unresolved TODOs fall back to silent defaults instead of failing. (b) Because labels come from file names, any per-file artifact is a label proxy, and nothing guards against it. (c) The no-validation-year fallback, the train + val refit and the hand-off of tuned parameters are underspecified. (d) Some test contracts cannot be written as stated: monkeypatching default arguments, unnamed metric keys, and a missing `ASSIGNMENT.md`. In `CLAUDE.md`, the goal, dataset, labels, split, metrics, Python version and entry point are still TODO, as expected. The conventions section and the run commands are present.\n\n## Findings\n| ID | Severity | Category | File:line | Problem | Suggested fix |\n|----|----------|----------|-----------|---------|---------------|\n| R1 | High | Leakage / Plan | PLAN.md:113, 147, 213, 53 (A6, A9) | Unresolved TODOs fall back to silent defaults. If `POSITIVE_LABEL` is still `None`, `split_features_target` maps every row to `0` (\"1 for POSITIVE_LABEL, 0 otherwise\"), and the pipeline trains and reports on a single-class target without crashing. If the task turns out to be multiclass, the same rule silently collapses it to one-vs-rest. An empty `VALID_LABELS` only logs a warning (line 147), and with `*_YEARS = None` the A9 split is applied silently. Results produced this way look valid but are wrong. | Add a fail-fast gate: before Step 4 runs, raise if `POSITIVE_LABEL is None`, if `VALID_LABELS` is empty, if `POSITIVE_LABEL not in VALID_LABELS`, or if the observed labels are not exactly the 2 valid labels (A6). Log at WARNING level when rule A9 is used instead of configured years, and write \"split source: rule A9 / config\" into the report. Add a Step 4 test: `POSITIVE_LABEL=None` raises. |\n| R2 | High | Leakage | PLAN.md: Leakage guards (lines 62–71); Step 3, line 180 | Each file holds one label (A5), so **any per-file difference is a perfect label proxy**. Examples: a different missing-value marker (`\"?\"` in one file only), a dtype or format difference, a different column order, a column that is constant within each file, or a file-specific missingness pattern. `check_column_consistency` compares **years**, not the files within a year, and no guard looks for per-file artifacts. The ID drop and the exclusion of `source_file` do not cover this. | Run the consistency checks (column names/order, broad dtype, missing-value markers) **per source file**, not just per year. In Step 3, add a check that warns about any feature that is constant within each file but differs between files, or that perfectly separates the label files of a training year. Add a test with a planted per-file artifact. Mention in the report that near-perfect validation scores must be investigated. |\n| R3 | Medium | Bug / Plan | PLAN.md:176 (Step 3), 238 (Step 5) | Numbers stored as strings and `\"?\"` missing markers only produce a warning in Step 3, and no step cleans them. Step 5's `get_feature_types` would then classify such a column as **categorical** and one-hot encode numeric values. Most test-year values would be unknown and become all-zero vectors. | Add an explicit cleaning rule: `NA_VALUES` in `config.py` passed to `read_csv`, plus `pd.to_numeric` coercion for columns that `CLAUDE.md`/A-assumptions declare numeric. Decide which columns are numeric from the training years or the documentation, not from the test year. Add a Step 1/5 test for it. |\n| R4 | Medium | Leakage / Plan | PLAN.md:53 vs 278 (Step 6) | The no-validation-year fallback doesn't hold together. Under rule A9, \"fewer than 3 years\" means exactly 2 years, which leaves **one** training year, so \"folds over the training years\" (line 278) can never apply. Line 53 says selection \"falls back to the training years only\", which reads as scoring on the training data itself. If `TimeSeriesSplit` is used literally, it splits by **row position**. Rows are concatenated file by file (sorted, so grouped by year and then label), so folds would cut through years and could contain a single class. \"The stronger model is chosen by default\" doesn't say whether that means LR or RF. | Simplest fix: require ≥ 3 years, or explicit `VAL_YEARS` in config, and drop the fallback. Otherwise, specify a year-grouped forward split explicitly (a generator over sorted `YEAR_COLUMN` values, train on years < y and score on year y), name the default model (e.g. `logistic_regression`), and fix line 53 to match. |\n| R5 | Medium | Leakage / Plan | CLAUDE.md:25 vs PLAN.md:66, 276 (A13) | `CLAUDE.md` says \"Fit every preprocessing step on the **training years only**\", but the final refit fits the preprocessor on train + **validation** years. PLAN line 3 says `CLAUDE.md` wins, so this is a direct conflict. Also, `drop_unusable_columns` and `get_feature_types` are decided on train only, while the refit uses train + val, and the plan doesn't say whether that is intended. | Decide on A13 (Open question 11). If the refit stays, update `CLAUDE.md:25` to \"training years (plus validation years for the final refit only); never the test year(s)\". State whether the column drop and feature types are recomputed on train + val for the refit or kept from train. |\n| R6 | Medium | Plan | PLAN.md:276, 279 (Step 6) | `refit_final_model(name, preprocessor, X_train_val, y_train_val)` takes only the model **name**. If hyperparameters were tuned (line 279), the tuned values are lost and the refit uses defaults. The parameters also lack type hints, which goes against the `CLAUDE.md` convention. The plan doesn't say whether the baseline is also refitted on train + val before it is compared in Step 7. | Pass the chosen (tuned) estimator or a `params: dict` and `clone` it. Add type hints. State that the baseline is refitted the same way, so the Step 7 comparison is fair. Add a test that the tuned parameters survive the refit. |\n| R7 | Medium | Testability | PLAN.md:116, 119, 150, 182, 275, 277, 308; tests at 158, 322 | Default arguments such as `data_dir: Path = DATA_DIR`, `path = RESULTS_DIR / ...`, `expected_shapes = EXPECTED_SHAPES` and `metric = PRIMARY_METRIC` are bound **when the function is defined**. A `from config import ...` likewise copies the value at import time. Monkeypatching `config.DATA_DIR`, `RESULTS_DIR` or `VALID_LABELS` (which the Step 2 and end-to-end tests rely on) then has **no effect**, so those tests would read the real `data/` folder and write to the real `results/` folder. | Make the contract explicit: defaults are `None` and are resolved at call time as `config.X`. Modules use `from src import config` and `config.VALID_LABELS`, never `from src.config import VALID_LABELS`. Give `main()` parameters `data_dir: Path | None = None, results_dir: Path | None = None` so the end-to-end test can pass `tmp_path` directly. |\n| R8 | Medium | Testability / Metric | PLAN.md:36 (A10), 275, 304, 321 | The exact metric **key names** and the value of `PRIMARY_METRIC` are never given, and neither is the structure of `metrics.json` (chosen vs. baseline, years, confusion matrix). A tester who reads only the docs can't write \"the JSON has the metric names from A10\" (line 321) or call `select_best_model(results, metric=...)`. | Fix the keys in the plan, e.g. `accuracy, precision, recall, f1, f1_macro, roc_auc` with `PRIMARY_METRIC = \"f1\"`, and the JSON schema, e.g. `{\"split\": {...years...}, \"chosen_model\": str, \"test\": {\"chosen\": {...}, \"baseline\": {...}}, \"confusion_matrix\": [[...]]}`. |\n| R9 | Medium | Plan / Testability | PLAN.md:30 (A4) vs 147, 159, 160 | The A4 regex `[A-Za-z0-9-]+` doesn't allow whitespace, so the Step 2 test \"padded labels are normalized\" can't pass: a padded name raises `ValueError` before normalization happens. The regex also bans underscores, so a plausible label such as `not_bankrupt` would be rejected, and that can't be told apart from the \"extra part\" case (`2019_bankrupt_v2.csv`). An upper-case extension `.CSV` passes the case-insensitive glob on Windows but fails the regex. | Decide the rule and make the tests match: either drop \"padded\" from the test, or strip before matching. Add \"labels with underscores?\" and \"extension case?\" to Open question 4. Normalize `VALID_LABELS`/`POSITIVE_LABEL` to lower case in `config.py` too, so the comparisons match. |\n| R10 | Medium | Plan / Consistency | PLAN.md:178 vs 304, 317 | Step 3 says a single class in the test year \"is an **error** later (Step 7 needs both classes)\", but Step 7 says ROC-AUC becomes `NaN` with a warning, and the tests expect no crash. The plan doesn't say which function raises the error, or when. | Pick one rule. Suggested: a single class in the test year is a hard error in `main` after the split (precision, recall and F1 for the positive class are also meaningless then), and `compute_metrics` keeps the NaN behavior for robustness. Name the function and add a test. |\n| R11 | Medium | Testability / Consistency | PLAN.md:334, 372; CLAUDE.md:33 | The tester derives tests from `ASSIGNMENT.md`, which `CLAUDE.md` lists in the layout, but PLAN line 372 says it doesn't exist yet. The required metrics, report format and years may only be in that file. | Add `ASSIGNMENT.md` before the first tester session, or remove it from the tester's inputs until it exists. |\n| R12 | Medium | Consistency | CLAUDE.md:5 vs PLAN.md:5 | `CLAUDE.md` says to fill in the TODO sections \"before coding starts\". `PLAN.md` plans to code on assumptions. The two governance rules conflict, and neither says which TODOs **block** which step. | Add a short \"blocking TODOs\" table. For example: label pattern and values block Step 2's strict mode, positive class and years block Step 4, the shape table blocks Step 3's strict real-data checks, and metrics block Step 6. Reword `CLAUDE.md:5` to match. |\n| R13 | Low | Consistency | PLAN.md:98, 181, 274 | The dependency diagram doesn't match the plan. `models` imports `compute_metrics` from `evaluation` (line 274), but the diagram has `models ← evaluation`, meaning evaluation depends on models. `find_cross_year_duplicates` (Step 3, `validation`) needs train and test years, which are only resolved in Step 4 (`splitting`). | Correct the diagram, e.g. `evaluation` (metrics) ← `models`. Call the duplicate check from `main` after `resolve_year_split`, or move it to `splitting.py`. |\n| R14 | Low | Leakage / Clarity | PLAN.md:70 (guard 7) vs 172–182, 366 | Guard 7 says test data is \"first touched in Step 7\", but Step 3 reads test-year features and **labels** (class counts, NaNs, dtypes, duplicates) and logs them. Open question 8 (\"use only shared columns\") would choose the feature set using the test year's columns. Both are usually acceptable at the schema level, but the guard as written is false. | Reword guard 7 so it lists what is allowed (read-only schema and row-count checks, and logging) and what is not (any choice of features, thresholds, columns or models that depends on test-year values or labels). Say explicitly that an intersection of columns across all years is a schema decision and must be recorded. |\n| R15 | Low | Consistency | PLAN.md:333, 343–351 (A14); reviewer.md | Grouped cycles use `step1_2.diff`, `step1_2_review.md` and `step1_2_test_output.txt`, while reviewer.md, the workflow (lines 333–337) and `CLAUDE.md:38–39` all assume a single step number `N` (`# Step N Review`). The proposal name `stepA_B` also clashes with the cycle letters A–E in the same table. Step 0 (this planning review) isn't in the convention at all. | Confirm A14 and update `reviewer.md`, `CLAUDE.md` and the workflow text to allow `N` = `1_2` (and `0` for the plan review), or run one cycle per step. Rename the placeholder from `stepA_B` to `stepX_Y` so it isn't confused with the cycle letters. |\n| R16 | Low | Consistency | PLAN.md:37 (A11), 92, 124, 372; CLAUDE.md:28–41 | A11 says `results/` \"is not committed\", but nothing ensures that until `.gitignore` is changed, and that change is deferred to the lead. Line 372's \"(this task may only edit `PLAN.md`)\" is left over from the planning task and will confuse the Builder. The `CLAUDE.md` layout leaves out `results/`, `requirements.txt` and `.gitignore`, and `data/` committed vs. ignored is still TODO. | Decide now and record it in the Decision log: add `results/` (and `data/` if required) to `.gitignore` in Cycle A. Add `results/` and `requirements.txt` to the `CLAUDE.md` layout. Delete the leftover parenthetical. |\n| R17 | Low | Testability | PLAN.md:320 | \"A frame that mixes in training years gives a different result\" isn't guaranteed: the metrics can coincide. \"Years in `metrics.json` equal `TEST_YEARS`\" fails when `TEST_YEARS is None` (rule A9). | Compare against the **resolved** test years from `resolve_year_split`. Check what `main` passes with a spy on `evaluate_on_test`: every row's `year` must be in the test years. |\n| R18 | Low | Testability | PLAN.md:289 | The spy test on `train_model` only sees what the test itself passes in, so it can't detect a leak in `main`. Leaks happen where the splits are wired together. | Move the \"no test-year row reaches any `fit`\" check to the end-to-end test: wrap `Pipeline.fit` (or the `ColumnTransformer` fit), record the `year` values of the indices passed, and assert they are within train (or train + val for the refit). Keep `year` recoverable through the index. |\n| R19 | Low | Testability | PLAN.md:251 | \"A column has median 1 and mean 0 / std 1\" is ambiguous. `StandardScaler.mean_` is also computed **after** median imputation, so a hand calculation that ignores the imputation gives the wrong number. | Give a concrete example, e.g. train `[0, 1, NaN, 3]` gives median 1, and after imputation `[0, 1, 1, 3]` the mean is 1.25, with the expected `scale_`. |\n| R20 | Low | Metric | PLAN.md:316 (worked example) | I checked the example by hand. With `y_true=[1,0,1,1,0]` and `y_pred=[1,0,0,1,1]`: TP=2, FN=1, FP=1, TN=1, so accuracy 0.6, precision 2/3, recall 2/3 and F1 2/3 are **correct**. The example doesn't give the macro-F1 or the confusion matrix, even though both are required metrics. | Add the expected values: F1 for class 0 is 0.5, so **macro-F1 = 7/12 ≈ 0.5833**. The confusion matrix with rows = true [0, 1] and columns = predicted [0, 1] is `[[1, 1], [1, 2]]`. Add a tiny ROC-AUC example with scores, e.g. `y_true=[0,0,1,1]`, `y_score=[0.1,0.4,0.35,0.8]` gives AUC 0.75. |\n| R21 | Low | Metric | PLAN.md:36, 268–271, 275 | Positive-class F1 as the primary metric fits possible imbalance and is computed on the right splits (validation for selection, test once). Three smaller issues: (a) the `DummyClassifier` baseline is in the selection pool, and if every F1 is 0 the tie-break picks the baseline as the \"chosen\" model. (b) The optional HGB model has no `class_weight`, so a threshold-dependent F1 comparison is biased against it. (c) A `NaN` ROC-AUC is written to JSON as the non-standard token `NaN`. | Exclude the baseline from `select_best_model` (it's reported for comparison only). Give HGB `class_weight=\"balanced\"` (sklearn ≥ 1.2) or drop it. Serialize NaN as `null`. |\n| R22 | Low | Clarity | PLAN.md:176, 243 | The thresholds are undefined: \"almost all numeric\" (the dtype warning) and \"constant\" (the drop rule; does that ignore NaNs?). A tester can't write the boundary tests. | Define them, e.g. ≥ 95 % of non-null values parse with `pd.to_numeric`, and constant means `nunique(dropna=True) <= 1`, both in `config.py`. |\n| R23 | Low | Clarity / Over-engineering | PLAN.md:148, 271, 278–279, 307 | For a course project, several pieces add surface without much value: the `extract_year`/`extract_label` wrappers, `evaluate_per_year` (A9 always gives one test year), the optional HGB model, optional tuning, and the forward-fold fallback (see R4). Each adds signatures that the tester must treat as a contract. | Drop or clearly mark them \"not in contract\" unless `ASSIGNMENT.md` asks for them. That keeps the tester's contract small and stable. |\n\nNo category is empty. There are findings for Leakage, Metric, Testability, Consistency, Clarity and Plan.\n\n**Verdict:** Approve with fixes. Resolve R1, R2, R7 and R8 (and decide R4, R5 and R12) before Cycle A starts. The rest can be fixed in `PLAN.md` before the step they affect.\n\n## Decision log\n_Filled in by the project lead, not the reviewer._\n| ID | Source | Decision | Reason |\n|----|--------|----------|--------|\n"
}
```

### Tool result (2026-10-28T21:00:04.091Z)

```
File created successfully at: C:\Users\micha\IT348_Project2\reviews\step0_plan_review.md (file state is current in your context — no need to Read it back)
```

### Tool call: SubagentHandback (2026-10-28T21:00:19.234Z)

```
{
  "message": "I reviewed `CLAUDE.md` and `PLAN.md` for Step 0 and wrote the report to C:\\Users\\micha\\IT348_Project2\\reviews\\step0_plan_review.md. It has 23 findings (R1–R23) and the verdict is **Approve with fixes**. I opened no other file, ran no commands and changed no code, and the Decision log is left empty.\n\nThe plan itself is good: every step has its approach, files, leakage notes, tests and a done-criterion, guesses are marked as assumptions A1–A14, and the leakage guards are enforced in code. As expected, the goal, dataset, labels, split, metrics, Python version and entry point are still TODO in `CLAUDE.md`.\n\n**High (2)**\n- **R1, unfinished settings fail silently:** if `POSITIVE_LABEL` is still `None`, every row's target becomes 0 and the pipeline still runs. A multiclass task would silently become one-vs-rest. An empty `VALID_LABELS` only gives a warning, and when no years are set the A9 split is applied without notice. Fix: stop with an error before Step 4, and say in the log and report which split rule was used.\n- **R2, file artifacts can leak the label:** each file holds one label, so any difference between files gives the label away. Examples are a `\"?\"` missing marker used in one file only, a different dtype or column order, or a column that is constant within each file. `check_column_consistency` compares years, not files. Fix: run the checks per file and add a test with a planted per-file artifact.\n\n**Medium (10)**\n- **R3:** numbers stored as strings, or `\"?\"`, are never cleaned, so Step 5 would one-hot encode numeric columns.\n- **R4:** the fallback when there is no validation year doesn't work. Under rule A9, 2 years leaves only one training year, and `TimeSeriesSplit` used as-is splits by row position, which can produce folds with one class.\n- **R5:** the refit on train + validation contradicts `CLAUDE.md:25` (\"fit on the training years only\"), and the plan says `CLAUDE.md` wins.\n- **R6:** `refit_final_model` takes only the model name, so tuned hyperparameters are lost. It also lacks type hints, and the plan doesn't say whether the baseline is refitted too.\n- **R7:** default arguments like `= DATA_DIR` are fixed when the function is defined, and `from config import` copies values at import time. The monkeypatching that the Step 2 and end-to-end tests rely on would have no effect.\n- **R8:** the exact metric key names, the value of `PRIMARY_METRIC` and the layout of `metrics.json` are never given, so the tester can't write those tests.\n- **R9:** the A4 regex doesn't allow whitespace, so the \"padded labels are normalized\" test can't pass. It also rejects labels with underscores such as `not_bankrupt`, and an upper-case `.CSV` extension.\n- **R10:** Step 3 says a single-class test year is an error, while Step 7 says ROC-AUC becomes NaN with a warning.\n- **R11:** the tester's input `ASSIGNMENT.md` doesn't exist yet.\n- **R12:** `CLAUDE.md` says to fill in the TODOs before coding, but `PLAN.md` codes on assumptions, and neither says which TODOs block which step.\n\n**Low (11)**\n- **R13:** the dependency diagram is wrong (models depends on evaluation, not the reverse), and the Step 3 duplicate check needs the years that are only resolved in Step 4.\n- **R14:** guard 7 says the test year is first touched in Step 7, but Step 3 already reads and logs its labels and statistics.\n- **R15:** cycle names like `step1_2` clash with the `stepN` convention in reviewer.md, and Step 0 isn't covered.\n- **R16:** nothing actually keeps `results/` out of git yet. The plan also has a leftover note from the planning task, and the `CLAUDE.md` layout is missing `results/` and `requirements.txt`.\n- **R17–R19:** some tests are weak or ambiguous, and there is a spy test that can't catch a leak in `main`.\n- **R20:** I checked the Step 7 worked example by hand and it is correct (TP=2, FP=1, FN=1, TN=1, so accuracy 0.6, and precision, recall and F1 are all 2/3). I suggested adding the expected macro-F1 (7/12 ≈ 0.583), the confusion matrix `[[1,1],[1,2]]` and an ROC-AUC example.\n- **R21:** the baseline can be picked as the \"best\" model, the optional HistGradientBoosting model has no class weighting, and NaN is written into the JSON file.\n- **R22:** the thresholds for \"almost all numeric\" and \"constant column\" are undefined.\n- **R23:** some parts (helper wrappers, per-year evaluation, the fallback folds) add complexity a course project doesn't need.\n\nBefore Cycle A, R1, R2, R7 and R8 should be fixed and R4, R5 and R12 decided."
}
```

### Tool result (2026-10-28T21:00:19.938Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
