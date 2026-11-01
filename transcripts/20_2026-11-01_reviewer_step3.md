# Session 20: Reviewer, Step 3 (preprocessing)

_Exported from `agent-ae3ef8af0c96e838e.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-11-01T19:25:20.337Z)

The project root is C:\Users\micha\IT348_Project2 (Windows; Bash and PowerShell available). This is a fresh session. Your instructions follow.

You are the REVIEWER agent for Project 2 (Android malware classification under data drift).

You review work done by a separate builder agent. You have not seen the builder's conversation, and you must not look for it.

## Your task: review Step 3, Preprocess Data for Model Training

Read only: AGENTS.md, PLAN.md, and the code changes in .harness/diffs/step3_diff.patch (the diff from step3-start to the latest commit). You may open the changed files in src/ for context.

Do NOT open docs/, transcripts/, tests/, or other files in reviews/. They contain explanations that would bias your review.

Look in particular at:
- Is the scaler fit on training years only, then applied to test years?
- Do training and test sets share no years (no leakage)?
- Are the same feature columns, in the same order, used for train and test?

Also look for bugs, anything that does not match ASSIGNMENT.md or PLAN.md, unclear code, and missing error handling.

## Output

1. Create reviews/step3_review.md by copying templates/review_report.md, and fill in the step number and title at the top.
2. Fill in the Comments table: one numbered row per issue, with severity (High, Medium, Low), location (file and line or function), the issue, and a suggested fix.
3. Leave the Decision log table empty. The student fills it in.
4. Do not edit any code or other files.
5. Commit only reviews/step3_review.md with a message starting with [reviewer], e.g., "[reviewer] Step 3 review".

Be specific and honest. Report only real problems; do not pad the list. If you are unsure, say so in the comment.

This session's transcript will be saved as transcripts/20_2026-11-01_reviewer_step3.md.

Note: a git commit-msg hook enforces the role tag; end the commit message with the line: Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

## User (2026-11-01T19:25:20.363Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

### Tool call: Read (2026-11-01T19:25:21.826Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\.harness\\diffs\\step3_diff.patch"
}
```

### Tool result (2026-11-01T19:25:21.914Z)

