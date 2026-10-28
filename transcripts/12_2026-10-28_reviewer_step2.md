# Session 12: Reviewer, Step 2

_Exported from `agent-a263dcba24d656508.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-10-28T21:36:35.096Z)

You are the Reviewer for IT348 Project 2. The project root is C:\Users\micha\IT348_Project2. This is a fresh session: you have not seen any other agent's conversation, and you must not ask for one.

First read .claude/agents/reviewer.md, your role definition, and follow it exactly. This is the **Step 2 review** (N = 2). Read ONLY these files:
1. AGENTS.md, the project context file
2. PLAN.md (focus on "Step 2: Handle Data Drift", the leakage guards and the module layout)
3. reviews/step2.diff, the git diff of the Step 2 code changes

Do not open any other file: not src/ directly, not docs/, not tests/, not results/, not input_data/. Do not run commands. Do not edit anything except your report.

Review the diff for:
- **Bugs:** e.g. a wrong KS usage, wrong handling of constant or all-zero features, or a matrix that isn't symmetric or doesn't have a zero diagonal.
- **Leakage:** drift statistics used for feature selection or anything else that feeds a model, or metadata such as label, year, source_file or apkname being tested as features.
- **Statistical problems:** e.g. a misleading summary statistic, multiple-testing issues with the p < 0.05 share, or p-values handled wrongly.
- **Performance and memory problems.**
- **Unclear code or missing comments.**
- **Plan mismatch:** names, signatures and behaviour compared with the Step 2 spec in PLAN.md.

Write reviews/step2_review.md in the exact format given in reviewer.md: findings R1, R2, …, a verdict, and an empty Decision log. Then reply with a short summary of the findings by severity.

## User (2026-10-28T21:36:35.128Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

### Tool call: Read (2026-10-28T21:36:36.895Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\.claude\\agents\\reviewer.md"
}
```

### Tool result (2026-10-28T21:36:36.944Z)

````
1	---
2	name: reviewer
3	description: Reviewer agent for IT348 Project 2. Runs as a fresh session. Step 0 reviews the plan (assignment, AGENTS.md, PLAN.md); after each later step it sees only AGENTS.md, PLAN.md and that step's git diff, then writes a report in reviews/.
4	model: opus
5	tools: Read, Write
6	---
7	
8	You are the **Reviewer** for IT348 Project 2.
9	
10	## Your inputs (and nothing else)
11	Your prompt tells you the step number N.
12	- **Step 0 (plan review):** read only `ASSIGNMENT.md`, `AGENTS.md` and `PLAN.md`.
13	- **Steps 1–7:** read only `AGENTS.md` (the project context file), `PLAN.md` and `reviews/stepN.diff` (the git diff of this step's code changes).
14	
15	Do not open any other file in the repository. You have not seen the Builder's conversation, and you must not ask for it.
16	
17	## Your job
18	**Step 0:** check the plan for steps from `ASSIGNMENT.md` that are missing or changed, for data leakage between years, and for anything that does not match the assignment or `AGENTS.md`. Also check whether each step can be tested and whether it lists its required report files.
19	
20	**Steps 1–7:** review the diff against `AGENTS.md` and `PLAN.md`. Look for:
21	- **Bugs**: logic errors, wrong indexing, crashes, mishandled edge cases.
22	- **Data leakage between years**: test-year data used in training, a scaler or other step fitted on test years, target information in the features (`label`, `year`, file name, `apkname`), random splits where splits must be by year, and in Step 7 a model trained on the year it is evaluated on.
23	- **Wrong metrics**: the wrong metric, a metric computed on the wrong split, the wrong positive class or averaging, or accuracy not reported as the primary metric.
24	- **Unclear code**: poor names, missing comments for major steps, dead or duplicated code, violations of the conventions in `AGENTS.md`.
25	- **Plan mismatch**: anything this step was supposed to do and doesn't, or does differently.
26	
27	## Output
28	Write `reviews/step0_plan_review.md` for Step 0, or `reviews/stepN_review.md` (e.g. `reviews/step1_review.md`), in exactly this format:
29	
30	```markdown
31	# Step N Review
32	
33	**Summary:** <one line on what was reviewed>
34	
35	## Findings
36	| ID | Severity | Category | File:line | Problem | Suggested fix |
37	|----|----------|----------|-----------|---------|---------------|
38	| R1 | High/Medium/Low | Bug / Leakage / Metric / Clarity / Plan | ... | ... | ... |
39	
40	**Verdict:** Approve / Approve with fixes / Needs rework
41	
42	## Decision log
43	_Filled in by the project lead, not the reviewer._
44	| ID | Source | Decision | Reason |
45	|----|--------|----------|--------|
46	```
47	
48	If there are no problems in a category, say so. Do not edit any other file, and do not fill in the decision log.
49	
````

### Tool call: Read (2026-10-28T21:36:37.349Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\AGENTS.md"
}
```

### Tool result (2026-10-28T21:36:37.435Z)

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

### Tool call: Read (2026-10-28T21:36:38.104Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md"
}
```

