# Session 24: Reviewer, Step 4 (classifiers)

_Exported from `agent-a544f22400e46952d.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-11-01T19:48:39.907Z)

The project root is C:\Users\micha\IT348_Project2 (Windows; Bash and PowerShell available). This is a fresh session. Your instructions follow.

You are the REVIEWER agent for Project 2 (Android malware classification under data drift).

You review work done by a separate builder agent. You have not seen the builder's conversation, and you must not look for it.

## Your task: review Step 4, Apply Machine Learning Classifiers

Read only: AGENTS.md, PLAN.md, and the code changes in .harness/diffs/step4_diff.patch (the diff from step4-start to the latest commit). You may open the changed files in src/ for context.

Do NOT open docs/, transcripts/, tests/, or other files in reviews/. They contain explanations that would bias your review.

Look in particular at:
- Are at least two scikit-learn classifiers implemented?
- Is random_state set so results are reproducible?
- Are hyperparameters and class imbalance handled sensibly?

Also look for bugs, anything that does not match ASSIGNMENT.md or PLAN.md, unclear code, and missing error handling.

## Output

1. Create reviews/step4_review.md by copying templates/review_report.md, and fill in the step number and title at the top.
2. Fill in the Comments table: one numbered row per issue, with severity (High, Medium, Low), location (file and line or function), the issue, and a suggested fix.
3. Leave the Decision log table empty. The student fills it in.
4. Do not edit any code or other files.
5. Commit only reviews/step4_review.md with a message starting with [reviewer], e.g., "[reviewer] Step 4 review".

Be specific and honest. Report only real problems; do not pad the list. If you are unsure, say so in the comment.

This session's transcript will be saved as transcripts/24_2026-11-01_reviewer_step4.md.

Note: a git commit-msg hook enforces the role tag; end the commit message with the line: Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

## User (2026-11-01T19:48:39.929Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

### Tool call: Read (2026-11-01T19:48:41.354Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\.harness\\diffs\\step4_diff.patch"
}
```

### Tool result (2026-11-01T19:48:41.401Z)