```
1	diff --git a/src/main.py b/src/main.py
2	index 939ba8c..9b25df4 100644
3	--- a/src/main.py
4	+++ b/src/main.py
5	@@ -1,11 +1,17 @@
6	 """Entry point: ``python -m src.main``.
7	 
8	-Runs the project steps in order. So far Step 1 (Prepare the Data) and
9	-Step 2 (Handle Data Drift) are implemented.
10	+Runs the project steps in order. So far Step 1 (Prepare the Data),
11	+Step 2 (Handle Data Drift) and Step 3 (Preprocess Data) are implemented.
12	+
13	+Usage::
14	+
15	+    python -m src.main               # all implemented steps
16	+    python -m src.main --skip-drift  # skip the slow Step 2 drift analysis
17	 """
18	 
19	 from __future__ import annotations
20	 
21	+import argparse
22	 import logging
23	 import time
24	 from pathlib import Path
25	@@ -28,16 +34,29 @@ from src.drift import (
26	     tested_feature_mask,
27	     top_drifting_features,
28	 )
29	+from src.preprocessing import (
30	+    assert_disjoint_years,
31	+    split_by_year,
32	+    split_features_target,
33	+    summarize_split,
34	+)
35	 
36	 logger = logging.getLogger(__name__)
37	 
38	 
39	-def main(data_dir: Path | None = None, results_dir: Path | None = None) -> None:
40	+def main(
41	+    data_dir: Path | None = None,
42	+    results_dir: Path | None = None,
43	+    run_drift: bool = True,
44	+) -> None:
45	     """Run the pipeline.
46	 
47	     Args:
48	         data_dir: folder with the CSV files (default: ``config.DATA_DIR``).
49	         results_dir: folder for output tables (default: ``config.RESULTS_DIR``).
50	+        run_drift: run the Step 2 drift analysis (about 1.5 min). Step 2 is
51	+            for reporting only and nothing later depends on it, so it can be
52	+            skipped (``--skip-drift``) when only the later steps are needed.
53	     """
54	     # Resolve the default paths at call time, so tests can pass tmp paths.
55	     data_dir = Path(data_dir) if data_dir is not None else config.DATA_DIR
56	@@ -70,7 +89,18 @@ def main(data_dir: Path | None = None, results_dir: Path | None = None) -> None:
57	     # Leakage guard 7: the drift results below use every year, including the
58	     # test years, and are for analysis/reporting only. Nothing here is passed
59	     # on to the later steps, which always use all feature columns.
60	-    run_drift_analysis(df, results_dir)
61	+    if run_drift:
62	+        run_drift_analysis(df, results_dir)
63	+    else:
64	+        logger.info("Step 2: skipped (run_drift=False / --skip-drift)")
65	+
66	+    # --- Step 3: Preprocess Data ---------------------------------------------
67	+    # Split by year (train 2014-2016, test 2017-2021), separate X and y. The
68	+    # StandardScaler is not fitted here: it lives inside each model's
69	+    # Pipeline (preprocessing.make_pipeline), so it is fitted in Step 4 on
70	+    # the training rows only.
71	+    train_df, test_df = run_preprocessing(df, results_dir)
72	+
73	 
74	 
75	 # Rows per year for the year x year matrix. 3,000 is the size of the smallest
76	@@ -181,9 +211,70 @@ def run_drift_analysis(
77	     )
78	 
79	 
80	+def run_preprocessing(
81	+    df: pd.DataFrame,
82	+    results_dir: Path,
83	+    train_years: tuple[int, ...] = config.TRAIN_YEARS,
84	+    test_years: tuple[int, ...] = config.TEST_YEARS,
85	+) -> tuple[pd.DataFrame, pd.DataFrame]:
86	+    """Step 3: split ``df`` by year, check the split and save its summary.
87	+
88	+    Writes ``step3_split_summary.csv`` to ``results_dir`` and returns
89	+    ``(train_df, test_df)``; both still hold the metadata columns, so later
90	+    steps can score each test year separately.
91	+    """
92	+    # Leakage guard 1 (also checked inside split_by_year): the training and
93	+    # test years must be disjoint and non-empty.
94	+    assert_disjoint_years(train_years, test_years)
95	+
96	+    # Time-based split on the year column only: no shuffle, no sampling.
97	+    train_df, test_df = split_by_year(df, train_years, test_years)
98	+
99	+    # Separate the features from the target. This also checks that no
100	+    # metadata column or apkname is a feature (guard 5) and that y is 0/1.
101	+    X_train, y_train = split_features_target(train_df)
102	+    X_test, y_test = split_features_target(test_df)
103	+    logger.info(
104	+        "Step 3: X_train %s (%s), y_train %s; X_test %s (%s), y_test %s",
105	+        X_train.shape, X_train.dtypes.iloc[0], y_train.shape,
106	+        X_test.shape, X_test.dtypes.iloc[0], y_test.shape,
107	+    )
108	+    logger.info(
109	+        "Step 3: train malware share %.3f, test malware share %.3f",
110	+        float(y_train.mean()), float(y_test.mean()),
111	+    )
112	+    # X/y are rebuilt from train_df/test_df where they are needed, so the
113	+    # float32 copies are not kept in memory here.
114	+    del X_train, y_train, X_test, y_test
115	+
116	+    # Save the split summary (totals and per year) for the Step 3 report.
117	+    summary = summarize_split(train_df, test_df)
118	+    logger.info("Step 3 split summary:\n%s", summary.to_string(index=False))
119	+    results_dir.mkdir(parents=True, exist_ok=True)
120	+    summary_path = results_dir / "step3_split_summary.csv"
121	+    summary.to_csv(summary_path, index=False)
122	+    logger.info("Saved %s", summary_path)
123	+    return train_df, test_df
124	+
125	+
126	+def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
127	+    """Parse the command-line options of ``python -m src.main``."""
128	+    parser = argparse.ArgumentParser(
129	+        prog="python -m src.main",
130	+        description="Run the IT348 Project 2 pipeline (Steps 1-7).",
131	+    )
132	+    parser.add_argument(
133	+        "--skip-drift",
134	+        action="store_true",
135	+        help="skip the Step 2 drift analysis (reporting only, about 1.5 min)",
136	+    )
137	+    return parser.parse_args(argv)
138	+
139	+
140	 if __name__ == "__main__":
141	     logging.basicConfig(
142	         level=logging.INFO,
143	         format="%(asctime)s %(levelname)s %(name)s: %(message)s",
144	     )
145	-    main()
146	+    args = parse_args()
147	+    main(run_drift=not args.skip_drift)
148	diff --git a/src/preprocessing.py b/src/preprocessing.py
149	new file mode 100644
150	index 0000000..9d9aba5
151	--- /dev/null
152	+++ b/src/preprocessing.py
153	@@ -0,0 +1,229 @@
154	+"""Step 3: Preprocess Data for Model Training.
155	+
156	+Splits the combined dataset by year (never randomly), separates the features
157	+from the target, and builds the ``StandardScaler`` + model ``Pipeline`` so the
158	+scaler is only ever fitted on the training years.
159	+
160	+This module is the leakage boundary of the project (guards 1-5 in PLAN.md):
161	+
162	+- the train and test years must be disjoint and non-empty (guard 1);
163	+- each part is checked row by row to hold only its own years (guard 2);
164	+- scaling happens inside a ``Pipeline``, so ``fit`` only sees training rows
165	+  and test rows only go through ``transform``/``predict`` (guard 3);
166	+- there is no random split or shuffle anywhere (guard 4);
167	+- metadata (``label``, ``year``, ``source_file``) and ``apkname`` are never
168	+  features (guard 5).
169	+"""
170	+
171	+from __future__ import annotations
172	+
173	+import logging
174	+from collections.abc import Sequence
175	+
176	+import numpy as np
177	+import pandas as pd
178	+from sklearn.base import BaseEstimator, clone
179	+from sklearn.pipeline import Pipeline
180	+from sklearn.preprocessing import StandardScaler
181	+
182	+from src.config import (
183	+    ID_COLUMN,
184	+    LABEL_COLUMN,
185	+    LABEL_MAP,
186	+    META_COLUMNS,
187	+    YEAR_COLUMN,
188	+)
189	+from src.data_loading import get_feature_columns
190	+
191	+logger = logging.getLogger(__name__)
192	+
193	+# Features are cast to float32 for the models: half the memory of float64,
194	+# and StandardScaler keeps float32 input as float32.
195	+MODEL_DTYPE = np.float32
196	+
197	+# Names of the two pipeline steps (used by later steps and by the tests).
198	+SCALER_STEP = "scaler"
199	+MODEL_STEP = "model"
200	+
201	+
202	+def format_years(years: Sequence[int]) -> str:
203	+    """Format years as ``"2014-2016"`` if consecutive, else ``"2014,2016"``.
204	+
205	+    A single year is returned as ``"2017"``. The years are sorted first.
206	+
207	+    Raises:
208	+        ValueError: if ``years`` is empty.
209	+    """
210	+    ordered = sorted(int(y) for y in years)
211	+    if not ordered:
212	+        raise ValueError("years must not be empty")
213	+    if len(ordered) == 1:
214	+        return str(ordered[0])
215	+    if ordered == list(range(ordered[0], ordered[-1] + 1)):
216	+        return f"{ordered[0]}-{ordered[-1]}"
217	+    return ",".join(str(y) for y in ordered)
218	+
219	+
220	+def assert_disjoint_years(train_years: Sequence[int], test_years: Sequence[int]) -> None:
221	+    """Check that the train and test years are both non-empty and disjoint.
222	+
223	+    Leakage guard 1: a year may never be used for both training and testing.
224	+
225	+    Raises:
226	+        ValueError: if either set is empty or if a year is in both sets.
227	+    """
228	+    train_set = {int(y) for y in train_years}
229	+    test_set = {int(y) for y in test_years}
230	+    if not train_set:
231	+        raise ValueError("train_years must not be empty")
232	+    if not test_set:
233	+        raise ValueError("test_years must not be empty")
234	+    overlap = sorted(train_set & test_set)
235	+    if overlap:
236	+        raise ValueError(f"Years {overlap} are in both train_years and test_years")
237	+
238	+
239	+def split_by_year(
240	+    df: pd.DataFrame,
241	+    train_years: Sequence[int],
242	+    test_years: Sequence[int],
243	+) -> tuple[pd.DataFrame, pd.DataFrame]:
244	+    """Split ``df`` into a training part and a test part by the ``year`` column.
245	+
246	+    The split is time-based, with no shuffle and no sampling: rows keep their
247	+    original order and index. Years in neither set are left out.
248	+
249	+    Raises:
250	+        ValueError: if the years overlap or a set is empty (guard 1), if
251	+            ``df`` has no ``year`` column, if a requested year has no rows,
252	+            or if a part contains a year it should not (guard 2).
253	+    """
254	+    # 1. Guard 1: the two sets of years must be disjoint and non-empty.
255	+    assert_disjoint_years(train_years, test_years)
256	+    if YEAR_COLUMN not in df.columns:
257	+        raise ValueError(f"df has no {YEAR_COLUMN!r} column")
258	+    train_set = sorted({int(y) for y in train_years})
259	+    test_set = sorted({int(y) for y in test_years})
260	+
261	+    # 2. Every requested year must have rows, so a missing file cannot
262	+    #    silently shrink a split.
263	+    present = {int(y) for y in df[YEAR_COLUMN].unique()}
264	+    missing = [y for y in train_set + test_set if y not in present]
265	+    if missing:
266	+        raise ValueError(f"Requested year(s) {missing} have no rows in df")
267	+
268	+    # 3. Filter on the year column only (no random split, guard 4).
269	+    train_df = df.loc[df[YEAR_COLUMN].isin(train_set)].copy()
270	+    test_df = df.loc[df[YEAR_COLUMN].isin(test_set)].copy()
271	+
272	+    # 4. Guard 2: check the rows themselves, not only the year lists.
273	+    _check_part_years(train_df, train_set, "train")
274	+    _check_part_years(test_df, test_set, "test")
275	+    if not train_df.index.intersection(test_df.index).empty:
276	+        raise ValueError("Train and test parts share row index labels")
277	+
278	+    logger.info(
279	+        "Split by year: train %s -> %s, test %s -> %s",
280	+        format_years(train_set), train_df.shape, format_years(test_set), test_df.shape,
281	+    )
282	+    return train_df, test_df
283	+
284	+
285	+def _check_part_years(part: pd.DataFrame, allowed: Sequence[int], name: str) -> None:
286	+    """Raise ``ValueError`` if ``part`` has any row whose year is not allowed."""
287	+    found = {int(y) for y in part[YEAR_COLUMN].unique()}
288	+    extra = sorted(found - set(allowed))
289	+    if extra:
290	+        raise ValueError(f"The {name} part contains rows from year(s) {extra}")
291	+
292	+
293	+def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
294	+    """Separate the feature matrix ``X`` from the target ``y``.
295	+
296	+    ``X`` holds every feature column (``get_feature_columns``) cast to
297	+    ``float32``; ``y`` is the ``label`` column (0 = benign, 1 = malware).
298	+    The index of ``df`` is kept on both.
299	+
300	+    Raises:
301	+        ValueError: if ``df`` has no ``label`` column or no feature columns,
302	+            if a metadata column or ``apkname`` would end up in ``X``
303	+            (guard 5), or if ``y`` has values other than 0 and 1.
304	+    """
305	+    if LABEL_COLUMN not in df.columns:
306	+        raise ValueError(f"df has no {LABEL_COLUMN!r} column")
307	+    feature_columns = get_feature_columns(df)
308	+    if not feature_columns:
309	+        raise ValueError("df has no feature columns")
310	+
311	+    # Guard 5: metadata and the ID column are never features. Checked with an
312	+    # explicit exception, not `assert`, so it also runs under `python -O`.
313	+    leaked = [c for c in feature_columns if c in {*META_COLUMNS, ID_COLUMN}]
314	+    if leaked:
315	+        raise ValueError(f"Metadata/ID column(s) {leaked} would be used as features")
316	+
317	+    # The target must be binary: benign (0) or malware (1).
318	+    y = df[LABEL_COLUMN]
319	+    bad = sorted(set(pd.unique(y)) - set(LABEL_MAP.values()))
320	+    if bad:
321	+        raise ValueError(f"{LABEL_COLUMN!r} has values {bad}; expected only 0/1")
322	+
323	+    # Cast the integer counts to float32 for the scaler and the models.
324	+    X = df[feature_columns].astype(MODEL_DTYPE)
325	+    return X, y.copy()
326	+
327	+
328	+def make_pipeline(model: BaseEstimator) -> Pipeline:
329	+    """Return ``Pipeline([("scaler", StandardScaler()), ("model", clone(model))])``.
330	+
331	+    Guard 3: every call creates a new, unfitted scaler and an unfitted clone
332	+    of ``model``, so pipelines never share state. Calling ``fit`` on the
333	+    pipeline with the training rows learns the scaler's means and standard
334	+    deviations from those rows only; ``predict`` on test rows only applies
335	+    them.
336	+    """
337	+    return Pipeline(
338	+        [
339	+            (SCALER_STEP, StandardScaler()),
340	+            (MODEL_STEP, clone(model)),
341	+        ]
342	+    )
343	+
344	+
345	+def summarize_split(train_df: pd.DataFrame, test_df: pd.DataFrame) -> pd.DataFrame:
346	+    """Summarize a train/test split: one total row per part, then one row per year.
347	+
348	+    Columns: ``split`` (``train``/``test``), ``level`` (``total``/``year``),
349	+    ``years`` (e.g. ``"2014-2016"`` or ``"2017"``), ``rows``, ``benign``,
350	+    ``malware``, ``n_features``.
351	+    """
352	+    rows = []
353	+    for name, part in (("train", train_df), ("test", test_df)):
354	+        n_features = len(get_feature_columns(part))
355	+        labels = part[LABEL_COLUMN]
356	+        years = sorted(int(y) for y in part[YEAR_COLUMN].unique())
357	+        # Total row for the whole part.
358	+        rows.append({
359	+            "split": name,
360	+            "level": "total",
361	+            "years": format_years(years),
362	+            "rows": int(len(part)),
363	+            "benign": int((labels == LABEL_MAP["benign"]).sum()),
364	+            "malware": int((labels == LABEL_MAP["malware"]).sum()),
365	+            "n_features": n_features,
366	+        })
367	+        # One row per year in the part (each test year is evaluated alone).
368	+        for year, group in part.groupby(YEAR_COLUMN, sort=True):
369	+            year_labels = group[LABEL_COLUMN]
370	+            rows.append({
371	+                "split": name,
372	+                "level": "year",
373	+                "years": str(int(year)),
374	+                "rows": int(len(group)),
375	+                "benign": int((year_labels == LABEL_MAP["benign"]).sum()),
376	+                "malware": int((year_labels == LABEL_MAP["malware"]).sum()),
377	+                "n_features": n_features,
378	+            })
379	+    return pd.DataFrame(
380	+        rows,
381	+        columns=["split", "level", "years", "rows", "benign", "malware", "n_features"],
382	+    )
383	
```