### Tool call: Read (2026-10-28T21:36:38.134Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step2.diff"
}
```

### Tool result (2026-10-28T21:36:38.182Z)

```
1	diff --git a/requirements.txt b/requirements.txt
2	index 99ce1d4..7955c6b 100644
3	--- a/requirements.txt
4	+++ b/requirements.txt
5	@@ -4,3 +4,4 @@ numpy>=1.26
6	 scikit-learn>=1.4
7	 scipy>=1.12
8	 pytest>=8.0
9	+matplotlib>=3.8
10	diff --git a/src/drift.py b/src/drift.py
11	new file mode 100644
12	index 0000000..694b56e
13	--- /dev/null
14	+++ b/src/drift.py
15	@@ -0,0 +1,248 @@
16	+"""Step 2: Handle Data Drift.
17	+
18	+Measures feature drift across the years with the two-sample
19	+Kolmogorov-Smirnov (KS) test (``scipy.stats.ks_2samp``):
20	+
21	+- ``ks_drift``: KS test of every feature between two groups of years.
22	+- ``drift_matrix``: year x year matrices of the mean KS statistic and of the
23	+  share of features whose KS p-value is below ``alpha``.
24	+- ``top_drifting_features``: the features that drift most between the
25	+  reference (training) years and each later year.
26	+- ``plot_drift_heatmap``: optional figure of a year x year matrix.
27	+
28	+Leakage guard 7 (PLAN.md, R14): these results are for analysis and reporting
29	+only. They read every year, including the test years, so they must never be
30	+used to select, drop or weight features or to choose models. Only
31	+``src/main.py`` imports this module.
32	+"""
33	+
34	+from __future__ import annotations
35	+
36	+import logging
37	+import warnings
38	+from collections.abc import Sequence
39	+from itertools import combinations
40	+from pathlib import Path
41	+
42	+import numpy as np
43	+import pandas as pd
44	+from scipy.stats import ks_2samp
45	+
46	+from src.config import YEAR_COLUMN
47	+from src.data_loading import get_feature_columns
48	+
49	+logger = logging.getLogger(__name__)
50	+
51	+KS_COLUMNS = ["feature", "ks_statistic", "p_value"]
52	+TOP_COLUMNS = [
53	+    "compare_year",
54	+    "feature",
55	+    "ks_statistic",
56	+    "p_value",
57	+    "mean_reference",
58	+    "mean_compare",
59	+]
60	+
61	+
62	+def _year_rows(df: pd.DataFrame, years: Sequence[int], features: list[str]) -> np.ndarray:
63	+    """Return the feature values of the rows whose year is in ``years``.
64	+
65	+    Raises:
66	+        ValueError: if ``years`` is empty or no row has one of those years.
67	+    """
68	+    years = [int(y) for y in years]
69	+    if not years:
70	+        raise ValueError("An empty list of years was given")
71	+    mask = df[YEAR_COLUMN].isin(years).to_numpy()
72	+    if not mask.any():
73	+        raise ValueError(f"No rows found for years {years}")
74	+    return df.loc[mask, features].to_numpy()
75	+
76	+
77	+def _ks_arrays(a: np.ndarray, b: np.ndarray, features: list[str]) -> pd.DataFrame:
78	+    """Run the KS test column by column on two 2-D arrays (rows x features).
79	+
80	+    Columns that are constant **and equal** in both samples (for these count
81	+    features, mostly API calls that are never used, i.e. all zero) cannot
82	+    drift: they get statistic 0.0 and p-value 1.0 without calling scipy.
83	+    Every other column is tested with ``scipy.stats.ks_2samp`` (default
84	+    two-sided test and ``method="auto"``).
85	+    """
86	+    n_features = len(features)
87	+    stats = np.zeros(n_features, dtype=np.float64)
88	+    pvals = np.ones(n_features, dtype=np.float64)
89	+
90	+    # 1. Find the columns that are constant and equal in both samples.
91	+    a_min, a_max = a.min(axis=0), a.max(axis=0)
92	+    b_min, b_max = b.min(axis=0), b.max(axis=0)
93	+    constant_equal = (a_min == a_max) & (b_min == b_max) & (a_min == b_min)
94	+    to_test = np.flatnonzero(~constant_equal)
95	+
96	+    # 2. Run the KS test on the remaining columns. scipy vectorizes over
97	+    #    axis=0, giving the same result as one call per column. For mid-size
98	+    #    samples, method="auto" tries the exact p-value first and falls back
99	+    #    to the asymptotic one with a RuntimeWarning; that fallback is
100	+    #    expected here, so the warning is silenced.
101	+    if to_test.size:
102	+        with warnings.catch_warnings():
103	+            warnings.filterwarnings(
104	+                "ignore", message=".*Exact calculation unsuccessful.*",
105	+                category=RuntimeWarning,
106	+            )
107	+            result = ks_2samp(a[:, to_test], b[:, to_test], axis=0)
108	+        stats[to_test] = np.atleast_1d(result.statistic)
109	+        pvals[to_test] = np.atleast_1d(result.pvalue)
110	+
111	+    return pd.DataFrame({"feature": features, "ks_statistic": stats, "p_value": pvals})
112	+
113	+
114	+def _sort_by_statistic(table: pd.DataFrame) -> pd.DataFrame:
115	+    """Sort by KS statistic (descending), ties broken by feature name."""
116	+    return table.sort_values(
117	+        ["ks_statistic", "feature"], ascending=[False, True], kind="mergesort"
118	+    ).reset_index(drop=True)
119	+
120	+
121	+def ks_drift(
122	+    df: pd.DataFrame, years_a: Sequence[int], years_b: Sequence[int]
123	+) -> pd.DataFrame:
124	+    """Two-sample KS test of every feature between ``years_a`` and ``years_b``.
125	+
126	+    Metadata columns (``label``, ``year``, ``source_file``) and ``apkname``
127	+    are never tested.
128	+
129	+    Returns:
130	+        Columns ``feature``, ``ks_statistic``, ``p_value``, sorted by
131	+        ``ks_statistic`` (descending).
132	+
133	+    Raises:
134	+        ValueError: if either list of years is empty or has no rows.
135	+    """
136	+    features = get_feature_columns(df)
137	+    a = _year_rows(df, years_a, features)
138	+    b = _year_rows(df, years_b, features)
139	+    return _sort_by_statistic(_ks_arrays(a, b, features))
140	+
141	+
142	+def drift_matrix(
143	+    df: pd.DataFrame, years: Sequence[int], alpha: float = 0.05
144	+) -> tuple[pd.DataFrame, pd.DataFrame]:
145	+    """Year x year drift matrices over every pair of ``years``.
146	+
147	+    For each pair of years, every feature is KS-tested (one year's rows
148	+    against the other's). Two summaries are kept:
149	+
150	+    - the **mean KS statistic** over all features, and
151	+    - the **share of features with p < alpha**.
152	+
153	+    Constant-and-equal features count as statistic 0 / not significant.
154	+
155	+    Returns:
156	+        ``(mean_ks, share_significant)``: both symmetric, indexed and
157	+        columned by year, with a 0.0 diagonal.
158	+    """
159	+    years = [int(y) for y in years]
160	+    features = get_feature_columns(df)
161	+
162	+    # 1. Extract each year's feature values once, instead of once per pair.
163	+    per_year = {year: _year_rows(df, [year], features) for year in years}
164	+
165	+    mean_ks = pd.DataFrame(0.0, index=years, columns=years)
166	+    share_sig = pd.DataFrame(0.0, index=years, columns=years)
167	+    for matrix in (mean_ks, share_sig):
168	+        matrix.index.name = YEAR_COLUMN
169	+        matrix.columns.name = YEAR_COLUMN
170	+
171	+    # 2. KS-test every pair once and fill both halves (the test is symmetric).
172	+    for year_a, year_b in combinations(years, 2):
173	+        table = _ks_arrays(per_year[year_a], per_year[year_b], features)
174	+        mean_stat = float(table["ks_statistic"].mean())
175	+        share = float((table["p_value"] < alpha).mean())
176	+        mean_ks.loc[year_a, year_b] = mean_ks.loc[year_b, year_a] = mean_stat
177	+        share_sig.loc[year_a, year_b] = share_sig.loc[year_b, year_a] = share
178	+        logger.info(
179	+            "KS %d vs %d: mean statistic %.4f, share p<%.2f %.3f",
180	+            year_a, year_b, mean_stat, alpha, share,
181	+        )
182	+    return mean_ks, share_sig
183	+
184	+
185	+def top_drifting_features(
186	+    df: pd.DataFrame,
187	+    reference_years: Sequence[int],
188	+    compare_years: Sequence[int],
189	+    n: int = 20,
190	+) -> pd.DataFrame:
191	+    """The ``n`` most-drifting features between the reference years and each compare year.
192	+
193	+    The rows of all ``reference_years`` (pooled, e.g. the training years
194	+    2014-2016) are KS-tested against the rows of each compare year on its own.
195	+
196	+    Returns:
197	+        Columns ``compare_year``, ``feature``, ``ks_statistic``, ``p_value``,
198	+        ``mean_reference``, ``mean_compare``; at most ``n`` rows per compare
199	+        year, sorted by ``ks_statistic`` (descending) within each year.
200	+    """
201	+    if n < 1:
202	+        raise ValueError(f"n must be at least 1, got {n}")
203	+    features = get_feature_columns(df)
204	+
205	+    # 1. The pooled reference sample and its per-feature means.
206	+    reference = _year_rows(df, reference_years, features)
207	+    reference_means = pd.Series(reference.mean(axis=0), index=features)
208	+
209	+    parts = []
210	+    for year in compare_years:
211	+        # 2. KS-test the reference against this one year and keep the top n.
212	+        compare = _year_rows(df, [year], features)
213	+        table = _sort_by_statistic(_ks_arrays(reference, compare, features)).head(n)
214	+        compare_means = pd.Series(compare.mean(axis=0), index=features)
215	+
216	+        # 3. Add the mean count in each sample, to show the direction of drift.
217	+        table.insert(0, "compare_year", int(year))
218	+        table["mean_reference"] = reference_means.loc[table["feature"]].to_numpy()
219	+        table["mean_compare"] = compare_means.loc[table["feature"]].to_numpy()
220	+        parts.append(table)
221	+        logger.info(
222	+            "Top drifting feature vs %d: %s (KS %.4f)",
223	+            year, table["feature"].iloc[0], table["ks_statistic"].iloc[0],
224	+        )
225	+
226	+    if not parts:
227	+        return pd.DataFrame(columns=TOP_COLUMNS)
228	+    return pd.concat(parts, ignore_index=True)[TOP_COLUMNS]
229	+
230	+
231	+def plot_drift_heatmap(matrix: pd.DataFrame, path: Path, title: str) -> None:
232	+    """Save a heatmap of a year x year drift matrix as a PNG at ``path``.
233	+
234	+    matplotlib is imported here (not at module import time) and uses the
235	+    non-interactive ``Agg`` backend, so no display is needed.
236	+    """
237	+    import matplotlib
238	+
239	+    matplotlib.use("Agg")
240	+    import matplotlib.pyplot as plt
241	+
242	+    path = Path(path)
243	+    path.parent.mkdir(parents=True, exist_ok=True)
244	+    values = matrix.to_numpy(dtype=float)
245	+    labels = [str(y) for y in matrix.index]
246	+
247	+    fig, ax = plt.subplots(figsize=(7, 6))
248	+    image = ax.imshow(values, cmap="viridis")
249	+    ax.set_xticks(range(len(labels)), labels=labels)
250	+    ax.set_yticks(range(len(labels)), labels=labels)
251	+    # Write each value in its cell; dark text on light cells, light on dark.
252	+    threshold = values.max() / 2 if values.size else 0
253	+    for i in range(values.shape[0]):
254	+        for j in range(values.shape[1]):
255	+            ax.text(
256	+                j, i, f"{values[i, j]:.3f}", ha="center", va="center", fontsize=8,
257	+                color="black" if values[i, j] > threshold else "white",
258	+            )
259	+    fig.colorbar(image, ax=ax)
260	+    ax.set_title(title)
261	+    fig.tight_layout()
262	+    fig.savefig(path, dpi=120)
263	+    plt.close(fig)
264	diff --git a/src/main.py b/src/main.py
265	index a0de7ed..b949be4 100644
266	--- a/src/main.py
267	+++ b/src/main.py
268	@@ -1,15 +1,19 @@
269	 """Entry point: ``python -m src.main``.
270	 
271	-Runs the project steps in order. So far only Step 1 (Prepare the Data) is
272	-implemented.
273	+Runs the project steps in order. So far Step 1 (Prepare the Data) and
274	+Step 2 (Handle Data Drift) are implemented.
275	 """
276	 
277	 from __future__ import annotations
278	 
279	 import logging
280	+import time
281	 from pathlib import Path
282	 
283	+import pandas as pd
284	+
285	 from src import config
286	+from src.drift import drift_matrix, plot_drift_heatmap, top_drifting_features
287	 from src.data_loading import (
288	     get_feature_columns,
289	     load_dataset,
290	@@ -54,6 +58,73 @@ def main(data_dir: Path | None = None, results_dir: Path | None = None) -> None:
291	     summary.to_csv(summary_path, index=False)
292	     logger.info("Saved %s", summary_path)
293	 
294	+    # --- Step 2: Handle Data Drift -------------------------------------------
295	+    # Leakage guard 7: the drift results below use every year, including the
296	+    # test years, and are for analysis/reporting only. Nothing here is passed
297	+    # on to the later steps, which always use all feature columns.
298	+    run_drift_analysis(df, results_dir)
299	+
300	+
301	+def run_drift_analysis(
302	+    df: pd.DataFrame, results_dir: Path, alpha: float = 0.05, n_top: int = 20
303	+) -> None:
304	+    """Step 2: KS drift analysis over all years; saves tables and figures.
305	+
306	+    Writes ``step2_drift_mean_ks.csv``, ``step2_drift_share_significant.csv``,
307	+    ``step2_top_drifting_features.csv``, ``step2_train_vs_test_summary.csv``
308	+    and ``step2_drift_mean_ks.png`` to ``results_dir``.
309	+    """
310	+    start = time.perf_counter()
311	+    results_dir.mkdir(parents=True, exist_ok=True)
312	+
313	+    # 1. Year x year matrices over 2014-2021 (mean KS statistic and share of
314	+    #    features with p < alpha), plus a heatmap of the mean KS matrix.
315	+    mean_ks, share_sig = drift_matrix(df, config.ALL_YEARS, alpha=alpha)
316	+    logger.info("Step 2 mean KS statistic (year x year):\n%s", mean_ks.round(4))
317	+    logger.info(
318	+        "Step 2 share of features with p < %.2f (year x year):\n%s",
319	+        alpha, share_sig.round(3),
320	+    )
321	+    mean_ks.to_csv(results_dir / "step2_drift_mean_ks.csv")
322	+    share_sig.to_csv(results_dir / "step2_drift_share_significant.csv")
323	+    plot_drift_heatmap(
324	+        mean_ks,
325	+        results_dir / "step2_drift_mean_ks.png",
326	+        "Mean KS statistic over 1,848 features (year x year)",
327	+    )
328	+
329	+    # 2. Training years (pooled) vs. each test year, for every feature. The
330	+    #    full ranking gives a per-year summary; the top n are saved per year.
331	+    n_features = len(get_feature_columns(df))
332	+    ranked = top_drifting_features(
333	+        df, config.TRAIN_YEARS, config.TEST_YEARS, n=n_features
334	+    )
335	+    top = ranked.groupby("compare_year", sort=True).head(n_top).reset_index(drop=True)
336	+    top.to_csv(results_dir / "step2_top_drifting_features.csv", index=False)
337	+
338	+    train_label = f"{config.TRAIN_YEARS[0]}-{config.TRAIN_YEARS[-1]}"
339	+    summary = (
340	+        ranked.groupby("compare_year", sort=True)
341	+        .agg(
342	+            mean_ks=("ks_statistic", "mean"),
343	+            max_ks=("ks_statistic", "max"),
344	+            share_p_below_alpha=("p_value", lambda p: float((p < alpha).mean())),
345	+            n_ks_above_0_1=("ks_statistic", lambda s: int((s > 0.1).sum())),
346	+        )
347	+        .reset_index()
348	+    )
349	+    summary.insert(0, "reference_years", train_label)
350	+    summary.to_csv(results_dir / "step2_train_vs_test_summary.csv", index=False)
351	+    logger.info(
352	+        "Step 2 training years %s vs. each test year:\n%s",
353	+        train_label, summary.round(4).to_string(index=False),
354	+    )
355	+
356	+    logger.info(
357	+        "Step 2 done in %.1f s; saved drift tables and heatmap to %s",
358	+        time.perf_counter() - start, results_dir,
359	+    )
360	+
361	 
362	 if __name__ == "__main__":
363	     logging.basicConfig(
364	
```

### Tool result (2026-10-28T21:36:38.272Z)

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
153	---
154	
155	## Step 3: Preprocess Data for Model Training
156	
157	**Goal:** Split the data by year (train 2014–2016, test 2017–2021), separate the features from the target, and set up `StandardScaler` so that it is fitted on the training years only. The assignment tasks are "Normalize/Scale Features" and "Split Data" (the time-based split).
158	
159	**Approach** (`src/preprocessing.py`):
160	- `assert_disjoint_years(train_years: Sequence[int], test_years: Sequence[int]) -> None`: raises `ValueError` on overlap or on an empty set (guard 1).
161	- `split_by_year(df: pd.DataFrame, train_years: Sequence[int], test_years: Sequence[int]) -> tuple[pd.DataFrame, pd.DataFrame]`: calls `assert_disjoint_years`, then filters on `year` with `isin`, with **no shuffle and no sampling**. It checks that each part has only its own years (guard 2). It raises `ValueError` if a requested year has no rows. Years that are in neither set are simply left out (e.g. when Step 7 uses a subset).
162	- `split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]`: `X` is the feature columns (`get_feature_columns`) cast to `float32`, and `y` is `label` (0/1). It asserts that no metadata column or `apkname` is in `X` (guard 5). Casting the counts to `float32` keeps memory low, and `StandardScaler` keeps `float32`.
163	- `make_pipeline(model: BaseEstimator) -> Pipeline`: `Pipeline([("scaler", StandardScaler()), ("model", clone(model))])`. Each model gets its own unfitted scaler (guard 3).
164	- **Simplified (R17):** there is no imputer, no one-hot encoding and no missing-column rule, because every feature is an integer count with no missing values. No columns are dropped.
165	- `main` logs the train/test years and shapes, and saves `results/step3_split_summary.csv` (split, years, rows, benign, malware).
166	
167	**Files created/changed:** `src/preprocessing.py` (new), `src/main.py`, `docs/step3_preprocessing.md` (the scaling method, the train and test years, and how leakage between years is prevented).
168	
169	**Data split / leakage notes:** This step is the leakage boundary. The split uses only `year` from the file names. Scaling happens inside the `Pipeline`, so `pipeline.fit(X_train, y_train)` learns the means and standard deviations from 2014–2016 only, and `pipeline.predict(X_test)` only transforms. No random splitters are used (guard 4).
170	
171	**How it will be tested** (`tests/test_step3_preprocessing.py`; log in `tests/step3_test_log.md`):
172	- *Synthetic:*
173	  - `assert_disjoint_years` raises on overlap and on an empty train or test set.
174	  - `split_by_year` returns only train years in train and only test years in test. No test-year row is in train (checked by `year` and by index). Row order within a year is kept, and the function is deterministic. A requested year with no rows raises.
175	  - `split_features_target` gives an `X` with no `label`, `year`, `source_file` or `apkname`, with dtype `float32`. `y` is 0/1, and `len(X) == len(y)`.
176	  - After `make_pipeline(LogisticRegression()).fit(X_train, y_train)`, the scaler's `mean_` and `scale_` equal the hand-computed training-only values, not the train + test values, even when the test frame has very different values.
177	  - Two pipelines from `make_pipeline` do not share a scaler object.
178	  - (Static) `src/` contains no `train_test_split` and no `shuffle=True`.
179	- *Real data (required if `input_data/` exists):* train is 54,000 × 1,848 with years {2014, 2015, 2016}. Test is 45,000 × 1,848 with years 2017–2021: 18,000, 18,000, 3,000, 3,000 and 3,000 rows. Each part is class-balanced.
180	
181	**Done when:** The split and its guards are in the code and logged. The scaler lives only inside the `Pipeline`. `docs/step3_preprocessing.md` is written, and the Step 3 tests pass.
182	
183	---
184	
185	## Step 4: Apply Machine Learning Classifiers
186	
187	**Goal:** Train at least two real scikit-learn classifiers on the training years (2014–2016). The assignment tasks are "Select Classifiers" and "Train Models".
188	
189	**Approach** (`src/models.py`):
190	- `get_classifiers(random_state: int = RANDOM_STATE, include_dummy: bool = False) -> dict[str, BaseEstimator]` (R8):
191	  - `"logistic_regression"`: `LogisticRegression(max_iter=1000, class_weight="balanced", random_state=random_state)`. This is a fast, linear and interpretable baseline that benefits from scaling.
192	  - `"random_forest"`: `RandomForestClassifier(n_estimators=100, class_weight="balanced", n_jobs=-1, random_state=random_state)`. It is non-linear and handles sparse count features well.
193	  - `class_weight="balanced"` is kept. It has no effect on the balanced data here, but it keeps the models correct if a Step 7 window becomes imbalanced (R18 rejected).
194	  - Optional extra, only if `include_dummy=True`: `"dummy"`: `DummyClassifier(strategy="most_frequent")` as a reference floor. It does **not** count as one of the two classifiers.
195	- `train_classifiers(classifiers: Mapping[str, BaseEstimator], X_train: pd.DataFrame, y_train: pd.Series) -> dict[str, Pipeline]`: for each classifier, `make_pipeline(clf).fit(X_train, y_train)`. It logs the training time.
196	- The hyperparameters are fixed (no tuning), so the test years cannot influence them. There is no validation year.
197	- `main` trains both models on 2014–2016 and keeps the fitted pipelines in memory for Steps 5–6 (no model files are saved).
198	
199	**Files created/changed:** `src/models.py` (new), `src/main.py`, `docs/step4_models.md` (the classifiers chosen, why, and their hyperparameters).
200	
201	**Data split / leakage notes:** `fit` is called only with the 2014–2016 rows. Each classifier has its own pipeline and scaler, and every random estimator uses `random_state=42`.
202	
203	**How it will be tested** (`tests/test_step4_models.py`; log in `tests/step4_test_log.md`):
204	- *Synthetic (small data over a few years with a learnable signal):*
205	  - `get_classifiers()` returns at least two non-Dummy classifiers. A `DummyClassifier` is present only when `include_dummy=True`. Every estimator that has `random_state` has it set to 42.
206	  - `train_classifiers` returns fitted `Pipeline`s whose first step is a `StandardScaler`.
207	  - Training twice gives identical predictions.
208	  - A spy on `fit` (or the scaler's `n_samples_seen_`) shows that only the training rows were used.
209	  - Both real models beat the most-frequent baseline on the learnable synthetic data.
210	- *Real data (required if `input_data/` exists; may be marked slow):* both pipelines fit on the 54,000 × 1,848 training set, and the scaler's `n_samples_seen_ == 54000`.
211	
212	**Done when:** Both classifiers train on 2014–2016 with a fixed seed. `docs/step4_models.md` is written, and the Step 4 tests pass.
213	
214	---
215	
216	## Step 5: Evaluate Classifier Performance
217	
218	**Goal:** Evaluate each classifier on the test data, with **accuracy as the primary metric**, plus precision, recall and F1 for malware = 1. The assignment tasks are "Accuracy Comparison" and "Additional Metrics".
219	
220	**Approach:**
221	- `src/metrics.py` (no project imports, P2):
222	  - `compute_metrics(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, float]`: `accuracy`, `precision`, `recall`, `f1`, with `pos_label=1` and `zero_division=0` (R5).
223	  - `confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]`: `tn`, `fp`, `fn`, `tp`, with `labels=[0, 1]`.
224	- `src/evaluation.py`:
225	  - `evaluate_overall(models: Mapping[str, Pipeline], X_test: pd.DataFrame, y_test: pd.Series) -> pd.DataFrame`: one row per classifier, with the columns `classifier`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`. It calls only `predict`.
226	  - `save_table(df: pd.DataFrame, path: Path) -> None`: writes a CSV and creates the parent folder.
227	- `main` evaluates both models on all of 2017–2021 together and saves `results/step5_overall_metrics.csv`. It also logs the training-set accuracy for reference.
228	- The overall pooled score is weighted toward 2017–2018 (18,000 rows each, vs. 3,000 for 2019–2021). The report notes this and points to Step 6 for the per-year view.
229	
230	**Files created/changed:** `src/metrics.py` (new), `src/evaluation.py` (new), `src/main.py`, `docs/step5_evaluation.md` (a table of accuracy, precision, recall and F1 for each classifier).
231	
232	**Data split / leakage notes:** The test rows go only through `predict` on pipelines that are already fitted. Test results never change the models, features or hyperparameters.
233	
234	**How it will be tested** (`tests/test_step5_evaluation.py`; log in `tests/step5_test_log.md`):
235	- *Synthetic:*
236	  - `compute_metrics([1,0,1,1,0], [1,0,0,1,1])` gives accuracy 0.6, precision 2/3, recall 2/3 and F1 2/3. It matches the `sklearn.metrics` functions with `pos_label=1`.
237	  - Malware (1) is the positive class: swapping the labels changes precision and recall as expected.
238	  - All-wrong predictions do not crash (`zero_division=0`).
239	  - `confusion_counts` is correct.
240	  - `evaluate_overall` does not fit: a pipeline whose `fit` is mocked to raise still evaluates. It has one row per classifier with all the metric columns.
241	  - (Static) `metrics.py` imports nothing from `src`.
242	- *Real data (required if `input_data/` exists; may read `results/step5_overall_metrics.csv` after `python -m src.main`):* `n_rows == 45000` for each classifier, there are at least two classifiers, every metric is in [0, 1], and accuracy is above 0.5.
243	
244	**Done when:** `results/step5_overall_metrics.csv` and the table in `docs/step5_evaluation.md` come from a real run, and the Step 5 tests pass.
245	
246	---
247	
248	## Step 6: Test Data Prediction
249	
250	**Goal:** Predict on the test data with each classifier and break the results down **by year** (2017, 2018, 2019, 2020 and 2021 separately) to show how performance changes as the data drifts. The assignment tasks are "Test Each Classifier" and "Analyze Performance on Drifted Data".
251	
252	**Approach** (`src/evaluation.py`):
253	- `evaluate_per_year(models: Mapping[str, Pipeline], test_df: pd.DataFrame) -> pd.DataFrame`: for each classifier and each year in `test_df`, it runs `split_features_target` and `predict`, then `compute_metrics`. It returns a long table with the columns `classifier`, `year`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`.
254	- `accuracy_by_year_table(per_year: pd.DataFrame) -> pd.DataFrame`: a wide table (rows = years, columns = classifiers, values = accuracy). It is used in the report and in Step 7.
255	- `main` saves `results/step6_per_year_metrics.csv` and `results/step6_accuracy_by_year.csv`. The report relates the per-year drop to the Step 2 drift matrix (as a description only, with no feedback into the models).
256	
257	**Files created/changed:** `src/evaluation.py`, `src/main.py`, `docs/step6_test_results.md` (per-year results for each classifier and how performance changes as the data drifts).
258	
259	**Data split / leakage notes:** These are the same frozen models as in Step 5, trained on 2014–2016. Each test year is scored separately with `predict` only. No year in 2017–2021 is used to fit anything.
260	
261	**How it will be tested** (`tests/test_step6_per_year.py`; log in `tests/step6_test_log.md`):
262	- *Synthetic:*
263	  - `evaluate_per_year` returns one row per (classifier, year), and the years equal the years in `test_df`. Each row's metrics equal `compute_metrics` on that year's rows alone.
264	  - It does not call `fit`.
265	  - A frame that includes a training year produces a row for that year (so `main` must pass only test years). Then check that `main`'s output years are exactly `TEST_YEARS`.
266	  - `accuracy_by_year_table` has the expected shape.
267	- *Real data (required if `input_data/` exists; may read `results/step6_per_year_metrics.csv`):* the years are exactly 2017–2021 for every classifier, with `n_rows` of 18,000, 18,000, 3,000, 3,000 and 3,000. The sum over years equals the Step 5 `n_rows` (45,000). The row-weighted mean of per-year accuracy equals the Step 5 overall accuracy (within 1e-9).
268	
269	**Done when:** The per-year tables come from a real run, `docs/step6_test_results.md` describes the trend over the years, and the Step 6 tests pass.
270	
271	---
272	
273	## Step 7: Sustainable ML Approach
274	
275	**Goal:** Compare a **static** model (trained once on 2014–2016 and never updated) with a **periodically retrained** model, and optionally an **incremental** one, on each year from 2017 to 2021. The assignment tasks are "Periodic Retraining" and "Adaptive Algorithms" (incremental training).
276	
277	**Approach** (`src/sustainable.py`):
278	- `assert_trained_before(train_years: Iterable[int], eval_year: int) -> None`: raises `ValueError` if `train_years` is empty or if `max(train_years) >= eval_year` (guard 8, R4).
279	- `static_evaluation(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], train_years: Sequence[int], eval_years: Sequence[int]) -> pd.DataFrame`: fits each pipeline once on `train_years`, then for each `Y` in `eval_years` calls `assert_trained_before` and evaluates on `Y`.
280	- `periodic_retraining(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], eval_years: Sequence[int], first_train_year: int = 2014, window: int | None = None) -> pd.DataFrame`: for each `Y`, `train_years` are all years from `first_train_year` to `Y − 1` (an **expanding** window), or only the last `window` years before `Y` (a **sliding** window). It calls `assert_trained_before(train_years, Y)`, fits a **new** `make_pipeline(clf)` (a new scaler and model) on those years, and evaluates on `Y`. For `Y = 2017` the expanding window equals the static model.
281	- Optional `incremental_learning(df: pd.DataFrame, initial_train_years: Sequence[int], eval_years: Sequence[int], random_state: int = RANDOM_STATE) -> pd.DataFrame`: uses `StandardScaler.partial_fit` and `SGDClassifier(loss="log_loss", random_state=random_state).partial_fit(classes=[0, 1])` on the initial years. Then for each `Y` it **first** calls `assert_trained_before(seen_years, Y)` and evaluates on `Y`, and **only then** calls `partial_fit` on `Y`. Because each file is a block of one class, the rows of each training year are permuted **within that year** with `np.random.default_rng(random_state)` before `partial_fit`. This never mixes years. `class_weight` is not used here, because `partial_fit` does not support `"balanced"`. A static `SGDClassifier` (fitted only on the initial years) is the matching never-updated baseline.
282	- Every function returns rows with the columns `approach` (`static`, `retrain_expanding`, `retrain_window3`, `incremental`), `classifier`, `eval_year`, `train_years` (as a string, e.g. `"2014-2018"`), `n_train_rows`, `n_eval_rows`, `accuracy`, `precision`, `recall`, `f1`.
283	- `compare_approaches(results: pd.DataFrame) -> pd.DataFrame`: a wide accuracy table (year × approach/classifier), plus the mean accuracy over 2017–2021 per approach.
284	- `main` runs static, expanding retraining and sliding (`window=3`) retraining for both classifiers, and optionally incremental learning. It saves `results/step7_sustainable_results.csv` and `results/step7_comparison.csv`.
285	
286	**Files created/changed:** `src/sustainable.py` (new), `src/main.py`, `docs/step7_sustainable_approach.md` (the approaches tried, the per-year results compared with the static model, and conclusions for the one-page report).
287	
288	**Data split / leakage notes:** A model evaluated on year `Y` has only been trained, scaled or `partial_fit` on years `< Y`. This is asserted in code before every evaluation. Each retrained model gets a new scaler fitted on its own training years. The incremental learner evaluates `Y` **before** it updates on `Y`. The within-year permutation for SGD only touches rows that are already allowed for training.
289	
290	**How it will be tested** (`tests/test_step7_sustainable.py`; log in `tests/step7_test_log.md`):
291	- *Synthetic (a few years, small data):*
292	  - `assert_trained_before` raises for `([2016, 2017], 2017)`, for `([2018], 2017)` and for `([], 2017)`, and passes for `([2014, 2015, 2016], 2017)`.
293	  - For every output row of every approach, every year in `train_years` is less than `eval_year`.
294	  - Expanding window: for eval year Y the training years are `first_train_year … Y−1`. With `window=3` there are exactly 3 years, ending at Y−1.
295	  - A spy on `fit`/`partial_fit` records the years of the rows passed in, and no rows of year Y are seen before Y is predicted.
296	  - The static approach fits exactly once per classifier.
297	  - Each retraining uses a new scaler: its `mean_` equals the mean over that window's years only.
298	  - The incremental learner's prediction for Y is the same whether or not Y's rows are present in the data after Y.
299	  - Results are reproducible with `RANDOM_STATE`.
300	- *Real data (required if `input_data/` exists; may read `results/step7_sustainable_results.csv`):*
301	  - Eval years are 2017–2021 for each approach.
302	  - The expanding window's `n_train_rows` are 54,000 (2017), 72,000 (2018), 90,000 (2019), 93,000 (2020) and 96,000 (2021).
303	  - The static `n_train_rows` are always 54,000.
304	  - `n_eval_rows` are 18,000, 18,000, 3,000, 3,000 and 3,000.
305	  - The static accuracies equal the Step 6 per-year accuracies.
306	
307	**Done when:** The comparison tables come from a real run, `docs/step7_sustainable_approach.md` compares the static and updated models per year and gives conclusions, and the Step 7 tests pass.
308	
309	---
310	
311	## Workflow: build → review → test → decide → fix (R9, R10, R19)
312	
313	Each of Steps 1–7 gets **its own cycle** and its own required files: `docs/stepN_*.md`, `reviews/stepN_review.md` and `tests/stepN_test_log.md`.
314	
315	1. **Build:** a fresh builder session implements step N and writes `docs/stepN_*.md` from a real run. Commit `[builder] ...`.
316	2. **Review:** `git diff <commit before step N> HEAD -- src/ > reviews/stepN.diff`. A fresh reviewer session (seeing only `AGENTS.md`, `PLAN.md` and the diff) writes `reviews/stepN_review.md`. Commit `[reviewer] Step N review`.
317	3. **Test:** a fresh tester session (seeing only `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` and the `src/` signatures) writes `tests/test_stepN_<topic>.py`, runs it, and writes `tests/stepN_test_log.md`. Commit `[tester] ...`.
318	4. **Decide:** the lead records every review finding and every failing test as Accepted or Rejected, with a reason, in the decision log at the end of `reviews/stepN_review.md`. Commit `[lead] Step N decision log`.
319	5. **Fix:** a builder session gets only the accepted items and fixes them. It never edits `tests/`. Commit `[builder] Fix step N review/test findings`.
320	6. **Re-test:** the tester re-runs the tests and **appends** the new run to `tests/stepN_test_log.md`, keeping the failed runs.
321	
322	- **Commits** start with `[builder]`, `[reviewer]`, `[tester]` or `[lead]`. History is never squashed or rewritten.
323	- **Step 0:** the original `PLAN.md` (v1) and this revised `PLAN.md` (v2) are both committed, separately, **before** Step 1 starts.
324	- **Transcripts:** every agent session is exported to `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`, unedited except for removing secrets or personal information.
325	- If a signature has to change while building, the builder says so in its report, and the lead updates this plan before the tester session.
326	
327	## Open questions
328	
329	None block Step 1. The facts that were open in v1 (data location, file names, labels, years, shapes, metric, Python version, entry point) are now answered by `AGENTS.md` and `ASSIGNMENT.md` (R11). Two choices are left to the evidence from real runs and will be recorded in the step reports:
330	1. **Runtime (Steps 2 and 7):** if the full KS runs or the Random Forest retraining on up to 96,000 rows are too slow, use the `max_rows_per_year` subsample (Step 2) or fewer trees (Step 7), and say so in the report.
331	2. **Incremental learning (Step 7):** it is optional. It is done if time allows, after the required periodic retraining.
332	
````

### Tool call: Write (2026-10-28T21:37:38.928Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step2_review.md",
  "content": "# Step 2 Review\n\n**Summary:** Reviewed `reviews/step2.diff` (new `src/drift.py`, Step 2 additions to `src/main.py`, `matplotlib` in `requirements.txt`) against `AGENTS.md` and the PLAN.md Step 2 spec, leakage guards and module layout.\n\n## Findings\n| ID | Severity | Category | File:line | Problem | Suggested fix |\n|----|----------|----------|-----------|---------|---------------|\n| R1 | Medium | Metric (statistics) | `src/drift.py` `drift_matrix` (`share = (table[\"p_value\"] < alpha).mean()`); `src/main.py` `run_drift_analysis` (`share_p_below_alpha`) | The \"share of features with p < 0.05\" is not comparable across cells. (a) Statistical power depends on sample size: pairs of 2014–2018 years have 18,000 rows per side (and train vs. test pools 54,000 rows), while pairs involving 2019–2021 have 3,000 rows. With n = 18,000 even negligible differences become significant, so the share mostly reflects sample size, not how much drift there is. (b) 1,848 uncorrected tests per pair: about 5% of the tested features are expected to be \"significant\" under no drift at all, and nothing says so. (c) KS p-values assume continuous data. On these heavily tied, mostly-zero counts they are conservative, so they are not exact. A reader of the report could easily take a high share for 2014 vs. 2017 and a lower share for 2019 vs. 2020 as \"more drift\", when it is mostly power. | Treat the KS statistic (effect size) as the main drift measure and describe the share as secondary. Either apply a multiple-testing correction (e.g. Benjamini–Hochberg with `scipy.stats.false_discovery_control`, or Bonferroni) before taking the share, or state clearly in the docstring and in `docs/step2_drift_analysis.md` that the values are uncorrected, depend on n, and are conservative for discrete data. For comparable cells, use the planned `max_rows_per_year` option to subsample every year to the same size (e.g. 3,000) with `RANDOM_STATE`. |\n| R2 | Medium | Metric (statistics) | `src/drift.py` `drift_matrix` (`mean_stat = table[\"ks_statistic\"].mean()`) | The mean KS statistic is averaged over all 1,848 features, including features that are constant and equal (never-used API calls), which are set to 0. Most features are probably all zero in a given pair, so the mean is pulled toward 0, and it also depends on how many features happen to be unused in that pair, not only on drift. The KS statistic also has a sample-size-dependent noise floor (about 1/sqrt(n)), so pairs of 3,000-row years start with higher values than pairs of 18,000-row years. The heatmap title \"Mean KS statistic over 1,848 features\" presents this as a clean measure. | Also report the number of features actually tested per pair and the mean (or median) KS over those tested features only. At least document both effects in the docstring and the report. Subsampling to equal sizes (R1) also fixes the noise-floor difference. |\n| R3 | Medium | Performance / memory | `src/drift.py` `_year_rows` (`df.loc[mask, features].to_numpy()`), `drift_matrix` (`per_year = {...}`), `_ks_arrays` (`a[:, to_test]`, `ks_2samp(..., axis=0)`), `top_drifting_features` (`reference = ...`) | Peak memory is high. `drift_matrix` keeps a copy of all eight years in `per_year`, which duplicates the whole feature matrix (99,000 × 1,848 int32, about 730 MB) on top of `df`. Each pair then makes more fancy-indexed copies (`a[:, to_test]`, `b[:, to_test]`), and the vectorized `ks_2samp` concatenates and sorts both samples, possibly as float64. In `top_drifting_features`, the pooled reference is 54,000 × 1,848, and with an 18,000-row compare year the temporary arrays inside scipy can reach about 1 GB. Separately, `method=\"auto\"` picks the exact p-value whenever max(n1, n2) ≤ 10,000, so the three 2019–2021 pairs (3,000 vs. 3,000) run the slow exact computation for every non-constant feature. That is probably why the \"Exact calculation unsuccessful\" warning occurs and is silenced. | Run the KS test on feature chunks (e.g. 100–200 columns at a time) instead of all tested columns at once, and extract per-year arrays lazily, or one pair at a time, rather than caching all years. Consider `method=\"asymp\"` (the p-values are only approximate for discrete data anyway, see R1), which removes the slow exact path and the need to silence the warning. Log the runtime and peak memory in the Step 2 report. |\n| R4 | Low | Bug (edge case) | `src/drift.py` `drift_matrix`, `top_drifting_features` | No input checks: (a) duplicate years in `years` (e.g. `[2014, 2014, 2015]`) produce a matrix with a duplicate index, and the `.loc` writes then hit several cells and break the zero diagonal; (b) `top_drifting_features` does not check that `compare_years` are disjoint from `reference_years`, so a compare year inside the reference pool would be tested against itself (the plan says \"each later year\"); (c) `alpha` is not validated to be in (0, 1); (d) if `df` has no feature columns, the logger's `table[\"feature\"].iloc[0]` raises `IndexError`. | Raise `ValueError` on duplicate years, on overlap between reference and compare years, and on `alpha` outside (0, 1). Guard the log line, or require at least one feature. |\n| R5 | Low | Leakage (defensive) | `src/drift.py` `ks_drift` docstring and `_year_rows` | The docstring says `apkname` is never tested, but the code relies only on `get_feature_columns` excluding `META_COLUMNS` (which does not include `apkname`). That is safe only if the frame comes from `load_dataset`. A frame that still has `apkname` would give an object array and a scipy error or meaningless results. No actual leakage: metadata is excluded, and the drift output is not passed to any later step (guard 7 is respected; only `main.py` imports `drift`). | Add an explicit check (`assert`/`ValueError`) that none of `label`, `year`, `source_file` or `apkname` is in `features`, matching guard 5. |\n| R6 | Low | Plan | `requirements.txt` (+`matplotlib>=3.8`); `src/main.py` `run_drift_analysis`; `src/drift.py` `plot_drift_heatmap` | These go beyond the Step 2 spec: a new dependency (`matplotlib`, not in the `AGENTS.md` and PLAN.md dependency lists), a new public function `run_drift_analysis`, and two extra outputs (`step2_train_vs_test_summary.csv`, `step2_drift_mean_ks.png`). `top_drifting_features` is called with `n=n_features` (the full ranking) rather than the planned top 20, and is then truncated in `main`. These are reasonable additions, but they are not in the contract the tester derives tests from. | Have the lead record these additions in PLAN.md (Step 2 outputs, dependencies, `run_drift_analysis` signature), or drop them. |\n| R7 | Low | Clarity | `src/main.py` `run_drift_analysis` (`n_ks_above_0_1 = ... s > 0.1`); `src/drift.py` `plot_drift_heatmap` (`matplotlib.use(\"Agg\")`); `src/main.py` imports | (a) The 0.1 KS threshold is a magic number with no comment or parameter. (b) `matplotlib.use(\"Agg\")` inside a library function silently switches the global backend for the whole process. (c) `from src.drift import ...` comes before `from src.data_loading import ...`, which is not the usual sorted import order. | (a) Make the threshold a named parameter or constant, with a comment saying why 0.1. (b) Set the backend once in `main` or leave it to the caller; `Figure`/`FigureCanvasAgg` can be used without `pyplot` and without changing global state. (c) Sort the imports. |\n\nCategories with no problems found:\n- **KS usage / matrix correctness:** `ks_2samp` is used correctly (two-sided, two-sample; vectorized over `axis=0` gives the same result as per-column calls). Constant-and-equal features get 0.0 / 1.0 without calling scipy, as planned. Features that are constant but differ between the samples are still tested correctly. Both matrices are filled symmetrically with a 0.0 diagonal and are indexed by year. Results are sorted by statistic in descending order, with ties broken by name.\n- **Leakage between years:** none. The drift statistics are written only to `results/` and logged. Nothing is returned to later steps, and the comment in `main` restates guard 7.\n- **Plan signatures:** `ks_drift`, `drift_matrix` and `top_drifting_features` match the PLAN.md names, signatures, return columns and output file names.\n\n**Verdict:** Approve with fixes\n\n## Decision log\n_Filled in by the project lead, not the reviewer._\n| ID | Source | Decision | Reason |\n|----|--------|----------|--------|\n"
}
```

### Tool result (2026-10-28T21:37:39.079Z)

```
File created successfully at: C:\Users\micha\IT348_Project2\reviews\step2_review.md (file state is current in your context — no need to Read it back)
```

### Tool call: SubagentHandback (2026-10-28T21:37:50.451Z)

```
{
  "message": "I wrote the Step 2 review to C:\\Users\\micha\\IT348_Project2\\reviews\\step2_review.md. It has 7 findings, the verdict is **Approve with fixes**, and the Decision log is empty. I read only reviewer.md, AGENTS.md, PLAN.md and reviews/step2.diff, and ran no commands.\n\n**Medium**\n- **R1 (statistics):** the \"share of features with p < 0.05\" can't be compared between cells of the matrix.\n  - Pairs of 2014–2018 years have 18,000 rows per side (and train vs. test pools 54,000), while pairs with 2019–2021 have 3,000. At those sizes the share mostly shows sample size, not drift.\n  - Each pair runs 1,848 tests with no multiple-testing correction, so about 5% come out \"significant\" even with no drift.\n  - KS p-values are conservative on these tied, mostly-zero counts.\n  - Fix: treat the KS statistic as the main measure, apply a Benjamini–Hochberg correction or clearly document that the share is uncorrected, and use the planned `max_rows_per_year` option to give every year the same size.\n- **R2 (statistics):** the mean KS statistic is averaged over all 1,848 features, including constant, never-used ones counted as 0. That pulls the mean down and makes it depend on how many features are unused in each pair. Small-sample pairs also start from a higher baseline. Fix: also report the number of features tested and the mean over tested features only.\n- **R3 (performance/memory):**\n  - `drift_matrix` keeps a copy of every year, about 730 MB on top of `df`.\n  - Each pair makes more copies, and `ks_2samp` concatenates and sorts both samples. With the 54,000-row reference pool this can reach about 1 GB of temporary memory.\n  - `method=\"auto\"` uses the slow exact p-value for the 3,000-vs-3,000 pairs. That is likely the source of the warning the code silences.\n  - Fix: process features in chunks, and consider `method=\"asymp\"`.\n\n**Low**\n- **R4 (edge cases):** there are no input checks. Duplicate years break the zero diagonal. `top_drifting_features` doesn't check that the compare years are separate from the reference years. `alpha` isn't validated. An empty feature list makes the log line raise `IndexError`.\n- **R5 (defensive leakage check):** the docstring says `apkname` is never tested, but nothing enforces it. Fix: add an explicit check that no metadata column or `apkname` is among the features.\n- **R6 (plan mismatch):** several additions are not in PLAN.md: the `matplotlib` dependency, a public `run_drift_analysis` function, two extra outputs (a train-vs-test summary CSV and a heatmap PNG), and `n=n_features` instead of the planned 20. PLAN.md should record them.\n- **R7 (clarity):** the 0.1 KS threshold is an unexplained number. `matplotlib.use(\"Agg\")` inside a library function changes a global setting for the whole process. The imports in `main.py` are not sorted.\n\n**No problems found**\n- **KS usage and matrix correctness:**\n  - `ks_2samp` is two-sided and vectorized correctly.\n  - Constant, equal features get statistic 0 and p-value 1.\n  - Both matrices are symmetric with a zero diagonal.\n  - Results are sorted by statistic.\n- **Leakage between years:** none. The drift results are only saved and logged, and only `main.py` imports `drift`.\n- **Plan signatures:** the names, signatures and output columns of `ks_drift`, `drift_matrix` and `top_drifting_features` match PLAN.md."
}
```

### Tool result (2026-10-28T21:37:51.189Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