```
1	diff --git a/src/main.py b/src/main.py
2	index 55bd56e..6ffaead 100644
3	--- a/src/main.py
4	+++ b/src/main.py
5	@@ -1,7 +1,8 @@
6	 """Entry point: ``python -m src.main``.
7	 
8	 Runs the project steps in order. So far Step 1 (Prepare the Data),
9	-Step 2 (Handle Data Drift) and Step 3 (Preprocess Data) are implemented.
10	+Step 2 (Handle Data Drift), Step 3 (Preprocess Data) and Step 4 (Apply
11	+Machine Learning Classifiers) are implemented.
12	 
13	 Usage::
14	 
15	@@ -17,6 +18,7 @@ import time
16	 from pathlib import Path
17	 
18	 import pandas as pd
19	+from sklearn.pipeline import Pipeline
20	 
21	 from src import config
22	 from src.data_loading import (
23	@@ -34,9 +36,13 @@ from src.drift import (
24	     tested_feature_mask,
25	     top_drifting_features,
26	 )
27	+from src.models import get_classifiers, train_classifiers
28	 from src.preprocessing import (
29	+    MODEL_STEP,
30	+    SCALER_STEP,
31	     assert_disjoint_years,
32	     build_model_inputs,
33	+    format_years,
34	     split_by_year,
35	     summarize_split,
36	 )
37	@@ -107,6 +113,16 @@ def main(
38	     # are reused by Steps 5-6 instead of being cast again (review comment 1).
39	     X_train, y_train, X_test, y_test = build_model_inputs(train_df, test_df)
40	 
41	+    # --- Step 4: Apply Machine Learning Classifiers --------------------------
42	+    # Train Logistic Regression and Random Forest, each in its own
43	+    # StandardScaler + model Pipeline, on the training years only (guard 1 is
44	+    # re-checked first). The fitted pipelines stay in memory for Steps 5-6.
45	+    assert_disjoint_years(config.TRAIN_YEARS, config.TEST_YEARS)
46	+    models = run_training(
47	+        X_train, y_train, results_dir, train_years=config.TRAIN_YEARS
48	+    )
49	+    logger.info("Step 4: %d fitted pipelines ready: %s", len(models), list(models))
50	+
51	 
52	 
53	 # Rows per year for the year x year matrix. 3,000 is the size of the smallest
54	@@ -258,6 +274,58 @@ def run_preprocessing(
55	     return train_df, test_df
56	 
57	 
58	+def run_training(
59	+    X_train: pd.DataFrame,
60	+    y_train: pd.Series,
61	+    results_dir: Path,
62	+    train_years: tuple[int, ...] = config.TRAIN_YEARS,
63	+) -> dict[str, Pipeline]:
64	+    """Step 4: train every classifier from ``get_classifiers`` on the training rows.
65	+
66	+    Each classifier is fitted with ``train_classifiers`` (one at a time, so
67	+    its fit time can be recorded). Writes ``step4_training_summary.csv`` to
68	+    ``results_dir`` (one row per classifier: training years, rows, features,
69	+    fit time, scaler rows seen, iterations for Logistic Regression) and
70	+    returns the fitted pipelines keyed by classifier name.
71	+    """
72	+    models: dict[str, Pipeline] = {}
73	+    rows = []
74	+    for name, classifier in get_classifiers().items():
75	+        # Fit this classifier's own pipeline on the training rows only.
76	+        start = time.perf_counter()
77	+        models.update(train_classifiers({name: classifier}, X_train, y_train))
78	+        fit_seconds = time.perf_counter() - start
79	+
80	+        # Record what was fitted: the scaler must have seen exactly the
81	+        # training rows, and Logistic Regression's iteration count shows
82	+        # whether lbfgs converged before max_iter.
83	+        pipeline = models[name]
84	+        model = pipeline.named_steps[MODEL_STEP]
85	+        n_iter = getattr(model, "n_iter_", None)
86	+        max_iter = getattr(model, "max_iter", None)
87	+        rows.append({
88	+            "classifier": name,
89	+            "estimator": type(model).__name__,
90	+            "train_years": format_years(train_years),
91	+            "n_rows": int(X_train.shape[0]),
92	+            "n_features": int(X_train.shape[1]),
93	+            "scaler_n_samples_seen": int(pipeline.named_steps[SCALER_STEP].n_samples_seen_),
94	+            "fit_seconds": round(fit_seconds, 2),
95	+            "n_iter": int(max(n_iter)) if n_iter is not None else None,
96	+            "max_iter": max_iter,
97	+        })
98	+
99	+    summary = pd.DataFrame(rows)
100	+    # Nullable integers: only Logistic Regression has iteration counts.
101	+    summary[["n_iter", "max_iter"]] = summary[["n_iter", "max_iter"]].astype("Int64")
102	+    logger.info("Step 4 training summary:\n%s", summary.to_string(index=False))
103	+    results_dir.mkdir(parents=True, exist_ok=True)
104	+    summary_path = results_dir / "step4_training_summary.csv"
105	+    summary.to_csv(summary_path, index=False)
106	+    logger.info("Saved %s", summary_path)
107	+    return models
108	+
109	+
110	 def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
111	     """Parse the command-line options of ``python -m src.main``."""
112	     parser = argparse.ArgumentParser(
113	diff --git a/src/models.py b/src/models.py
114	new file mode 100644
115	index 0000000..63a2980
116	--- /dev/null
117	+++ b/src/models.py
118	@@ -0,0 +1,115 @@
119	+"""Step 4: Apply Machine Learning Classifiers.
120	+
121	+Defines the classifiers and trains each one inside its own
122	+``StandardScaler`` + model ``Pipeline`` (``preprocessing.make_pipeline``).
123	+
124	+- ``logistic_regression``: a fast, linear, interpretable baseline that
125	+  benefits from the scaling.
126	+- ``random_forest``: a non-linear ensemble of trees that handles sparse,
127	+  heavy-tailed count features well.
128	+
129	+The hyperparameters are fixed (no tuning), so the test years can never
130	+influence them. Training only ever sees the rows passed as ``X_train``;
131	+evaluation on the test years belongs to Steps 5-6.
132	+"""
133	+
134	+from __future__ import annotations
135	+
136	+import logging
137	+import time
138	+from collections.abc import Mapping
139	+
140	+import pandas as pd
141	+from sklearn.base import BaseEstimator
142	+from sklearn.dummy import DummyClassifier
143	+from sklearn.ensemble import RandomForestClassifier
144	+from sklearn.linear_model import LogisticRegression
145	+from sklearn.pipeline import Pipeline
146	+
147	+from src.config import RANDOM_STATE
148	+from src.preprocessing import make_pipeline
149	+
150	+logger = logging.getLogger(__name__)
151	+
152	+# Names of the classifiers (keys of get_classifiers and train_classifiers).
153	+LOGISTIC_REGRESSION = "logistic_regression"
154	+RANDOM_FOREST = "random_forest"
155	+DUMMY = "dummy"
156	+
157	+
158	+def get_classifiers(
159	+    random_state: int = RANDOM_STATE,
160	+    include_dummy: bool = False,
161	+) -> dict[str, BaseEstimator]:
162	+    """Return the unfitted classifiers for Step 4, keyed by name.
163	+
164	+    Args:
165	+        random_state: seed for every estimator that uses randomness.
166	+        include_dummy: also return a ``DummyClassifier(strategy="most_frequent")``
167	+            as a reference floor. It is not one of the two real classifiers.
168	+
169	+    ``class_weight="balanced"`` has no effect on the balanced default split,
170	+    but keeps the models correct if a Step 7 training window is imbalanced.
171	+    """
172	+    classifiers: dict[str, BaseEstimator] = {
173	+        # Linear baseline. lbfgs with L2 (C=1.0) on standardized features;
174	+        # max_iter=1000 leaves room for convergence on 1,848 features.
175	+        LOGISTIC_REGRESSION: LogisticRegression(
176	+            max_iter=1000,
177	+            class_weight="balanced",
178	+            random_state=random_state,
179	+        ),
180	+        # Non-linear ensemble: 100 fully grown trees, all CPU cores.
181	+        RANDOM_FOREST: RandomForestClassifier(
182	+            n_estimators=100,
183	+            class_weight="balanced",
184	+            n_jobs=-1,
185	+            random_state=random_state,
186	+        ),
187	+    }
188	+    if include_dummy:
189	+        # Reference floor only (always predicts the most frequent class).
190	+        classifiers[DUMMY] = DummyClassifier(strategy="most_frequent")
191	+    return classifiers
192	+
193	+
194	+def train_classifiers(
195	+    classifiers: Mapping[str, BaseEstimator],
196	+    X_train: pd.DataFrame,
197	+    y_train: pd.Series,
198	+) -> dict[str, Pipeline]:
199	+    """Fit one ``StandardScaler`` + classifier pipeline per classifier.
200	+
201	+    Each classifier is cloned into a new pipeline (``make_pipeline``), so the
202	+    estimators in ``classifiers`` stay unfitted and no two pipelines share a
203	+    scaler. ``fit`` is called only with ``X_train``/``y_train`` (leakage
204	+    guard 3). The fit time of each pipeline is logged.
205	+
206	+    Returns:
207	+        The fitted pipelines, keyed by the same names as ``classifiers``.
208	+
209	+    Raises:
210	+        ValueError: if ``classifiers`` is empty or ``X_train`` and ``y_train``
211	+            have different lengths.
212	+    """
213	+    if not classifiers:
214	+        raise ValueError("classifiers must not be empty")
215	+    if len(X_train) != len(y_train):
216	+        raise ValueError(
217	+            f"X_train has {len(X_train)} rows but y_train has {len(y_train)}"
218	+        )
219	+
220	+    fitted: dict[str, Pipeline] = {}
221	+    for name, classifier in classifiers.items():
222	+        # New pipeline (unfitted scaler + clone of the classifier), fitted on
223	+        # the training rows only.
224	+        pipeline = make_pipeline(classifier)
225	+        start = time.perf_counter()
226	+        pipeline.fit(X_train, y_train)
227	+        elapsed = time.perf_counter() - start
228	+        logger.info(
229	+            "Step 4: trained %s on %d rows x %d features in %.1f s",
230	+            name, X_train.shape[0], X_train.shape[1], elapsed,
231	+        )
232	+        fitted[name] = pipeline
233	+    return fitted
234	
```