### Tool call: Read (2026-11-01T19:25:22.302Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md"
}
```

### Tool call: Read (2026-11-01T19:25:22.575Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\templates\\review_report.md"
}
```

### Tool result (2026-11-01T19:25:22.630Z)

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
194	- **`run_preprocessing(df, results_dir, train_years=TRAIN_YEARS, test_years=TEST_YEARS) -> tuple[pd.DataFrame, pd.DataFrame]`** in `src/main.py` runs all of Step 3 (guard 1 check, `split_by_year`, `split_features_target` on both parts, logging, saving the summary) and returns `(train_df, test_df)` with the metadata columns kept, so later steps can score each test year separately.
195	- **Helpers in `src/preprocessing.py`:** `format_years(years) -> str` (`"2014-2016"` for consecutive years, `"2014,2016"` otherwise, `"2017"` for one year; `ValueError` if empty; meant for reuse in Step 7's `train_years` column) and `summarize_split(train_df, test_df) -> pd.DataFrame`. Constants `MODEL_DTYPE = np.float32`, `SCALER_STEP = "scaler"`, `MODEL_STEP = "model"`.
196	- **`results/step3_split_summary.csv` columns:** `split` (`train`/`test`), `level` (`total`/`year`), `years`, `rows`, `benign`, `malware`, `n_features`. One `total` row per part, then one `year` row per year of that part.
197	- **Extra input checks:** `split_by_year` raises `ValueError` if `df` has no `year` column or if the two parts share an index label. `split_features_target` raises `ValueError` if `label` is missing, if there are no feature columns, or if `label` has values other than 0/1. All guard checks use explicit `ValueError`, not `assert`, so they also run under `python -O`.
198	
199	---
200	
201	## Step 4: Apply Machine Learning Classifiers
202	
203	**Goal:** Train at least two real scikit-learn classifiers on the training years (2014–2016). The assignment tasks are "Select Classifiers" and "Train Models".
204	
205	**Approach** (`src/models.py`):
206	- `get_classifiers(random_state: int = RANDOM_STATE, include_dummy: bool = False) -> dict[str, BaseEstimator]` (R8):
207	  - `"logistic_regression"`: `LogisticRegression(max_iter=1000, class_weight="balanced", random_state=random_state)`. This is a fast, linear and interpretable baseline that benefits from scaling.
208	  - `"random_forest"`: `RandomForestClassifier(n_estimators=100, class_weight="balanced", n_jobs=-1, random_state=random_state)`. It is non-linear and handles sparse count features well.
209	  - `class_weight="balanced"` is kept. It has no effect on the balanced data here, but it keeps the models correct if a Step 7 window becomes imbalanced (R18 rejected).
210	  - Optional extra, only if `include_dummy=True`: `"dummy"`: `DummyClassifier(strategy="most_frequent")` as a reference floor. It does **not** count as one of the two classifiers.
211	- `train_classifiers(classifiers: Mapping[str, BaseEstimator], X_train: pd.DataFrame, y_train: pd.Series) -> dict[str, Pipeline]`: for each classifier, `make_pipeline(clf).fit(X_train, y_train)`. It logs the training time.
212	- The hyperparameters are fixed (no tuning), so the test years cannot influence them. There is no validation year.
213	- `main` trains both models on 2014–2016 and keeps the fitted pipelines in memory for Steps 5–6 (no model files are saved).
214	
215	**Files created/changed:** `src/models.py` (new), `src/main.py`, `docs/step4_models.md` (the classifiers chosen, why, and their hyperparameters).
216	
217	**Data split / leakage notes:** `fit` is called only with the 2014–2016 rows. Each classifier has its own pipeline and scaler, and every random estimator uses `random_state=42`.
218	
219	**How it will be tested** (`tests/test_step4_models.py`; log in `tests/step4_test_log.md`):
220	- *Synthetic (small data over a few years with a learnable signal):*
221	  - `get_classifiers()` returns at least two non-Dummy classifiers. A `DummyClassifier` is present only when `include_dummy=True`. Every estimator that has `random_state` has it set to 42.
222	  - `train_classifiers` returns fitted `Pipeline`s whose first step is a `StandardScaler`.
223	  - Training twice gives identical predictions.
224	  - A spy on `fit` (or the scaler's `n_samples_seen_`) shows that only the training rows were used.
225	  - Both real models beat the most-frequent baseline on the learnable synthetic data.
226	- *Real data (required if `input_data/` exists; may be marked slow):* both pipelines fit on the 54,000 × 1,848 training set, and the scaler's `n_samples_seen_ == 54000`.
227	
228	**Done when:** Both classifiers train on 2014–2016 with a fixed seed. `docs/step4_models.md` is written, and the Step 4 tests pass.
229	
230	---
231	
232	## Step 5: Evaluate Classifier Performance
233	
234	**Goal:** Evaluate each classifier on the test data, with **accuracy as the primary metric**, plus precision, recall and F1 for malware = 1. The assignment tasks are "Accuracy Comparison" and "Additional Metrics".
235	
236	**Approach:**
237	- `src/metrics.py` (no project imports, P2):
238	  - `compute_metrics(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, float]`: `accuracy`, `precision`, `recall`, `f1`, with `pos_label=1` and `zero_division=0` (R5).
239	  - `confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]`: `tn`, `fp`, `fn`, `tp`, with `labels=[0, 1]`.
240	- `src/evaluation.py`:
241	  - `evaluate_overall(models: Mapping[str, Pipeline], X_test: pd.DataFrame, y_test: pd.Series) -> pd.DataFrame`: one row per classifier, with the columns `classifier`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`. It calls only `predict`.
242	  - `save_table(df: pd.DataFrame, path: Path) -> None`: writes a CSV and creates the parent folder.
243	- `main` evaluates both models on all of 2017–2021 together and saves `results/step5_overall_metrics.csv`. It also logs the training-set accuracy for reference.
244	- The overall pooled score is weighted toward 2017–2018 (18,000 rows each, vs. 3,000 for 2019–2021). The report notes this and points to Step 6 for the per-year view.
245	
246	**Files created/changed:** `src/metrics.py` (new), `src/evaluation.py` (new), `src/main.py`, `docs/step5_evaluation.md` (a table of accuracy, precision, recall and F1 for each classifier).
247	
248	**Data split / leakage notes:** The test rows go only through `predict` on pipelines that are already fitted. Test results never change the models, features or hyperparameters.
249	
250	**How it will be tested** (`tests/test_step5_evaluation.py`; log in `tests/step5_test_log.md`):
251	- *Synthetic:*
252	  - `compute_metrics([1,0,1,1,0], [1,0,0,1,1])` gives accuracy 0.6, precision 2/3, recall 2/3 and F1 2/3. It matches the `sklearn.metrics` functions with `pos_label=1`.
253	  - Malware (1) is the positive class: swapping the labels changes precision and recall as expected.
254	  - All-wrong predictions do not crash (`zero_division=0`).
255	  - `confusion_counts` is correct.
256	  - `evaluate_overall` does not fit: a pipeline whose `fit` is mocked to raise still evaluates. It has one row per classifier with all the metric columns.
257	  - (Static) `metrics.py` imports nothing from `src`.
258	- *Real data (required if `input_data/` exists; may read `results/step5_overall_metrics.csv` after `python -m src.main`):* `n_rows == 45000` for each classifier, there are at least two classifiers, every metric is in [0, 1], and accuracy is above 0.5.
259	
260	**Done when:** `results/step5_overall_metrics.csv` and the table in `docs/step5_evaluation.md` come from a real run, and the Step 5 tests pass.
261	
262	---
263	
264	## Step 6: Test Data Prediction
265	
266	**Goal:** Predict on the test data with each classifier and break the results down **by year** (2017, 2018, 2019, 2020 and 2021 separately) to show how performance changes as the data drifts. The assignment tasks are "Test Each Classifier" and "Analyze Performance on Drifted Data".
267	
268	**Approach** (`src/evaluation.py`):
269	- `evaluate_per_year(models: Mapping[str, Pipeline], test_df: pd.DataFrame) -> pd.DataFrame`: for each classifier and each year in `test_df`, it runs `split_features_target` and `predict`, then `compute_metrics`. It returns a long table with the columns `classifier`, `year`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`.
270	- `accuracy_by_year_table(per_year: pd.DataFrame) -> pd.DataFrame`: a wide table (rows = years, columns = classifiers, values = accuracy). It is used in the report and in Step 7.
271	- `main` saves `results/step6_per_year_metrics.csv` and `results/step6_accuracy_by_year.csv`. The report relates the per-year drop to the Step 2 drift matrix (as a description only, with no feedback into the models).
272	
273	**Files created/changed:** `src/evaluation.py`, `src/main.py`, `docs/step6_test_results.md` (per-year results for each classifier and how performance changes as the data drifts).
274	
275	**Data split / leakage notes:** These are the same frozen models as in Step 5, trained on 2014–2016. Each test year is scored separately with `predict` only. No year in 2017–2021 is used to fit anything.
276	
277	**How it will be tested** (`tests/test_step6_per_year.py`; log in `tests/step6_test_log.md`):
278	- *Synthetic:*
279	  - `evaluate_per_year` returns one row per (classifier, year), and the years equal the years in `test_df`. Each row's metrics equal `compute_metrics` on that year's rows alone.
280	  - It does not call `fit`.
281	  - A frame that includes a training year produces a row for that year (so `main` must pass only test years). Then check that `main`'s output years are exactly `TEST_YEARS`.
282	  - `accuracy_by_year_table` has the expected shape.
283	- *Real data (required if `input_data/` exists; may read `results/step6_per_year_metrics.csv`):* the years are exactly 2017–2021 for every classifier, with `n_rows` of 18,000, 18,000, 3,000, 3,000 and 3,000. The sum over years equals the Step 5 `n_rows` (45,000). The row-weighted mean of per-year accuracy equals the Step 5 overall accuracy (within 1e-9).
284	
285	**Done when:** The per-year tables come from a real run, `docs/step6_test_results.md` describes the trend over the years, and the Step 6 tests pass.
286	
287	---
288	
289	## Step 7: Sustainable ML Approach
290	
291	**Goal:** Compare a **static** model (trained once on 2014–2016 and never updated) with a **periodically retrained** model, and optionally an **incremental** one, on each year from 2017 to 2021. The assignment tasks are "Periodic Retraining" and "Adaptive Algorithms" (incremental training).
292	
293	**Approach** (`src/sustainable.py`):
294	- `assert_trained_before(train_years: Iterable[int], eval_year: int) -> None`: raises `ValueError` if `train_years` is empty or if `max(train_years) >= eval_year` (guard 8, R4).
295	- `static_evaluation(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], train_years: Sequence[int], eval_years: Sequence[int]) -> pd.DataFrame`: fits each pipeline once on `train_years`, then for each `Y` in `eval_years` calls `assert_trained_before` and evaluates on `Y`.
296	- `periodic_retraining(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], eval_years: Sequence[int], first_train_year: int = 2014, window: int | None = None) -> pd.DataFrame`: for each `Y`, `train_years` are all years from `first_train_year` to `Y − 1` (an **expanding** window), or only the last `window` years before `Y` (a **sliding** window). It calls `assert_trained_before(train_years, Y)`, fits a **new** `make_pipeline(clf)` (a new scaler and model) on those years, and evaluates on `Y`. For `Y = 2017` the expanding window equals the static model.
297	- Optional `incremental_learning(df: pd.DataFrame, initial_train_years: Sequence[int], eval_years: Sequence[int], random_state: int = RANDOM_STATE) -> pd.DataFrame`: uses `StandardScaler.partial_fit` and `SGDClassifier(loss="log_loss", random_state=random_state).partial_fit(classes=[0, 1])` on the initial years. Then for each `Y` it **first** calls `assert_trained_before(seen_years, Y)` and evaluates on `Y`, and **only then** calls `partial_fit` on `Y`. Because each file is a block of one class, the rows of each training year are permuted **within that year** with `np.random.default_rng(random_state)` before `partial_fit`. This never mixes years. `class_weight` is not used here, because `partial_fit` does not support `"balanced"`. A static `SGDClassifier` (fitted only on the initial years) is the matching never-updated baseline.
298	- Every function returns rows with the columns `approach` (`static`, `retrain_expanding`, `retrain_window3`, `incremental`), `classifier`, `eval_year`, `train_years` (as a string, e.g. `"2014-2018"`), `n_train_rows`, `n_eval_rows`, `accuracy`, `precision`, `recall`, `f1`.
299	- `compare_approaches(results: pd.DataFrame) -> pd.DataFrame`: a wide accuracy table (year × approach/classifier), plus the mean accuracy over 2017–2021 per approach.
300	- `main` runs static, expanding retraining and sliding (`window=3`) retraining for both classifiers, and optionally incremental learning. It saves `results/step7_sustainable_results.csv` and `results/step7_comparison.csv`.
301	
302	**Files created/changed:** `src/sustainable.py` (new), `src/main.py`, `docs/step7_sustainable_approach.md` (the approaches tried, the per-year results compared with the static model, and conclusions for the one-page report).
303	
304	**Data split / leakage notes:** A model evaluated on year `Y` has only been trained, scaled or `partial_fit` on years `< Y`. This is asserted in code before every evaluation. Each retrained model gets a new scaler fitted on its own training years. The incremental learner evaluates `Y` **before** it updates on `Y`. The within-year permutation for SGD only touches rows that are already allowed for training.
305	
306	**How it will be tested** (`tests/test_step7_sustainable.py`; log in `tests/step7_test_log.md`):
307	- *Synthetic (a few years, small data):*
308	  - `assert_trained_before` raises for `([2016, 2017], 2017)`, for `([2018], 2017)` and for `([], 2017)`, and passes for `([2014, 2015, 2016], 2017)`.
309	  - For every output row of every approach, every year in `train_years` is less than `eval_year`.
310	  - Expanding window: for eval year Y the training years are `first_train_year … Y−1`. With `window=3` there are exactly 3 years, ending at Y−1.
311	  - A spy on `fit`/`partial_fit` records the years of the rows passed in, and no rows of year Y are seen before Y is predicted.
312	  - The static approach fits exactly once per classifier.
313	  - Each retraining uses a new scaler: its `mean_` equals the mean over that window's years only.
314	  - The incremental learner's prediction for Y is the same whether or not Y's rows are present in the data after Y.
315	  - Results are reproducible with `RANDOM_STATE`.
316	- *Real data (required if `input_data/` exists; may read `results/step7_sustainable_results.csv`):*
317	  - Eval years are 2017–2021 for each approach.
318	  - The expanding window's `n_train_rows` are 54,000 (2017), 72,000 (2018), 90,000 (2019), 93,000 (2020) and 96,000 (2021).
319	  - The static `n_train_rows` are always 54,000.
320	  - `n_eval_rows` are 18,000, 18,000, 3,000, 3,000 and 3,000.
321	  - The static accuracies equal the Step 6 per-year accuracies.
322	
323	**Done when:** The comparison tables come from a real run, `docs/step7_sustainable_approach.md` compares the static and updated models per year and gives conclusions, and the Step 7 tests pass.
324	
325	---
326	
327	## Workflow: build → review → test → decide → fix (R9, R10, R19)
328	
329	Each of Steps 1–7 gets **its own cycle** and its own required files: `docs/stepN_*.md`, `reviews/stepN_review.md` and `tests/stepN_test_log.md`.
330	
331	1. **Build:** a fresh builder session implements step N and writes `docs/stepN_*.md` from a real run. Commit `[builder] ...`.
332	2. **Review:** `git diff <commit before step N> HEAD -- src/ > reviews/stepN.diff`. A fresh reviewer session (seeing only `AGENTS.md`, `PLAN.md` and the diff) writes `reviews/stepN_review.md`. Commit `[reviewer] Step N review`.
333	3. **Test:** a fresh tester session (seeing only `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` and the `src/` signatures) writes `tests/test_stepN_<topic>.py`, runs it, and writes `tests/stepN_test_log.md`. Commit `[tester] ...`.
334	4. **Decide:** the lead records every review finding and every failing test as Accepted or Rejected, with a reason, in the decision log at the end of `reviews/stepN_review.md`. Commit `[lead] Step N decision log`.
335	5. **Fix:** a builder session gets only the accepted items and fixes them. It never edits `tests/`. Commit `[builder] Fix step N review/test findings`.
336	6. **Re-test:** the tester re-runs the tests and **appends** the new run to `tests/stepN_test_log.md`, keeping the failed runs.
337	
338	- **Commits** start with `[builder]`, `[reviewer]`, `[tester]` or `[lead]`. History is never squashed or rewritten.
339	- **Step 0:** the original `PLAN.md` (v1) and this revised `PLAN.md` (v2) are both committed, separately, **before** Step 1 starts.
340	- **Transcripts:** every agent session is exported to `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`, unedited except for removing secrets or personal information.
341	- If a signature has to change while building, the builder says so in its report, and the lead updates this plan before the tester session.
342	
343	## Open questions
344	
345	None block Step 1. The facts that were open in v1 (data location, file names, labels, years, shapes, metric, Python version, entry point) are now answered by `AGENTS.md` and `ASSIGNMENT.md` (R11). Two choices are left to the evidence from real runs and will be recorded in the step reports:
346	1. **Runtime (Steps 2 and 7):** if the full KS runs or the Random Forest retraining on up to 96,000 rows are too slow, use the `max_rows_per_year` subsample (Step 2) or fewer trees (Step 7), and say so in the report.
347	2. **Incremental learning (Step 7):** it is optional. It is done if time allows, after the required periodic retraining.
348	
````

### Tool result (2026-11-01T19:25:22.641Z)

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

### Tool call: Read (2026-11-01T19:25:24.329Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\src\\main.py"
}
```

### Tool result (2026-11-01T19:25:24.385Z)

```
1	"""Entry point: ``python -m src.main``.
2	
3	Runs the project steps in order. So far Step 1 (Prepare the Data),
4	Step 2 (Handle Data Drift) and Step 3 (Preprocess Data) are implemented.
5	
6	Usage::
7	
8	    python -m src.main               # all implemented steps
9	    python -m src.main --skip-drift  # skip the slow Step 2 drift analysis
10	"""
11	
12	from __future__ import annotations
13	
14	import argparse
15	import logging
16	import time
17	from pathlib import Path
18	
19	import pandas as pd
20	
21	from src import config
22	from src.data_loading import (
23	    get_feature_columns,
24	    load_dataset,
25	    summarize_dataset,
26	    validate_dataset,
27	)
28	from src.drift import (
29	    LARGE_KS_THRESHOLD,
30	    PIPELINE_KS_METHOD,
31	    drift_pairs,
32	    pairs_to_matrix,
33	    plot_drift_heatmap,
34	    tested_feature_mask,
35	    top_drifting_features,
36	)
37	from src.preprocessing import (
38	    assert_disjoint_years,
39	    split_by_year,
40	    split_features_target,
41	    summarize_split,
42	)
43	
44	logger = logging.getLogger(__name__)
45	
46	
47	def main(
48	    data_dir: Path | None = None,
49	    results_dir: Path | None = None,
50	    run_drift: bool = True,
51	) -> None:
52	    """Run the pipeline.
53	
54	    Args:
55	        data_dir: folder with the CSV files (default: ``config.DATA_DIR``).
56	        results_dir: folder for output tables (default: ``config.RESULTS_DIR``).
57	        run_drift: run the Step 2 drift analysis (about 1.5 min). Step 2 is
58	            for reporting only and nothing later depends on it, so it can be
59	            skipped (``--skip-drift``) when only the later steps are needed.
60	    """
61	    # Resolve the default paths at call time, so tests can pass tmp paths.
62	    data_dir = Path(data_dir) if data_dir is not None else config.DATA_DIR
63	    results_dir = Path(results_dir) if results_dir is not None else config.RESULTS_DIR
64	
65	    # --- Step 1: Prepare the Data --------------------------------------------
66	    # Load all files, drop apkname, add the labels from the file names, combine.
67	    df = load_dataset(data_dir)
68	    logger.info(
69	        "Step 1: %d rows, %d feature columns (+ %d metadata columns), %.1f MB",
70	        len(df),
71	        len(get_feature_columns(df)),
72	        len(config.META_COLUMNS),
73	        df.memory_usage(deep=True).sum() / 1e6,
74	    )
75	
76	    # Check the loaded data against the verified facts (years, files per
77	    # year, rows per file, feature count); stop with ValueError on a mismatch.
78	    validate_dataset(df)
79	
80	    # Summarize per year and save the table used by docs/step1_data_summary.md.
81	    summary = summarize_dataset(df)
82	    logger.info("Step 1 per-year summary:\n%s", summary.to_string(index=False))
83	    results_dir.mkdir(parents=True, exist_ok=True)
84	    summary_path = results_dir / "step1_data_summary.csv"
85	    summary.to_csv(summary_path, index=False)
86	    logger.info("Saved %s", summary_path)
87	
88	    # --- Step 2: Handle Data Drift -------------------------------------------
89	    # Leakage guard 7: the drift results below use every year, including the
90	    # test years, and are for analysis/reporting only. Nothing here is passed
91	    # on to the later steps, which always use all feature columns.
92	    if run_drift:
93	        run_drift_analysis(df, results_dir)
94	    else:
95	        logger.info("Step 2: skipped (run_drift=False / --skip-drift)")
96	
97	    # --- Step 3: Preprocess Data ---------------------------------------------
98	    # Split by year (train 2014-2016, test 2017-2021), separate X and y. The
99	    # StandardScaler is not fitted here: it lives inside each model's
100	    # Pipeline (preprocessing.make_pipeline), so it is fitted in Step 4 on
101	    # the training rows only.
102	    train_df, test_df = run_preprocessing(df, results_dir)
103	
104	
105	
106	# Rows per year for the year x year matrix. 3,000 is the size of the smallest
107	# years (2019-2021), so every pair is compared at the same sample size and the
108	# cells are comparable (review R1). Class-stratified: 1,500 benign + 1,500
109	# malware per year, seeded with RANDOM_STATE.
110	MATRIX_ROWS_PER_YEAR = 3000
111	
112	
113	def run_drift_analysis(
114	    df: pd.DataFrame,
115	    results_dir: Path,
116	    alpha: float = 0.05,
117	    n_top: int = 20,
118	    max_rows_per_year: int | None = MATRIX_ROWS_PER_YEAR,
119	) -> None:
120	    """Step 2: KS drift analysis over all years; saves tables and figures.
121	
122	    The year x year matrices use at most ``max_rows_per_year`` rows per year
123	    (class-stratified, ``RANDOM_STATE``); the training-vs-test comparison
124	    uses all rows. KS p-values use ``method="asymp"``.
125	
126	    Writes ``step2_drift_mean_ks.csv``, ``step2_drift_mean_ks_tested.csv``,
127	    ``step2_drift_share_significant.csv``, ``step2_drift_pairs.csv``,
128	    ``step2_top_drifting_features.csv``, ``step2_train_vs_test_summary.csv``
129	    and ``step2_drift_mean_ks.png`` to ``results_dir``.
130	    """
131	    start = time.perf_counter()
132	    results_dir.mkdir(parents=True, exist_ok=True)
133	    years = list(config.ALL_YEARS)
134	
135	    # 1. Year x year drift over 2014-2021 on equal-size, class-stratified
136	    #    subsamples. The KS statistic is the main measure; the share of
137	    #    features with p < alpha is secondary and uncorrected.
138	    pairs = drift_pairs(
139	        df, years, alpha=alpha, max_rows_per_year=max_rows_per_year,
140	        method=PIPELINE_KS_METHOD,
141	    )
142	    mean_ks = pairs_to_matrix(pairs, years, "mean_ks_all")
143	    mean_ks_tested = pairs_to_matrix(pairs, years, "mean_ks_tested")
144	    share_sig = pairs_to_matrix(pairs, years, "share_p_below_alpha")
145	    logger.info("Step 2 mean KS over all features (year x year):\n%s", mean_ks.round(4))
146	    logger.info(
147	        "Step 2 mean KS over tested features (year x year):\n%s",
148	        mean_ks_tested.round(4),
149	    )
150	    logger.info(
151	        "Step 2 uncorrected share of features with p < %.2f (year x year):\n%s",
152	        alpha, share_sig.round(3),
153	    )
154	    pairs.to_csv(results_dir / "step2_drift_pairs.csv", index=False)
155	    mean_ks.to_csv(results_dir / "step2_drift_mean_ks.csv")
156	    mean_ks_tested.to_csv(results_dir / "step2_drift_mean_ks_tested.csv")
157	    share_sig.to_csv(results_dir / "step2_drift_share_significant.csv")
158	    rows_label = (
159	        f"{max_rows_per_year:,} rows per year" if max_rows_per_year else "all rows"
160	    )
161	    plot_drift_heatmap(
162	        mean_ks,
163	        results_dir / "step2_drift_mean_ks.png",
164	        f"Mean KS statistic over all {len(get_feature_columns(df)):,} features\n"
165	        f"(year x year, {rows_label}, class-stratified)",
166	    )
167	
168	    # 2. Training years (pooled, all rows) vs. each test year (all rows), for
169	    #    every feature. The full ranking gives a per-year summary; the top
170	    #    n_top features are saved per year.
171	    n_features = len(get_feature_columns(df))
172	    ranked = top_drifting_features(
173	        df, config.TRAIN_YEARS, config.TEST_YEARS, n=n_features,
174	        method=PIPELINE_KS_METHOD,
175	    )
176	    top = ranked.groupby("compare_year", sort=True).head(n_top).reset_index(drop=True)
177	    top.to_csv(results_dir / "step2_top_drifting_features.csv", index=False)
178	
179	    # 3. One summary row per test year: sample sizes, features tested, mean KS
180	    #    over all and over tested features, max KS, the uncorrected share of
181	    #    p < alpha, and the number of features with a large KS statistic.
182	    train_label = f"{config.TRAIN_YEARS[0]}-{config.TRAIN_YEARS[-1]}"
183	    year_counts = df[config.YEAR_COLUMN].value_counts()
184	    n_reference = int(year_counts.loc[list(config.TRAIN_YEARS)].sum())
185	    rows = []
186	    for year, group in ranked.groupby("compare_year", sort=True):
187	        tested = tested_feature_mask(df, config.TRAIN_YEARS, [year])
188	        stats = group.set_index("feature")["ks_statistic"]
189	        rows.append({
190	            "reference_years": train_label,
191	            "compare_year": int(year),
192	            "n_rows_reference": n_reference,
193	            "n_rows_compare": int(year_counts.loc[year]),
194	            "n_features_tested": int(tested.sum()),
195	            "mean_ks_all": float(stats.mean()),
196	            "mean_ks_tested": float(stats.loc[tested[tested].index].mean()),
197	            "max_ks": float(stats.max()),
198	            "share_p_below_alpha_uncorrected": float((group["p_value"] < alpha).mean()),
199	            f"n_ks_above_{LARGE_KS_THRESHOLD:g}": int((stats > LARGE_KS_THRESHOLD).sum()),
200	        })
201	    summary = pd.DataFrame(rows)
202	    summary.to_csv(results_dir / "step2_train_vs_test_summary.csv", index=False)
203	    logger.info(
204	        "Step 2 training years %s vs. each test year (all rows):\n%s",
205	        train_label, summary.round(4).to_string(index=False),
206	    )
207	
208	    logger.info(
209	        "Step 2 done in %.1f s; saved drift tables and heatmap to %s",
210	        time.perf_counter() - start, results_dir,
211	    )
212	
213	
214	def run_preprocessing(
215	    df: pd.DataFrame,
216	    results_dir: Path,
217	    train_years: tuple[int, ...] = config.TRAIN_YEARS,
218	    test_years: tuple[int, ...] = config.TEST_YEARS,
219	) -> tuple[pd.DataFrame, pd.DataFrame]:
220	    """Step 3: split ``df`` by year, check the split and save its summary.
221	
222	    Writes ``step3_split_summary.csv`` to ``results_dir`` and returns
223	    ``(train_df, test_df)``; both still hold the metadata columns, so later
224	    steps can score each test year separately.
225	    """
226	    # Leakage guard 1 (also checked inside split_by_year): the training and
227	    # test years must be disjoint and non-empty.
228	    assert_disjoint_years(train_years, test_years)
229	
230	    # Time-based split on the year column only: no shuffle, no sampling.
231	    train_df, test_df = split_by_year(df, train_years, test_years)
232	
233	    # Separate the features from the target. This also checks that no
234	    # metadata column or apkname is a feature (guard 5) and that y is 0/1.
235	    X_train, y_train = split_features_target(train_df)
236	    X_test, y_test = split_features_target(test_df)
237	    logger.info(
238	        "Step 3: X_train %s (%s), y_train %s; X_test %s (%s), y_test %s",
239	        X_train.shape, X_train.dtypes.iloc[0], y_train.shape,
240	        X_test.shape, X_test.dtypes.iloc[0], y_test.shape,
241	    )
242	    logger.info(
243	        "Step 3: train malware share %.3f, test malware share %.3f",
244	        float(y_train.mean()), float(y_test.mean()),
245	    )
246	    # X/y are rebuilt from train_df/test_df where they are needed, so the
247	    # float32 copies are not kept in memory here.
248	    del X_train, y_train, X_test, y_test
249	
250	    # Save the split summary (totals and per year) for the Step 3 report.
251	    summary = summarize_split(train_df, test_df)
252	    logger.info("Step 3 split summary:\n%s", summary.to_string(index=False))
253	    results_dir.mkdir(parents=True, exist_ok=True)
254	    summary_path = results_dir / "step3_split_summary.csv"
255	    summary.to_csv(summary_path, index=False)
256	    logger.info("Saved %s", summary_path)
257	    return train_df, test_df
258	
259	
260	def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
261	    """Parse the command-line options of ``python -m src.main``."""
262	    parser = argparse.ArgumentParser(
263	        prog="python -m src.main",
264	        description="Run the IT348 Project 2 pipeline (Steps 1-7).",
265	    )
266	    parser.add_argument(
267	        "--skip-drift",
268	        action="store_true",
269	        help="skip the Step 2 drift analysis (reporting only, about 1.5 min)",
270	    )
271	    return parser.parse_args(argv)
272	
273	
274	if __name__ == "__main__":
275	    logging.basicConfig(
276	        level=logging.INFO,
277	        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
278	    )
279	    args = parse_args()
280	    main(run_drift=not args.skip_drift)
281	
```

### Tool call: Bash (2026-11-01T19:25:25.512Z)

```
{
  "command": "cat src/config.py && grep -n \"def get_feature_columns\" -A 15 src/data_loading.py && git log --oneline -8 && git tag | grep step3",
  "description": "Show config, feature-column helper, log and tags"
}
```

### Tool result (2026-11-01T19:25:26.201Z)

```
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
164-    The ``source_file`` column is returned as a ``category`` dtype.
165-
b417c35 [builder] Step 3 transcript
eaf89ae [builder] Step 3: write preprocessing report from real runs
f6005b7 [builder] PLAN: record Step 3 additions (--skip-drift option, run_preprocessing, helpers, summary columns)
c863600 [builder] Step 3: run the year split in main, save split summary, add --skip-drift option
e826b82 [builder] Step 3: add preprocessing module (year split, X/y separation, scaler Pipeline)
d6f3044 [student] Step 2 decision log confirmed after walkthrough
0c98bb2 [tester] Step 2 logged harness run after fixes
cd22dc7 [tester] Step 1 re-test after R4 (harness Run 1): 80 passed
step3-start
```

### Tool call: Write (2026-11-01T19:26:02.552Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step3_review.md",
  "content": "# Step 3 Review: Preprocess Data for Model Training\n\n- Reviewer transcript: transcripts/20_2026-11-01_reviewer_step3.md\n- What was reviewed: the diff from step3-start to commit b417c35 (`.harness/diffs/step3_diff.patch`: `src/preprocessing.py` new, `src/main.py` changed), checked against `AGENTS.md` and `PLAN.md` (Step 3 and leakage guards 1-5).\n\nSummary of the three focus checks:\n- **Scaler fit on training years only:** yes, by design. Step 3 does not fit anything. `make_pipeline` returns a new `StandardScaler` and a `clone` of the model in a `Pipeline`, so fitting happens in Step 4 on whatever rows are passed to `fit`. Nothing in this diff calls `fit` or `fit_transform`, and there is no `train_test_split` or `shuffle`. Whether Step 4 really passes only training rows can only be checked in the Step 4 diff.\n- **Train and test share no years:** yes. `assert_disjoint_years` runs in `run_preprocessing` and again in `split_by_year`, the rows of each part are checked against their own years (guard 2), and missing years raise. I found no leakage path.\n- **Same feature columns, same order:** yes in the current run, because both parts come from the same `df` and `get_feature_columns` keeps column order. Nothing checks this explicitly, though (see comment 3).\n\n## Comments (reviewer)\n\nOne row per issue. Number the rows 1, 2, 3, ...\n\n| # | Severity | Location | Issue | Suggested fix |\n| --- | --- | --- | --- | --- |\n| 1 | Medium | `src/main.py` `run_preprocessing` (lines 231-248) and `src/preprocessing.py` `split_by_year` (lines 269-270) | High peak memory, against the `AGENTS.md` memory note. `split_by_year` makes `.copy()` of both parts, so with `df` still alive in `main` the full feature matrix (99,000 x 1,848 int32, about 730 MB) is held twice. `run_preprocessing` then builds float32 `X_train` and `X_test` (another ~730 MB) only to log their shapes, deletes them, and the comment says they are rebuilt later anyway. Peak is roughly 2.2 GB for Step 3 alone, and the cast is done twice over the whole run. I did not measure this; the numbers are from the shapes. | Do not build `X`/`y` just for logging: log `len(train_df)`, `len(get_feature_columns(train_df))` and `train_df[LABEL_COLUMN].mean()` instead, or return `X_train, y_train, X_test, y_test` from `run_preprocessing` so they are built once and reused in Step 4-6. Consider `del df` in `main` after the split (if later steps do not need it; Step 7 does, so check first), or document why the copies are needed. |\n| 2 | Low | `src/preprocessing.py` `split_features_target`, lines 311-315 | The guard 5 check can never fail. `feature_columns` comes from `get_feature_columns`, which already removes `META_COLUMNS` and `ID_COLUMN` (`src/data_loading.py` line 156), so `leaked` is always empty. The comment presents it as a real guard, which overstates what is checked. | Either check something independent (e.g. that every column in `X` is a numeric dtype, or that `X.shape[1] == config.N_FEATURES` when running on the real data), or reword the comment to say the exclusion is done by `get_feature_columns` and this line is only a double check. |\n| 3 | Low | `src/main.py` `run_preprocessing`; `src/preprocessing.py` `summarize_split` | No explicit check that `X_train` and `X_test` have the same columns in the same order. It holds today because both parts come from one `df`, and scikit-learn will complain at `predict` if names differ, but Step 6/7 will call `split_features_target` on different slices, and an explicit check would make the guarantee visible and fail early with a clear message. `summarize_split` also computes `n_features` per part without comparing them. | In `run_preprocessing` (or a small helper), raise `ValueError` if `list(X_train.columns) != list(X_test.columns)`. |\n| 4 | Low | `src/main.py` `main`, lines 102-105 | `train_df, test_df` are assigned but never used, and there are three blank lines after the call (PEP 8 E303). Fine as a placeholder for Step 4, but linters will flag it. | Remove the extra blank line; either use the values in Step 4 or add a short comment that they are consumed by Step 4. |\n| 5 | Low | `src/preprocessing.py` `split_by_year`, lines 275-276 | The shared-index check raises \"Train and test parts share row index labels\" whenever `df` has a non-unique index, even if the years are disjoint and no row is actually shared. With `load_dataset` (`ignore_index=True`) this cannot happen, so it is only a problem for callers that pass other frames (e.g. tests or Step 7 concatenations); the error would then be misleading. | Check `df.index.is_unique` first and raise a clear error (\"df index must be unique\") before the overlap check, or document that `df` must have a unique index. |\n"
}
```

### Tool result (2026-11-01T19:26:02.636Z)

```
File created successfully at: C:\Users\micha\IT348_Project2\reviews\step3_review.md (file state is current in your context — no need to Read it back)
```

### Tool call: Bash (2026-11-01T19:26:05.695Z)

```
{
  "command": "cat >> reviews/step3_review.md <<'EOF'\n\n## Decision log (student)\n\nOne row per comment above, with the same number. Decision is Accepted or Rejected. For accepted comments, add the commit that fixed it.\n\n| # | Decision | Reason | Fixed in commit |\n| --- | --- | --- | --- |\nEOF\ngit add reviews/step3_review.md && git commit -q -m \"[reviewer] Step 3 review\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\" && git log --oneline -1 && git status --short",
  "description": "Add decision log section and commit review"
}
```

### Tool result (2026-11-01T19:26:07.806Z)

```
warning: in the working copy of 'reviews/step3_review.md', LF will be replaced by CRLF the next time Git touches it
442a005 [reviewer] Step 3 review
?? materials/
?? notes/
```

### Tool call: SubagentHandback (2026-11-01T19:26:16.275Z)

```
{
  "message": "I wrote the Step 3 review and committed it as `442a005 [reviewer] Step 3 review`. The commit contains only `reviews/step3_review.md`, and no code changed. The Decision log table is empty for the student to fill in.\n\nI read only `AGENTS.md`, `PLAN.md`, the template, `.harness/diffs/step3_diff.patch`, and for context `src/main.py`, `src/config.py` and `get_feature_columns` in `src/data_loading.py`. I did not open `docs/`, `transcripts/`, `tests/` or other reviews.\n\n**The three focus checks all pass:**\n- **Scaler fit on training years only:** yes, by design. Step 3 fits nothing. `make_pipeline` builds a new `StandardScaler` plus a clone of the model inside a `Pipeline`, and nothing calls `fit`, `fit_transform`, `train_test_split` or `shuffle`. Whether only training rows go to `fit` can only be checked in the Step 4 diff.\n- **No shared years between train and test:** yes. `assert_disjoint_years` runs twice, each part's rows are checked against its own years, and a requested year with no rows raises an error. I found no way for test data to leak into training.\n- **Same feature columns in the same order:** yes for the current run, because both parts come from the same dataframe. Nothing checks it explicitly (comment 3).\n\n**Comments (1 Medium, 4 Low):**\n1. **Medium – memory use** (`run_preprocessing`, `split_by_year`). `split_by_year` copies both parts while the full dataframe is still held. `run_preprocessing` then builds float32 copies of X only to log their shapes, deletes them, and a comment says they get rebuilt later. Estimated peak is about 2.2 GB; I worked this out from the array sizes and did not measure it.\n2. **Low – a check that can never fail.** The metadata/`apkname` check in `split_features_target` (guard 5) always passes, because `get_feature_columns` has already removed those columns.\n3. **Low – no explicit column check.** Nothing confirms that the train and test X have the same columns in the same order.\n4. **Low – placeholder code in `main`.** `train_df` and `test_df` are assigned but not used yet, and there are three blank lines after the call (PEP 8 E303).\n5. **Low – misleading error.** The shared-index check in `split_by_year` reports a leakage error whenever the input has a non-unique index, even if no row is shared. The normal pipeline cannot trigger this, but other callers could.\n\nThe review is at `C:\\Users\\micha\\IT348_Project2\\reviews\\step3_review.md`."
}
```

### Tool result (2026-11-01T19:26:17.087Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