### Tool call: Read (2026-11-01T19:48:41.756Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md"
}
```

### Tool result (2026-11-01T19:48:42.024Z)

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
232	- **`run_training(X_train, y_train, results_dir, train_years=TRAIN_YEARS) -> dict[str, Pipeline]`** in `src/main.py` runs Step 4: it calls `train_classifiers` once per classifier from `get_classifiers()` (so each fit time can be recorded), and returns the fitted pipelines keyed by name. `main` re-checks guard 1 (`assert_disjoint_years`) before calling it, and keeps the pipelines in memory for Steps 5–6.
233	- **`results/step4_training_summary.csv`**, one row per classifier, with columns `classifier`, `estimator`, `train_years`, `n_rows`, `n_features`, `scaler_n_samples_seen`, `fit_seconds`, `n_iter`, `max_iter` (`n_iter`/`max_iter` only for Logistic Regression; empty otherwise).
234	- **Name constants in `src/models.py`:** `LOGISTIC_REGRESSION = "logistic_regression"`, `RANDOM_FOREST = "random_forest"`, `DUMMY = "dummy"`.
235	- **Input checks:** `train_classifiers` raises `ValueError` if `classifiers` is empty or if `X_train` and `y_train` have different lengths.
236	
237	---
238	
239	## Step 5: Evaluate Classifier Performance
240	
241	**Goal:** Evaluate each classifier on the test data, with **accuracy as the primary metric**, plus precision, recall and F1 for malware = 1. The assignment tasks are "Accuracy Comparison" and "Additional Metrics".
242	
243	**Approach:**
244	- `src/metrics.py` (no project imports, P2):
245	  - `compute_metrics(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, float]`: `accuracy`, `precision`, `recall`, `f1`, with `pos_label=1` and `zero_division=0` (R5).
246	  - `confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]`: `tn`, `fp`, `fn`, `tp`, with `labels=[0, 1]`.
247	- `src/evaluation.py`:
248	  - `evaluate_overall(models: Mapping[str, Pipeline], X_test: pd.DataFrame, y_test: pd.Series) -> pd.DataFrame`: one row per classifier, with the columns `classifier`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`. It calls only `predict`.
249	  - `save_table(df: pd.DataFrame, path: Path) -> None`: writes a CSV and creates the parent folder.
250	- `main` evaluates both models on all of 2017–2021 together and saves `results/step5_overall_metrics.csv`. It also logs the training-set accuracy for reference.
251	- The overall pooled score is weighted toward 2017–2018 (18,000 rows each, vs. 3,000 for 2019–2021). The report notes this and points to Step 6 for the per-year view.
252	
253	**Files created/changed:** `src/metrics.py` (new), `src/evaluation.py` (new), `src/main.py`, `docs/step5_evaluation.md` (a table of accuracy, precision, recall and F1 for each classifier).
254	
255	**Data split / leakage notes:** The test rows go only through `predict` on pipelines that are already fitted. Test results never change the models, features or hyperparameters.
256	
257	**How it will be tested** (`tests/test_step5_evaluation.py`; log in `tests/step5_test_log.md`):
258	- *Synthetic:*
259	  - `compute_metrics([1,0,1,1,0], [1,0,0,1,1])` gives accuracy 0.6, precision 2/3, recall 2/3 and F1 2/3. It matches the `sklearn.metrics` functions with `pos_label=1`.
260	  - Malware (1) is the positive class: swapping the labels changes precision and recall as expected.
261	  - All-wrong predictions do not crash (`zero_division=0`).
262	  - `confusion_counts` is correct.
263	  - `evaluate_overall` does not fit: a pipeline whose `fit` is mocked to raise still evaluates. It has one row per classifier with all the metric columns.
264	  - (Static) `metrics.py` imports nothing from `src`.
265	- *Real data (required if `input_data/` exists; may read `results/step5_overall_metrics.csv` after `python -m src.main`):* `n_rows == 45000` for each classifier, there are at least two classifiers, every metric is in [0, 1], and accuracy is above 0.5.
266	
267	**Done when:** `results/step5_overall_metrics.csv` and the table in `docs/step5_evaluation.md` come from a real run, and the Step 5 tests pass.
268	
269	---
270	
271	## Step 6: Test Data Prediction
272	
273	**Goal:** Predict on the test data with each classifier and break the results down **by year** (2017, 2018, 2019, 2020 and 2021 separately) to show how performance changes as the data drifts. The assignment tasks are "Test Each Classifier" and "Analyze Performance on Drifted Data".
274	
275	**Approach** (`src/evaluation.py`):
276	- `evaluate_per_year(models: Mapping[str, Pipeline], test_df: pd.DataFrame) -> pd.DataFrame`: for each classifier and each year in `test_df`, it runs `split_features_target` and `predict`, then `compute_metrics`. It returns a long table with the columns `classifier`, `year`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`.
277	- `accuracy_by_year_table(per_year: pd.DataFrame) -> pd.DataFrame`: a wide table (rows = years, columns = classifiers, values = accuracy). It is used in the report and in Step 7.
278	- `main` saves `results/step6_per_year_metrics.csv` and `results/step6_accuracy_by_year.csv`. The report relates the per-year drop to the Step 2 drift matrix (as a description only, with no feedback into the models).
279	
280	**Files created/changed:** `src/evaluation.py`, `src/main.py`, `docs/step6_test_results.md` (per-year results for each classifier and how performance changes as the data drifts).
281	
282	**Data split / leakage notes:** These are the same frozen models as in Step 5, trained on 2014–2016. Each test year is scored separately with `predict` only. No year in 2017–2021 is used to fit anything.
283	
284	**How it will be tested** (`tests/test_step6_per_year.py`; log in `tests/step6_test_log.md`):
285	- *Synthetic:*
286	  - `evaluate_per_year` returns one row per (classifier, year), and the years equal the years in `test_df`. Each row's metrics equal `compute_metrics` on that year's rows alone.
287	  - It does not call `fit`.
288	  - A frame that includes a training year produces a row for that year (so `main` must pass only test years). Then check that `main`'s output years are exactly `TEST_YEARS`.
289	  - `accuracy_by_year_table` has the expected shape.
290	- *Real data (required if `input_data/` exists; may read `results/step6_per_year_metrics.csv`):* the years are exactly 2017–2021 for every classifier, with `n_rows` of 18,000, 18,000, 3,000, 3,000 and 3,000. The sum over years equals the Step 5 `n_rows` (45,000). The row-weighted mean of per-year accuracy equals the Step 5 overall accuracy (within 1e-9).
291	
292	**Done when:** The per-year tables come from a real run, `docs/step6_test_results.md` describes the trend over the years, and the Step 6 tests pass.
293	
294	---
295	
296	## Step 7: Sustainable ML Approach
297	
298	**Goal:** Compare a **static** model (trained once on 2014–2016 and never updated) with a **periodically retrained** model, and optionally an **incremental** one, on each year from 2017 to 2021. The assignment tasks are "Periodic Retraining" and "Adaptive Algorithms" (incremental training).
299	
300	**Approach** (`src/sustainable.py`):
301	- `assert_trained_before(train_years: Iterable[int], eval_year: int) -> None`: raises `ValueError` if `train_years` is empty or if `max(train_years) >= eval_year` (guard 8, R4).
302	- `static_evaluation(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], train_years: Sequence[int], eval_years: Sequence[int]) -> pd.DataFrame`: fits each pipeline once on `train_years`, then for each `Y` in `eval_years` calls `assert_trained_before` and evaluates on `Y`.
303	- `periodic_retraining(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], eval_years: Sequence[int], first_train_year: int = 2014, window: int | None = None) -> pd.DataFrame`: for each `Y`, `train_years` are all years from `first_train_year` to `Y − 1` (an **expanding** window), or only the last `window` years before `Y` (a **sliding** window). It calls `assert_trained_before(train_years, Y)`, fits a **new** `make_pipeline(clf)` (a new scaler and model) on those years, and evaluates on `Y`. For `Y = 2017` the expanding window equals the static model.
304	- Optional `incremental_learning(df: pd.DataFrame, initial_train_years: Sequence[int], eval_years: Sequence[int], random_state: int = RANDOM_STATE) -> pd.DataFrame`: uses `StandardScaler.partial_fit` and `SGDClassifier(loss="log_loss", random_state=random_state).partial_fit(classes=[0, 1])` on the initial years. Then for each `Y` it **first** calls `assert_trained_before(seen_years, Y)` and evaluates on `Y`, and **only then** calls `partial_fit` on `Y`. Because each file is a block of one class, the rows of each training year are permuted **within that year** with `np.random.default_rng(random_state)` before `partial_fit`. This never mixes years. `class_weight` is not used here, because `partial_fit` does not support `"balanced"`. A static `SGDClassifier` (fitted only on the initial years) is the matching never-updated baseline.
305	- Every function returns rows with the columns `approach` (`static`, `retrain_expanding`, `retrain_window3`, `incremental`), `classifier`, `eval_year`, `train_years` (as a string, e.g. `"2014-2018"`), `n_train_rows`, `n_eval_rows`, `accuracy`, `precision`, `recall`, `f1`.
306	- `compare_approaches(results: pd.DataFrame) -> pd.DataFrame`: a wide accuracy table (year × approach/classifier), plus the mean accuracy over 2017–2021 per approach.
307	- `main` runs static, expanding retraining and sliding (`window=3`) retraining for both classifiers, and optionally incremental learning. It saves `results/step7_sustainable_results.csv` and `results/step7_comparison.csv`.
308	
309	**Files created/changed:** `src/sustainable.py` (new), `src/main.py`, `docs/step7_sustainable_approach.md` (the approaches tried, the per-year results compared with the static model, and conclusions for the one-page report).
310	
311	**Data split / leakage notes:** A model evaluated on year `Y` has only been trained, scaled or `partial_fit` on years `< Y`. This is asserted in code before every evaluation. Each retrained model gets a new scaler fitted on its own training years. The incremental learner evaluates `Y` **before** it updates on `Y`. The within-year permutation for SGD only touches rows that are already allowed for training.
312	
313	**How it will be tested** (`tests/test_step7_sustainable.py`; log in `tests/step7_test_log.md`):
314	- *Synthetic (a few years, small data):*
315	  - `assert_trained_before` raises for `([2016, 2017], 2017)`, for `([2018], 2017)` and for `([], 2017)`, and passes for `([2014, 2015, 2016], 2017)`.
316	  - For every output row of every approach, every year in `train_years` is less than `eval_year`.
317	  - Expanding window: for eval year Y the training years are `first_train_year … Y−1`. With `window=3` there are exactly 3 years, ending at Y−1.
318	  - A spy on `fit`/`partial_fit` records the years of the rows passed in, and no rows of year Y are seen before Y is predicted.
319	  - The static approach fits exactly once per classifier.
320	  - Each retraining uses a new scaler: its `mean_` equals the mean over that window's years only.
321	  - The incremental learner's prediction for Y is the same whether or not Y's rows are present in the data after Y.
322	  - Results are reproducible with `RANDOM_STATE`.
323	- *Real data (required if `input_data/` exists; may read `results/step7_sustainable_results.csv`):*
324	  - Eval years are 2017–2021 for each approach.
325	  - The expanding window's `n_train_rows` are 54,000 (2017), 72,000 (2018), 90,000 (2019), 93,000 (2020) and 96,000 (2021).
326	  - The static `n_train_rows` are always 54,000.
327	  - `n_eval_rows` are 18,000, 18,000, 3,000, 3,000 and 3,000.
328	  - The static accuracies equal the Step 6 per-year accuracies.
329	
330	**Done when:** The comparison tables come from a real run, `docs/step7_sustainable_approach.md` compares the static and updated models per year and gives conclusions, and the Step 7 tests pass.
331	
332	---
333	
334	## Workflow: build → review → test → decide → fix (R9, R10, R19)
335	
336	Each of Steps 1–7 gets **its own cycle** and its own required files: `docs/stepN_*.md`, `reviews/stepN_review.md` and `tests/stepN_test_log.md`.
337	
338	1. **Build:** a fresh builder session implements step N and writes `docs/stepN_*.md` from a real run. Commit `[builder] ...`.
339	2. **Review:** `git diff <commit before step N> HEAD -- src/ > reviews/stepN.diff`. A fresh reviewer session (seeing only `AGENTS.md`, `PLAN.md` and the diff) writes `reviews/stepN_review.md`. Commit `[reviewer] Step N review`.
340	3. **Test:** a fresh tester session (seeing only `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` and the `src/` signatures) writes `tests/test_stepN_<topic>.py`, runs it, and writes `tests/stepN_test_log.md`. Commit `[tester] ...`.
341	4. **Decide:** the lead records every review finding and every failing test as Accepted or Rejected, with a reason, in the decision log at the end of `reviews/stepN_review.md`. Commit `[lead] Step N decision log`.
342	5. **Fix:** a builder session gets only the accepted items and fixes them. It never edits `tests/`. Commit `[builder] Fix step N review/test findings`.
343	6. **Re-test:** the tester re-runs the tests and **appends** the new run to `tests/stepN_test_log.md`, keeping the failed runs.
344	
345	- **Commits** start with `[builder]`, `[reviewer]`, `[tester]` or `[lead]`. History is never squashed or rewritten.
346	- **Step 0:** the original `PLAN.md` (v1) and this revised `PLAN.md` (v2) are both committed, separately, **before** Step 1 starts.
347	- **Transcripts:** every agent session is exported to `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`, unedited except for removing secrets or personal information.
348	- If a signature has to change while building, the builder says so in its report, and the lead updates this plan before the tester session.
349	
350	## Open questions
351	
352	None block Step 1. The facts that were open in v1 (data location, file names, labels, years, shapes, metric, Python version, entry point) are now answered by `AGENTS.md` and `ASSIGNMENT.md` (R11). Two choices are left to the evidence from real runs and will be recorded in the step reports:
353	1. **Runtime (Steps 2 and 7):** if the full KS runs or the Random Forest retraining on up to 96,000 rows are too slow, use the `max_rows_per_year` subsample (Step 2) or fewer trees (Step 7), and say so in the report.
354	2. **Incremental learning (Step 7):** it is optional. It is done if time allows, after the required periodic retraining.
355	
````

### Tool call: Read (2026-11-01T19:48:42.107Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\templates\\review_report.md"
}
```

### Tool result (2026-11-01T19:48:42.153Z)

```
1	# Step N Review: Step title
2	
3	- Reviewer transcript: transcripts/NN_YYYY-MM-DD_reviewer_stepN.md
4	- What was reviewed: (Step 0: PLAN.md at commit abc1234; Steps 1-7: the diff from stepN-start to commit abc1234)
5	
6	## Comments (reviewer)
7	
8	One row per issue. Number the rows 1, 2, 3, ...
9	
10	| # | Severity | Location | Issue | Suggested fix |
11	| --- | --- | --- | --- | --- |
12	
13	## Decision log (student)
14	
15	One row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.
16	
17	| # | Decision | Reason | Fixed in commit |
18	| --- | --- | --- | --- |
19	
```

### Tool call: Bash (2026-11-01T19:48:44.522Z)

```
{
  "command": "cat -n src/main.py | sed -n 1,140p && grep -n \"def make_pipeline\\|def format_years\\|def build_model_inputs\" -A25 src/preprocessing.py | head -90 && git log --oneline -8",
  "description": "View main.py and preprocessing helpers"
}
```

### Tool result (2026-11-01T19:48:45.735Z)

```
     1	"""Entry point: ``python -m src.main``.
     2	
     3	Runs the project steps in order. So far Step 1 (Prepare the Data),
     4	Step 2 (Handle Data Drift), Step 3 (Preprocess Data) and Step 4 (Apply
     5	Machine Learning Classifiers) are implemented.
     6	
     7	Usage::
     8	
     9	    python -m src.main               # all implemented steps
    10	    python -m src.main --skip-drift  # skip the slow Step 2 drift analysis
    11	"""
    12	
    13	from __future__ import annotations
    14	
    15	import argparse
    16	import logging
    17	import time
    18	from pathlib import Path
    19	
    20	import pandas as pd
    21	from sklearn.pipeline import Pipeline
    22	
    23	from src import config
    24	from src.data_loading import (
    25	    get_feature_columns,
    26	    load_dataset,
    27	    summarize_dataset,
    28	    validate_dataset,
    29	)
    30	from src.drift import (
    31	    LARGE_KS_THRESHOLD,
    32	    PIPELINE_KS_METHOD,
    33	    drift_pairs,
    34	    pairs_to_matrix,
    35	    plot_drift_heatmap,
    36	    tested_feature_mask,
    37	    top_drifting_features,
    38	)
    39	from src.models import get_classifiers, train_classifiers
    40	from src.preprocessing import (
    41	    MODEL_STEP,
    42	    SCALER_STEP,
    43	    assert_disjoint_years,
    44	    build_model_inputs,
    45	    format_years,
    46	    split_by_year,
    47	    summarize_split,
    48	)
    49	
    50	logger = logging.getLogger(__name__)
    51	
    52	
    53	def main(
    54	    data_dir: Path | None = None,
    55	    results_dir: Path | None = None,
    56	    run_drift: bool = True,
    57	) -> None:
    58	    """Run the pipeline.
    59	
    60	    Args:
    61	        data_dir: folder with the CSV files (default: ``config.DATA_DIR``).
    62	        results_dir: folder for output tables (default: ``config.RESULTS_DIR``).
    63	        run_drift: run the Step 2 drift analysis (about 1.5 min). Step 2 is
    64	            for reporting only and nothing later depends on it, so it can be
    65	            skipped (``--skip-drift``) when only the later steps are needed.
    66	    """
    67	    # Resolve the default paths at call time, so tests can pass tmp paths.
    68	    data_dir = Path(data_dir) if data_dir is not None else config.DATA_DIR
    69	    results_dir = Path(results_dir) if results_dir is not None else config.RESULTS_DIR
    70	
    71	    # --- Step 1: Prepare the Data --------------------------------------------
    72	    # Load all files, drop apkname, add the labels from the file names, combine.
    73	    df = load_dataset(data_dir)
    74	    logger.info(
    75	        "Step 1: %d rows, %d feature columns (+ %d metadata columns), %.1f MB",
    76	        len(df),
    77	        len(get_feature_columns(df)),
    78	        len(config.META_COLUMNS),
    79	        df.memory_usage(deep=True).sum() / 1e6,
    80	    )
    81	
    82	    # Check the loaded data against the verified facts (years, files per
    83	    # year, rows per file, feature count); stop with ValueError on a mismatch.
    84	    validate_dataset(df)
    85	
    86	    # Summarize per year and save the table used by docs/step1_data_summary.md.
    87	    summary = summarize_dataset(df)
    88	    logger.info("Step 1 per-year summary:\n%s", summary.to_string(index=False))
    89	    results_dir.mkdir(parents=True, exist_ok=True)
    90	    summary_path = results_dir / "step1_data_summary.csv"
    91	    summary.to_csv(summary_path, index=False)
    92	    logger.info("Saved %s", summary_path)
    93	
    94	    # --- Step 2: Handle Data Drift -------------------------------------------
    95	    # Leakage guard 7: the drift results below use every year, including the
    96	    # test years, and are for analysis/reporting only. Nothing here is passed
    97	    # on to the later steps, which always use all feature columns.
    98	    if run_drift:
    99	        run_drift_analysis(df, results_dir)
   100	    else:
   101	        logger.info("Step 2: skipped (run_drift=False / --skip-drift)")
   102	
   103	    # --- Step 3: Preprocess Data ---------------------------------------------
   104	    # Split by year (train 2014-2016, test 2017-2021), separate X and y. The
   105	    # StandardScaler is not fitted here: it lives inside each model's
   106	    # Pipeline (preprocessing.make_pipeline), so it is fitted in Step 4 on
   107	    # the training rows only.
   108	    train_df, test_df = run_preprocessing(df, results_dir)
   109	
   110	    # Separate the features from the target once (float32 X, 0/1 y). This
   111	    # also checks that no metadata column or apkname is a feature (guard 5)
   112	    # and that y is 0/1. Step 4 trains on X_train/y_train; the test parts
   113	    # are reused by Steps 5-6 instead of being cast again (review comment 1).
   114	    X_train, y_train, X_test, y_test = build_model_inputs(train_df, test_df)
   115	
   116	    # --- Step 4: Apply Machine Learning Classifiers --------------------------
   117	    # Train Logistic Regression and Random Forest, each in its own
   118	    # StandardScaler + model Pipeline, on the training years only (guard 1 is
   119	    # re-checked first). The fitted pipelines stay in memory for Steps 5-6.
   120	    assert_disjoint_years(config.TRAIN_YEARS, config.TEST_YEARS)
   121	    models = run_training(
   122	        X_train, y_train, results_dir, train_years=config.TRAIN_YEARS
   123	    )
   124	    logger.info("Step 4: %d fitted pipelines ready: %s", len(models), list(models))
   125	
   126	
   127	
   128	# Rows per year for the year x year matrix. 3,000 is the size of the smallest
   129	# years (2019-2021), so every pair is compared at the same sample size and the
   130	# cells are comparable (review R1). Class-stratified: 1,500 benign + 1,500
   131	# malware per year, seeded with RANDOM_STATE.
   132	MATRIX_ROWS_PER_YEAR = 3000
   133	
   134	
   135	def run_drift_analysis(
   136	    df: pd.DataFrame,
   137	    results_dir: Path,
   138	    alpha: float = 0.05,
   139	    n_top: int = 20,
   140	    max_rows_per_year: int | None = MATRIX_ROWS_PER_YEAR,
49:def format_years(years: Sequence[int]) -> str:
50-    """Format years as ``"2014-2016"`` if consecutive, else ``"2014,2016"``.
51-
52-    A single year is returned as ``"2017"``. The years are sorted first.
53-
54-    Raises:
55-        ValueError: if ``years`` is empty.
56-    """
57-    ordered = sorted(int(y) for y in years)
58-    if not ordered:
59-        raise ValueError("years must not be empty")
60-    if len(ordered) == 1:
61-        return str(ordered[0])
62-    if ordered == list(range(ordered[0], ordered[-1] + 1)):
63-        return f"{ordered[0]}-{ordered[-1]}"
64-    return ",".join(str(y) for y in ordered)
65-
66-
67-def assert_disjoint_years(train_years: Sequence[int], test_years: Sequence[int]) -> None:
68-    """Check that the train and test years are both non-empty and disjoint.
69-
70-    Leakage guard 1: a year may never be used for both training and testing.
71-
72-    Raises:
73-        ValueError: if either set is empty or if a year is in both sets.
74-    """
--
226:def build_model_inputs(
227-    train_df: pd.DataFrame,
228-    test_df: pd.DataFrame,
229-) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
230-    """Build ``X_train, y_train, X_test, y_test`` once from a year split.
231-
232-    Calls ``split_features_target`` on each part, so the float32 feature
233-    matrices are built a single time in Step 3 and then reused by the later
234-    steps instead of being rebuilt (review comment 1).
235-
236-    Raises:
237-        ValueError: from ``split_features_target`` (see there), or if
238-            ``X_train`` and ``X_test`` do not have the same columns in the
239-            same order (``assert_same_columns``).
240-    """
241-    X_train, y_train = split_features_target(train_df)
242-    X_test, y_test = split_features_target(test_df)
243-    # The model is applied to the test rows column by column, so both parts
244-    # must have the same feature columns in the same order. This holds when
245-    # both come from one frame, but later steps build X from other slices,
246-    # so it is checked explicitly and fails early (review comment 3).
247-    assert_same_columns(X_train, X_test)
248-    logger.info(
249-        "Model inputs: X_train %s (%s), y_train %s; X_test %s (%s), y_test %s",
250-        X_train.shape, X_train.dtypes.iloc[0], y_train.shape,
251-        X_test.shape, X_test.dtypes.iloc[0], y_test.shape,
--
256:def make_pipeline(model: BaseEstimator) -> Pipeline:
257-    """Return ``Pipeline([("scaler", StandardScaler()), ("model", clone(model))])``.
258-
259-    Guard 3: every call creates a new, unfitted scaler and an unfitted clone
260-    of ``model``, so pipelines never share state. Calling ``fit`` on the
261-    pipeline with the training rows learns the scaler's means and standard
262-    deviations from those rows only; ``predict`` on test rows only applies
263-    them.
264-    """
265-    return Pipeline(
266-        [
267-            (SCALER_STEP, StandardScaler()),
268-            (MODEL_STEP, clone(model)),
269-        ]
270-    )
271-
272-
273-def summarize_split(train_df: pd.DataFrame, test_df: pd.DataFrame) -> pd.DataFrame:
274-    """Summarize a train/test split: one total row per part, then one row per year.
275-
276-    Columns: ``split`` (``train``/``test``), ``level`` (``total``/``year``),
277-    ``years`` (e.g. ``"2014-2016"`` or ``"2017"``), ``rows``, ``benign``,
278-    ``malware``, ``n_features``.
279-    """
280-    rows = []
281-    for name, part in (("train", train_df), ("test", test_df)):
4464889 [builder] Step 4 transcript
d4b3954 [builder] Step 4: write docs/step4_models.md from real training runs
3b59f15 [builder] PLAN: record Step 4 additions (run_training, step4_training_summary.csv, name constants)
4f6dd52 [builder] Step 4: train both classifiers in main and save step4_training_summary.csv
813332f [builder] Step 4: add src/models.py with get_classifiers and train_classifiers
24fd6ad [tester] Step 3 re-test after fixes (harness Run 2): 34 passed
4961ab0 [student] Step 3 decision log: add fix commits for comments 1, 2, 3, 5
d380061 [builder] Step 3 fix transcript
```

### Tool call: Write (2026-11-01T19:49:21.160Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step4_review.md",
  "content": "# Step 4 Review: Apply Machine Learning Classifiers\n\n- Reviewer transcript: transcripts/24_2026-11-01_reviewer_step4.md\n- What was reviewed: the diff from step4-start to commit 4464889 (`.harness/diffs/step4_diff.patch`: `src/models.py` (new), `src/main.py`), checked against `AGENTS.md` and `PLAN.md` (Step 4 and \"Step 4 additions\").\n\nSummary of the requested checks:\n- **At least two scikit-learn classifiers:** yes. `get_classifiers` returns `LogisticRegression` and `RandomForestClassifier`; the `DummyClassifier` is only added with `include_dummy=True` and is not used by `main`. Matches PLAN Step 4 exactly.\n- **random_state:** both estimators get `random_state=random_state` (default `RANDOM_STATE = 42`). `RandomForestClassifier` results do not depend on `n_jobs=-1`, so the fit is reproducible. (`random_state` has no effect on `LogisticRegression` with lbfgs, but setting it is harmless.)\n- **Hyperparameters and class imbalance:** fixed hyperparameters, no tuning, no use of test years, as PLAN requires. `class_weight=\"balanced\"` is a no-op on the balanced 2014-2016 split and was explicitly kept in PLAN (R18 rejected); it is sensible for the Step 7 windows. Each classifier gets its own `StandardScaler` + clone via `make_pipeline`, and `fit` is only called on `X_train`/`y_train` (guard 3).\n\nNo High-severity problems were found. The issues below are small.\n\n## Comments (reviewer)\n\nOne row per issue. Number the rows 1, 2, 3, ...\n\n| # | Severity | Location | Issue | Suggested fix |\n| --- | --- | --- | --- | --- |\n| 1 | Low | `src/main.py`, `run_training` (n_iter / max_iter block) | Logistic Regression convergence is recorded (`n_iter`, `max_iter` in the CSV) but never checked in code. If lbfgs stops at `max_iter=1000`, the only signal is a sklearn `ConvergenceWarning` that may be lost in the log, and Steps 5-7 would silently use a non-converged model. | After fitting, compare `n_iter` with `max_iter` and `logger.warning(...)` (or add a boolean `converged` column to `step4_training_summary.csv`) when `n_iter >= max_iter`. |\n| 2 | Low | `src/main.py`, `main` (Step 4 block, `assert_disjoint_years(config.TRAIN_YEARS, config.TEST_YEARS)`) and `run_training(train_years=...)` | The guard-1 re-check before training only compares two config constants, so it can never fail unless `config.py` itself is wrong; it does not check the data actually passed to `fit`. Likewise `train_years` in `run_training` is a free label written to the CSV and is not tied to `X_train` (which no longer has a `year` column), so a caller that passes a different split would get a wrong `train_years` entry. Not a leak today, because `run_preprocessing` uses the same constants, but the check gives less protection than it appears to. | Re-check on the data instead: e.g. `assert_disjoint_years(sorted(train_df[\"year\"].unique()), sorted(test_df[\"year\"].unique()))`, and derive `train_years` for the summary from `train_df[\"year\"].unique()` (or check that it equals the passed `train_years`). |\n| 3 | Low | `src/main.py`, `run_training` loop; `src/models.py`, `train_classifiers` | `run_training` calls `train_classifiers` once per classifier with a one-item dict only to time each fit, while `train_classifiers` already times and logs every fit itself. The fit is therefore timed twice (two slightly different numbers in the log vs. the CSV), and the batch API of `train_classifiers` is bypassed. Not a bug, but the duplication is unclear. | Either have `train_classifiers` also return (or attach) the fit times so `run_training` calls it once with all classifiers, or note in the `run_training` docstring that the CSV `fit_seconds` includes the pipeline clone and is the value to report. |\n| 4 | Low | `src/main.py`, lines 125-127 (after the end of `main`) | Three blank lines between the end of `main` and the `MATRIX_ROWS_PER_YEAR` comment block; PEP 8 (required by `AGENTS.md`) asks for two. | Remove one blank line. |\n\n## Decision log (student)\n\nOne row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.\n\n| # | Decision | Reason | Fixed in commit |\n| --- | --- | --- | --- |\n"
}
```

### Tool result (2026-11-01T19:49:21.305Z)

```
File created successfully at: C:\Users\micha\IT348_Project2\reviews\step4_review.md (file state is current in your context — no need to Read it back)
```

### Tool call: Bash (2026-11-01T19:49:23.125Z)

```
{
  "command": "git add reviews/step4_review.md && git commit -m \"[reviewer] Step 4 review\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline -1",
  "description": "Commit the Step 4 review file"
}
```

### Tool result (2026-11-01T19:49:25.495Z)

```
warning: in the working copy of 'reviews/step4_review.md', LF will be replaced by CRLF the next time Git touches it
[master e60c2c0] [reviewer] Step 4 review
 1 file changed, 29 insertions(+)
 create mode 100644 reviews/step4_review.md
e60c2c0 [reviewer] Step 4 review
```

### Tool call: SubagentHandback (2026-11-01T19:49:33.644Z)

```
{
  "message": "I reviewed Step 4 and found nothing serious: the code does what `PLAN.md` asks, and the review lists only four small (Low) issues. The review is in `C:\\Users\\micha\\IT348_Project2\\reviews\\step4_review.md` and committed as e60c2c0 \"[reviewer] Step 4 review\". Only that file was committed. I read `AGENTS.md`, `PLAN.md`, `templates/review_report.md`, the diff and the files it changes in `src/`.\n\n**Your three questions:**\n- **At least two classifiers:** yes. The two are Logistic Regression and Random Forest. The baseline \"dummy\" model is only added if asked for, and `main` doesn't ask for it.\n- **random_state:** set to 42 on both models. Random Forest gives the same results however many CPU cores it uses, so runs are reproducible.\n- **Hyperparameters and class imbalance:** sensible. The settings are fixed with no tuning, so the test years can't influence them. `class_weight=\"balanced\"` does nothing on the balanced 2014–2016 training data, but it will matter if a Step 7 training window is imbalanced. `PLAN.md` explicitly keeps it. Each model gets its own scaler, fitted on the training rows only.\n\n**Issues in the review (all Low):**\n1. `run_training` saves Logistic Regression's iteration count but never checks it. If the model stops at the 1,000-iteration limit without converging, the code doesn't flag it, and Steps 5–7 would use that model anyway. Suggested fix: log a warning or add a `converged` column to the summary CSV.\n2. Before training, `main` checks that the training and test years don't overlap, but it compares two settings from `config.py`, not the data actually passed in, so it can't really fail. The `train_years` value written to the CSV is also just the argument passed in, not read from the data. This isn't a leak today. Suggested fix: run the check on the `year` column of the real train and test data.\n3. `run_training` calls `train_classifiers` once per model just to time each fit, but `train_classifiers` already times and logs every fit. So each fit is timed twice, and the log and CSV can show slightly different numbers.\n4. There are three blank lines after `main()` (`src/main.py` lines 125–127), where PEP 8 asks for two.\n\nI left the Decision log table empty for you to fill in."
}
```

### Tool result (2026-11-01T19:49:33.844Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
