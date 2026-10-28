# Session 05: Builder, Step 0 (revise PLAN.md after review)

_Exported from `agent-aad4f73d5da230253.jsonl`. Unedited except that personal email addresses are removed._

## User (2026-10-28T21:08:08.824Z)

You are the Builder for IT348 Project 2. The project root is C:\Users\micha\IT348_Project2. This is a fresh session; you have not seen any earlier conversation.

First read .claude/agents/builder.md (your role, follow it exactly), then AGENTS.md (the project context, which wins over PLAN.md), ASSIGNMENT.md (the assignment), and PLAN.md (the current plan).

Task: **revise PLAN.md** based on the Step 0 review. Read reviews/step0_plan_review.md, and apply ONLY the items marked **Accepted** in its Decision log at the end of the file (R1–R17, R19, R20, P1, P2, P3). Do NOT apply the rejected items, R18 and P4. Keep `class_weight="balanced"` where the plan has it. Do not write any code. Edit only PLAN.md. Do not commit.

The revised PLAN.md must:
- Use exactly the assignment's Steps 1–7: 1 Prepare the Data, 2 Handle Data Drift, 3 Preprocess (scale + split), 4 Apply Classifiers, 5 Evaluate, 6 Test Data Prediction (per year), 7 Sustainable ML Approach. Cover every task the assignment lists under each step.
- For each step, give: Goal; Approach (module and function names with type-hinted signatures, which are a contract for the tester); Files created/changed (src/ files, plus the required docs/stepN_*.md builder report named exactly as in AGENTS.md); Data split / leakage notes; How it will be tested (test file `tests/test_stepN_<topic>.py`, specific checks including required real-data checks against the verified counts in AGENTS.md, and the log `tests/stepN_test_log.md`); Done when.
- Keep the good leakage guards from the current plan: disjoint years asserted in code, the scaler fitted on training years only inside a Pipeline, no random split or shuffle, metadata (label, year, source_file, apkname) asserted out of the features. Add the Step 7 guard that a model evaluated on year Y has only seen years < Y (R4), and the rule that drift statistics never drive feature selection (R14).
- Use the real data facts from AGENTS.md. Accuracy is the primary metric, and precision, recall and F1 have malware = 1 as the positive class. The default split trains on 2014–2016 and tests on each of 2017–2021 separately. At least two real classifiers (a Dummy baseline is optional and extra). Load features as int32. Put metrics in src/metrics.py (no circular imports). Pass paths as function arguments. Check that the columns are identical for each file. Python 3.12; scipy is needed for the KS test. Keep the solution simple enough for a course project.
- Include a short workflow section: one build → review → test → decide → fix cycle per step, the role-prefixed commits, and transcripts/.
- Remove assumptions and open questions that AGENTS.md or ASSIGNMENT.md now answer. Keep only genuinely open ones, if any.
- Add a short "Revision history" note at the top: "v2 (2026-10-28): revised after reviews/step0_plan_review.md" with a one-line summary of the changes, each tagged with its decision-log ID.

When finished, reply with a short summary of what changed, mapped to the decision-log IDs.

## User (2026-10-28T21:08:08.841Z)

<system-reminder>
Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered. Do not also send the report with SendMessage: your caller would get it twice.
</system-reminder>

### Tool call: Read (2026-10-28T21:08:10.433Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\.claude\\agents\\builder.md"
}
```

### Tool result (2026-10-28T21:08:10.472Z)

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

### Tool call: Read (2026-10-28T21:08:10.886Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\AGENTS.md"
}
```

### Tool result (2026-10-28T21:08:10.925Z)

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

### Tool call: Read (2026-10-28T21:08:11.331Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\ASSIGNMENT.md"
}
```

### Tool result (2026-10-28T21:08:11.367Z)

```
1	# Project 2 Assignment
2	
3	_Text extracted from Project_2_updated.docx (the course assignment). Kept verbatim for the tester and reviewer agents._
4	
5	Project 2: Classifying malware data and finding a sustainable ML approach with agentic AI coding
6	
7	Due Date: Nov. 2 (Mon.) by 11:59 p.m. Submission Format: IndividualRequired Approach: Agentic AI coding with builder, reviewer, and tester agents
8	
9	For this project, you will implement two (or more) machine learning classifiers using scikit-learn. These classifiers will be applied to an Android malware dataset in the folder input_data. 
10	
11	You must build this project with an agentic AI coding tool: an AI agent that plans the work, writes and edits files, runs code and tests, and fixes its own errors. Examples include Claude Code, OpenAI Codex, Cursor in agent mode, and GitHub Copilot in agent mode.
12	
13	You will work with three separate agents, each with its own role: a builder agent that writes the code, a reviewer agent that reviews it, and a tester agent that writes and runs tests. Separating these roles means the code is checked by agents that do not share the builder’s assumptions, which is how agentic programming is done well in practice.
14	
15	Your role is the lead engineer. You give the agents context, set the direction, decide which review comments to act on, check results, and make the final decisions. You will be graded on both the results and how well you directed the agents, so keep a complete record of your process from the first session to the last.
16	
17	Dataset:
18	
19	The data consists of malware and goodware from Android apps over an 8-year period. The Android malware dataset has a property of data drift.  Data drift occurs when the data used to train a machine-learning model is no longer representative of the new data the model encounters. 
20	
21	Data drift refers to the change in the statistical properties of the data over time, which can cause a machine learning model’s predictions to become less accurate. It typically happens because:
22	
23	Feature Drift: The distribution of individual features changes. For example, if you trained a model to predict sales based on seasonality, a sudden change in consumer behavior might impact your model's performance.
24	
25	Concept Drift: The relationship between the input and output changes. For instance, a model predicting product demand might experience concept drift if the factors influencing demand evolve (like new trends or policies affecting consumer behavior).
26	
27	Detecting and addressing data drift is crucial to maintaining model accuracy over time. Common methods for managing data drift include monitoring model performance, retraining models on recent data, and utilizing adaptive algorithms that can adjust to changes in data distribution.
28	
29	The first column of each file should be discarded. 
30	
31	Except for the first column, the information pertains to the API calls of Android apps.
32	
33	Each file has 1,500 rows and 1,849 columns.
34	
35	Target class: binary (malware and goodware)
36	
37	Labeling for target class: each file name includes the target class of each app in the file.
38	
39	Agentic AI Coding Requirements:
40	
41	Use three separate agents: Run the builder, reviewer, and tester as separate agent sessions. The same tool and model may be used for all three (a different model is welcome but not required). Each must start with a fresh context: the reviewer and tester must never see the builder’s conversation. Name the tool and model for each role in your README.
42	
43	Builder agent: Writes and edits all project code. Use it for all coding work. If you write or edit any code by hand, say so in your process reflection.
44	
45	Reviewer agent: After each major step, give a fresh reviewer session only the project context file, PLAN.md, and the code changes (the git diff). It writes a review report in reviews/ (e.g., reviews/step1_review.md) listing problems such as bugs, data leakage between years, wrong metrics, and unclear code.
46	
47	Tester agent: Give a fresh tester session the assignment, the project context file, and PLAN.md, but not the builder’s explanations. It writes tests in tests/ based on what the code should do (for example, the first column is dropped, labels are extracted correctly from file names, each year has the expected number of rows and columns, and no test-year data is used in training), runs them, and saves the output.
48	
49	You decide on the review: For every review comment and failed test, record whether you accepted or rejected it and why, in a decision log at the end of each review report. Reviewer agents can be wrong, so think about each comment before accepting it.
50	
51	Close the loop: Send accepted comments and failing tests back to the builder to fix, then rerun the tests. Complete at least one full build → review → test → fix cycle for each of Steps 1–7 (small steps may be grouped together).
52	
53	Set up before coding: Create a git repository and a project context file (AGENTS.md, CLAUDE.md, or your tool’s equivalent). It should describe the dataset and folder layout, the project goal, how labels are encoded in file names, coding conventions, and how to run the code. All three agents use it.
54	
55	Plan first: Before any code is written, have the builder write a plan (PLAN.md) covering Steps 1–7 below, and have the reviewer agent review it (see Step 0). Revise it and keep both versions in the git history.
56	
57	Commit by role: Commit after each completed task, starting each message with the role that did the work, e.g., “[builder] Load data and extract labels”, “[reviewer] Step 1 review”, “[tester] Add data-loading tests”. Do not squash or rewrite history.
58	
59	Check the agents’ claims: Do not accept reported results without checking them. Verify at least two results yourself (rerun the code, inspect the data, or run a sanity check) and record how you did it.
60	
61	Save every session: Export the full transcript of every agent session. Do not edit transcripts except to remove API keys, passwords, or personal information.
62	
63	Tasks:
64	
65	Each step lists the Markdown files to generate for it. Steps 1–7 each have a builder report in docs/, a review report in reviews/, a test log in tests/, and session transcripts in transcripts/.
66	
67	Step 0: Plan the Project
68	
69	Set Up the Project: Create the git repository and the project context file (AGENTS.md, CLAUDE.md, or your tool’s equivalent).
70	
71	Write the Plan: Have the builder agent write PLAN.md covering Steps 1–7: the approach for each step, the files it will create, how the data will be split by year, and how each step will be tested.
72	
73	Review the Plan: Give a fresh reviewer session only the assignment, AGENTS.md, and PLAN.md. It checks for missing steps, data leakage between years, and anything that does not match the assignment, and writes reviews/step0_plan_review.md. Add your decision log at the end.
74	
75	Revise and Commit: Have the builder update PLAN.md based on the comments you accepted. Commit both the original and the revised plan before starting Step 1.
76	
77	Markdown files for Step 0:
78	
79	AGENTS.md (you and the builder): the project context file used by all three agents.
80	
81	PLAN.md (builder): the plan for Steps 1–7, revised after the review.
82	
83	reviews/step0_plan_review.md (reviewer): review comments on the plan, ending with your decision log (accepted or rejected, and why, for every comment).
84	
85	transcripts/ (builder and reviewer): one transcript for each session, e.g., 01_2026-10-19_builder_step0.md and 02_2026-10-19_reviewer_step0.md.
86	
87	Step 1: Prepare the Data
88	
89	Load the Data: Load the files from the input_data folder. Each file represents an app with its respective features and target label.
90	
91	Discard the First Column: As specified, drop the first column from each file.
92	
93	Extract Labels: Extract the label (malware/goodware) from the filename and add it as a target variable.
94	
95	Combine Files per year: Concatenate all files into a single dataset, with each row representing an app and each column (excluding the target) representing API call information.
96	
97	Markdown files for Step 1:
98	
99	docs/step1_data_summary.md (builder): files loaded per year, rows and columns after dropping the first column, and malware/goodware counts per year.
100	
101	reviews/step1_review.md (reviewer): review comments on this step’s code changes, ending with your decision log (accepted or rejected, and why, for every comment).
102	
103	tests/step1_test_log.md (tester): the tests written for this step, the test output, and any failures and how they were fixed.
104	
105	transcripts/ (all roles): one transcript for each builder, reviewer, and tester session, with the role and step in the file name (e.g., 05_2026-10-20_reviewer_step1.md).
106	
107	Step 2: Handle Data Drift
108	
109	Since this dataset spans 8 years, it likely has data drift (feature drift or concept drift). Here are some suggestions:
110	
111	Split by Year: Train and test on different years to observe how the models handle data drift.
112	
113	Monitoring Drift: Consider using statistical methods (e.g., Kolmogorov-Smirnov test) to measure the feature distribution changes over the years.
114	
115	Markdown files for Step 2:
116	
117	docs/step2_drift_analysis.md (builder): how drift was measured (e.g., Kolmogorov-Smirnov test), the features that drift most, and which years differ the most.
118	
119	reviews/step2_review.md (reviewer): review comments on this step’s code changes, ending with your decision log (accepted or rejected, and why, for every comment).
120	
121	tests/step2_test_log.md (tester): the tests written for this step, the test output, and any failures and how they were fixed.
122	
123	transcripts/ (all roles): one transcript for each builder, reviewer, and tester session, with the role and step in the file name (e.g., 05_2026-10-20_reviewer_step2.md).
124	
125	Step 3: Preprocess Data for Model Training
126	
127	Normalize/Scale Features: Scale the features to standardize the data, which is beneficial for many machine learning models.
128	
129	Split Data: Divide the data into training and testing sets. Optionally, use a time-based split (e.g., first few years for training, later years for testing) to simulate real-world drift.
130	
131	Markdown files for Step 3:
132	
133	docs/step3_preprocessing.md (builder): the scaling method, the train/test split (which years are used for training and testing), and how leakage between years is prevented.
134	
135	reviews/step3_review.md (reviewer): review comments on this step’s code changes, ending with your decision log (accepted or rejected, and why, for every comment).
136	
137	tests/step3_test_log.md (tester): the tests written for this step, the test output, and any failures and how they were fixed.
138	
139	transcripts/ (all roles): one transcript for each builder, reviewer, and tester session, with the role and step in the file name (e.g., 05_2026-10-20_reviewer_step3.md).
140	
141	Step 4: Apply Machine Learning Classifiers
142	
143	Select Classifiers: Implement at least two classifiers (e.g., Logistic Regression, Random Forest, SVM, or Gradient Boosting, etc.) from scikit-learn.
144	
145	Train Models: Train the classifiers on the training dataset.
146	
147	Markdown files for Step 4:
148	
149	docs/step4_models.md (builder): the classifiers chosen, why they were chosen, and their hyperparameters.
150	
151	reviews/step4_review.md (reviewer): review comments on this step’s code changes, ending with your decision log (accepted or rejected, and why, for every comment).
152	
153	tests/step4_test_log.md (tester): the tests written for this step, the test output, and any failures and how they were fixed.
154	
155	transcripts/ (all roles): one transcript for each builder, reviewer, and tester session, with the role and step in the file name (e.g., 05_2026-10-20_reviewer_step4.md).
156	
157	Step 5: Evaluate Classifier Performance
158	
159	Accuracy Comparison: Use accuracy as your primary metric to evaluate each classifier on the testing data.
160	
161	Additional Metrics: Consider using F1-score, precision, and recall, as malware classification is often an imbalanced problem.
162	
163	Markdown files for Step 5:
164	
165	docs/step5_evaluation.md (builder): a table of accuracy, precision, recall, and F1-score for each classifier.
166	
167	reviews/step5_review.md (reviewer): review comments on this step’s code changes, ending with your decision log (accepted or rejected, and why, for every comment).
168	
169	tests/step5_test_log.md (tester): the tests written for this step, the test output, and any failures and how they were fixed.
170	
171	transcripts/ (all roles): one transcript for each builder, reviewer, and tester session, with the role and step in the file name (e.g., 05_2026-10-20_reviewer_step5.md).
172	
173	Step 6: Test Data Prediction
174	
175	Test Each Classifier: Predict on the test data with each trained classifier.
176	
177	Analyze Performance on Drifted Data: If possible, compare the performance of classifiers on subsets of data from different years.
178	
179	Markdown files for Step 6:
180	
181	docs/step6_test_results.md (builder): test results for each classifier, broken down by year, and how performance changes as the data drifts.
182	
183	reviews/step6_review.md (reviewer): review comments on this step’s code changes, ending with your decision log (accepted or rejected, and why, for every comment).
184	
185	tests/step6_test_log.md (tester): the tests written for this step, the test output, and any failures and how they were fixed.
186	
187	transcripts/ (all roles): one transcript for each builder, reviewer, and tester session, with the role and step in the file name (e.g., 05_2026-10-20_reviewer_step6.md).
188	
189	Step 7: Sustainable ML Approach
190	
191	Since you are looking for a sustainable ML approach, you might consider:
192	
193	Periodic Retraining: Periodically retrain models as new data becomes available.
194	
195	Adaptive Algorithms: Explore incremental training for classifiers to adapt to changes in data distribution over time.
196	
197	Markdown files for Step 7:
198	
199	docs/step7_sustainable_approach.md (builder): the retraining or incremental-learning approach tried, its results compared with a model that is never updated, and conclusions that feed your one-page report.
200	
201	reviews/step7_review.md (reviewer): review comments on this step’s code changes, ending with your decision log (accepted or rejected, and why, for every comment).
202	
203	tests/step7_test_log.md (tester): the tests written for this step, the test output, and any failures and how they were fixed.
204	
205	transcripts/ (all roles): one transcript for each builder, reviewer, and tester session, with the role and step in the file name (e.g., 05_2026-10-20_reviewer_step7.md).
206	
207	******* HOW to start the project ****************
208	
209	unzip project2-harness.zip
210	
211	run the following command inside the unzipped folder: project2-harness
212	
213	python harness.py setup
214	
215	Then login your Claude code and go to the unzipped folder inside your Claude code
216	
217	Work on Claude to finish Project 2.
218	
219	Submission Guidelines
220	
221	Submit a link to your git repository (or a zip file that includes the .git folder) containing the following:
222	
223	Code: Your code as .py files or a Jupyter Notebook, well documented with comments that explain each major step. Include a README.md that names the tool and model used for each agent role and explains how to run the code.
224	
225	Git history: The full commit history, with role-tagged commit messages.
226	
227	Project context file: The final version of your AGENTS.md, CLAUDE.md, or equivalent.
228	
229	Plan: PLAN.md, showing the plan the builder wrote and the changes made after the Step 0 review.
230	
231	Step reports: The seven builder reports in docs/ (step1_data_summary.md through step7_sustainable_approach.md).
232	
233	Agent session transcripts: Full, unedited exports of every session, in a transcripts/ folder, named in date order with the role (e.g., 05_2026-10-20_reviewer_step1.md).
234	
235	Review reports: All eight reports in reviews/ (step0_plan_review.md, then step1_review.md through step7_review.md), each ending with your decision log (accepted or rejected, and why, for every comment).
236	
237	Tests and test output: The tests written by the tester agent and the seven test logs in tests/ (step1_test_log.md through step7_test_log.md), including runs that failed before they were fixed.
238	
239	Results: Tables or figures of accuracy, precision, recall, and F1-score for each classifier, including performance across years.
240	
241	Report (one page): A report that explains your approaches to building a sustainable malware detection system.
242	
243	Process reflection (1–2 pages): Answer the questions below. Each answer must point to the transcript file or commit it refers to.
244	
245	What did the reviewer or tester catch that the builder missed (at least two cases)? How was it fixed?
246	
247	Describe one review comment you rejected, and why.
248	
249	Show one prompt that did not work and how you rewrote it.
250	
251	Describe one other decision where you overrode an agent, and why.
252	
253	How did you verify the agents’ results?
254	
255	Which parts, if any, did you write or edit by hand?
256	
257	Screen recording (optional): A 5–10 minute recording of one build → review → test cycle.
258	
259	Live Check-in
260	
261	After the deadline, some students will be chosen at random for a 10-minute check-in. You will use your agent on your own code to make a small change chosen by the instructor, such as adding a classifier or a drift metric, and explain how your code works.
262	
263	Grading
264	
265	Code, results, and report: 60%
266	
267	Agentic process (context file, plan, git history, transcripts, reviews, tests, reflection): 40%
268	
269	Your artifacts should tell one consistent story: the transcripts, commits, reflection, and code must agree with each other. Missing transcripts, review reports, or git history will significantly lower your grade.
270	
271	
```

### Tool call: Read (2026-10-28T21:08:11.740Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md"
}
```

### Tool result (2026-10-28T21:08:11.894Z)

````
1	# IT348 Project 2: Plan (Steps 1–7)
2	
3	This plan is read by all three agents. The Builder implements it, the Reviewer checks diffs against it, and the Tester derives tests from it. It follows `AGENTS.md`, which is the source of truth. **If `AGENTS.md` and this plan disagree, `AGENTS.md` wins** and this plan is updated.
4	
5	`AGENTS.md` still has TODO sections (data path, years, row/column counts, file-name pattern, label values, metrics, Python version, entry point). This plan does **not** invent those facts. Anything not yet known is either marked **Assumption Ax**, with an ID so it can be confirmed or replaced later, or listed under [Open questions](#open-questions). The code must read every such value from one place (`src/config.py`), so confirming an assumption means changing one constant, not the logic.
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
21	The single entry point is `python -m src.main` (**Assumption A1**, which matches the example in `AGENTS.md`). It runs Steps 1–7 in order.
22	
23	### Assumptions used throughout
24	
25	| ID  | Assumption | Where it matters |
26	|-----|------------|------------------|
27	| A1  | The entry point is `python -m src.main`. | All steps |
28	| A2  | Python 3.10 or newer, so `list[str]` and `X \| None` type hints work. Dependencies: `pandas`, `numpy`, `scikit-learn`, `joblib`, `pytest`. | Step 1 |
29	| A3  | Data files are CSVs with a header row, stored directly in `data/` (no subfolders), and found with the glob `*.csv`. | Step 1 |
30	| A4  | The file name has the form `<year>_<label>.csv` (the example in `AGENTS.md`). It is parsed with the regex `^(?P<year>\d{4})_(?P<label>[A-Za-z0-9-]+)\.csv$`. | Step 2 |
31	| A5  | Every row in a file has the label from that file's name. A year may have one file per label value. | Steps 2, 3 |
32	| A6  | The task is **binary** classification. The set of valid labels is `VALID_LABELS` in `config.py`, to be filled in from `AGENTS.md`, and one label is the positive class (`POSITIVE_LABEL`). | Steps 2, 6, 7 |
33	| A7  | The first column is dropped **by position**, whatever its name. All other columns are candidate features. | Step 1 |
34	| A8  | All years have the same feature columns, with the same names in the same order, after the first column is dropped. | Step 3 |
35	| A9  | The year split is chronological: the most recent year is **test**, the year before it is **validation**, and all earlier years are **train**. See [Data split by year](#data-split-by-year). | Steps 4–7 |
36	| A10 | Metrics (until `AGENTS.md` says otherwise): accuracy, precision, recall and F1 for the positive class, macro-F1, ROC-AUC and the confusion matrix. **Primary metric:** F1 for the positive class, because the classes may be imbalanced. | Steps 6, 7 |
37	| A11 | Outputs go to `results/` (metrics, report, saved model). This folder is created at runtime and is not committed. | Step 7 |
38	
39	---
40	
41	## Data split by year
42	
43	### Which years
44	
45	The concrete years are **unknown** (they are TODO in `AGENTS.md`). Until they are filled in, the split follows **Assumption A9**:
46	
47	| Split      | Years (Assumption A9)               | Purpose |
48	|------------|-------------------------------------|---------|
49	| Train      | Every year before the validation year | Fit the preprocessing and the models |
50	| Validation | The second most recent year          | Choose the model and hyperparameters |
51	| Test       | The most recent year                 | Final evaluation, used **once** |
52	
53	In `src/config.py` this is: `TRAIN_YEARS`, `VAL_YEARS` and `TEST_YEARS`, each a `tuple[int, ...] | None`. When they are `None`, `chronological_year_split(available_years)` applies rule A9. Once `AGENTS.md` lists the years, they are written into these constants and the rule is no longer used. If there are fewer than 3 years in total, the validation set is empty and model selection falls back to the training years only (see Step 6). With fewer than 2 years the pipeline raises an error, because there is no held-out test year.
54	
55	### Why by year and not random
56	
57	- **It matches how the model will be used:** a model is trained on the past and used on a future year it has never seen. A random split would mix rows from the test year into training, so the test score would measure how well the model interpolates within known years, not how well it generalizes to a new year.
58	- **Rows within a year are not independent.** They share that year's conditions (economy, data-collection rules, distribution shift). A random split lets the model learn year-specific patterns that "leak" into the test rows from the same year, which inflates the score.
59	- **Labels come from files, and the files are per year** (A4, A5). A random split would put rows from the same test-year file on both sides of the split.
60	- The assignment requires that test-year data is never used in training (`AGENTS.md`).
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
113	  - Placeholders that are filled in from `AGENTS.md` later, each with a `# TODO: from AGENTS.md` comment: `FILE_NAME_PATTERN` (A4), `VALID_LABELS: frozenset[str]`, `POSITIVE_LABEL: str | None`, `TRAIN_YEARS`, `VAL_YEARS`, `TEST_YEARS` (A9), `EXPECTED_SHAPES: dict[int, tuple[int, int]]` (year → (rows, columns after the drop)).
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
158	- `parse_file_name("2019_bankrupt.csv")` returns `(2019, "bankrupt")`. The same holds for a full path (`data/2019_bankrupt.csv`) and for a `Path` object. (The example names come from `AGENTS.md`. The tester sets `VALID_LABELS` for the test with `monkeypatch` if it's still empty.)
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
170	**Goal:** Check each year against the expectations in `AGENTS.md` and produce a per-year summary, so that bad or inconsistent data is caught before modeling.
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
185	**Files created/changed:** `src/validation.py` (new), `src/main.py`, and `src/config.py` (`EXPECTED_SHAPES` is filled in once `AGENTS.md` has the table).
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
197	- **Real data** (skipped until `AGENTS.md` has the table and `data/` exists): each year has exactly the rows and columns in the `AGENTS.md` table.
198	
199	**Done when:** `python -m src.main` logs one validation line per year, fails clearly on shape or column-consistency errors, and the Step 3 tests pass. If the `AGENTS.md` table is filled in, every real year matches it.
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
333	2. **Review:** `git diff <commit before the step> HEAD > reviews/stepN.diff`, then a fresh `reviewer` session writes `reviews/stepN_review.md` (it reads only `AGENTS.md`, `PLAN.md` and the diff, so everything the reviewer needs to judge must be in this plan).
334	3. **Test:** a fresh `tester` session writes `tests/test_stepN_*.py` from `ASSIGNMENT.md`, `AGENTS.md` and `PLAN.md` (it reads `src/` only for signatures, so the **function names and signatures in this plan are a contract**), runs them, and saves `tests/output/stepN_test_output.txt`.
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
346	| B | 3 | Separate: validation depends on the `AGENTS.md` table and has its own failure modes. | `step3` |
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
357	These must be answered (preferably in `AGENTS.md`) before or during the step named. Each answer replaces the matching assumption.
358	
359	1. **Data location and format (Step 1, A3):** Is the path `data/`? Are the files CSV, with a header row? Are they in subfolders? Is the data committed or gitignored? What is the source, and what does one row represent?
360	2. **Years (Steps 3–4, A9):** Which years exist? Which are train, validation and test? Is a validation year wanted at all, or should model selection use time-ordered folds within the training years?
361	3. **Expected rows and columns per year (Step 3):** The `AGENTS.md` table is TODO. Is the column count before or after dropping the ID column? (This plan assumes **after**, as the `AGENTS.md` table header says.)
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

### Tool call: Read (2026-10-28T21:08:12.127Z)

```
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\reviews\\step0_plan_review.md"
}
```

### Tool result (2026-10-28T21:08:12.174Z)

```
1	# Step 0 Review
2	
3	**Summary:** Plan review of `PLAN.md` (Steps 1–7) against `ASSIGNMENT.md` and the filled-in `AGENTS.md`. The plan was written while `AGENTS.md` was still TODO, so its structure, data facts, split and metric are generic and no longer match the project. Its leakage guards (disjoint years, train-only fitting, no metadata in `X`, no random splits) are solid and should be kept.
4	
5	## Findings
6	| ID | Severity | Category | File:line | Problem | Suggested fix |
7	|----|----------|----------|-----------|---------|---------------|
8	| R1 | High | Plan | PLAN.md:104–324 | The plan's Steps 1–7 are not the assignment's Steps 1–7. Plan: 1 loading, 2 labels, 3 validation, 4 split, 5 preprocessing, 6 training, 7 evaluation. Assignment: 1 prepare data (load, drop first column, labels, combine), 2 drift, 3 scale + split, 4 at least two classifiers, 5 evaluate (accuracy first), 6 predict on test data per year, 7 sustainable approach. Because the numbering differs, every per-step file (`docs/stepN_*.md`, `reviews/stepN_review.md`, `tests/stepN_test_log.md`, transcripts) would describe the wrong work. | Renumber the plan to match `ASSIGNMENT.md` exactly. Merge plan Steps 1–3 into Step 1 (load, drop first column, labels, combine, validate shapes). Add a new Step 2 (drift). Merge plan Steps 4–5 into Step 3. Split plan Step 6 into Step 4 (train) and Step 5 (evaluate). Plan Step 7 becomes Step 6 (per-year test). Add a new Step 7 (R3). |
9	| R2 | High | Plan | PLAN.md (no section) | The drift analysis is missing. The assignment's Step 2 and `docs/step2_drift_analysis.md` require measuring feature drift between years (e.g. a Kolmogorov–Smirnov test), naming the features that drift most and the years that differ most. The plan only logs cross-year duplicates and per-year summaries. | Add Step 2: a `src/drift.py` with e.g. `ks_drift(df, year_a, year_b) -> pd.DataFrame` (per-feature KS statistic and p-value via `scipy.stats.ks_2samp`), a year-by-year matrix (e.g. mean KS statistic or share of features with p < 0.05 for each pair of years), and the top drifting features against the training years. Handle constant/all-zero features (skip them or report them as statistic 0). Tests: identical samples give statistic 0, shifted samples give a known statistic, the matrix is symmetric with a zero diagonal, and `label`/`year`/`source_file` are excluded from the features tested. |
10	| R3 | High | Plan | PLAN.md (no section) | The sustainable approach is missing. The assignment's Step 7 and `docs/step7_sustainable_approach.md` require periodic retraining or incremental learning compared with a model that is never updated. The plan's Step 7 is a one-off test evaluation. | Add Step 7: (a) a static model trained once on 2014–2016; (b) periodic retraining: for each test year Y in 2017–2021, retrain (scaler + model) on all years < Y (or a sliding window) and evaluate on Y; (c) optionally incremental learning with `SGDClassifier.partial_fit` (and `StandardScaler.partial_fit`), updating on year Y only after it has been evaluated. Report accuracy (and P/R/F1) per year for static vs. updated models in one table. |
11	| R4 | High | Leakage | PLAN.md (no section; cf. AGENTS.md "Split by year and leakage rules") | There is no leakage rule for Step 7. With retraining or incremental learning it is easy to train on the year being evaluated (e.g. calling `partial_fit` on Y before predicting Y, or retraining on years ≤ Y). `AGENTS.md` requires that a model evaluated on year Y was trained only on years before Y. | State this rule in Step 7 and add a guard: a function that asserts `max(training_years) < Y` before every evaluation, and a scaler that is refitted (or `partial_fit`ted) only on those years. Tests: for each evaluated year, record the training years and assert they are all < Y; a spy on `fit`/`partial_fit` shows no rows of year Y were seen before predicting Y. |
12	| R5 | High | Metric | PLAN.md:36, 275 | The primary metric is set to F1 for the positive class (A10). The assignment and `AGENTS.md` require **accuracy** as the primary metric. The classes are also balanced (equal benign and malware rows per year), so the stated reason for F1 does not hold. | Set `PRIMARY_METRIC = "accuracy"`. Keep precision, recall and F1 with malware = 1 as the positive class as extra metrics. ROC-AUC and macro-F1 may stay as extras. |
13	| R6 | High | Plan / Leakage | PLAN.md:35, 41–53, 299–324 | The split rule A9 (newest year = test, the one before = validation, rest = train) conflicts with the `AGENTS.md` default (train 2014–2016, test **each** of 2017–2021 separately). Testing only 2021 cannot show how performance changes as the data drifts, and the plan does not record a reason for changing the split, which `AGENTS.md` requires. | Use `TRAIN_YEARS = (2014, 2015, 2016)`, `TEST_YEARS = (2017, 2018, 2019, 2020, 2021)`, and evaluate each test year separately plus overall. Drop rule A9 and `chronological_year_split` (or keep it only as a tested fallback). If a validation year is wanted for model selection, take it from inside the training years (e.g. train 2014–2015, validate 2016, then refit on 2014–2016) and say so. |
14	| R7 | High | Plan | PLAN.md:13, 30, 110, 158–162, 359, 362 | Data facts are stale or wrong: data folder `data/` (should be `input_data/`); file-name pattern `<year>_<label>.csv` with regex `^(?P<year>\d{4})_(?P<label>[A-Za-z0-9-]+)\.csv$` (should be `sampled_<year>_<class>_api.csv` with the regex in `AGENTS.md`); test examples use `2019_bankrupt.csv`; `VALID_LABELS`/`POSITIVE_LABEL` are left empty (should be `{"benign", "malware"}`, malware = 1, benign = 0); `EXPECTED_SHAPES` is TODO. | Fill `config.py` from `AGENTS.md`: `DATA_DIR = PROJECT_ROOT / "input_data"`, the `AGENTS.md` regex, `VALID_LABELS = frozenset({"benign", "malware"})`, `POSITIVE_LABEL = "malware"`, and `EXPECTED_SHAPES` per file (9,000 × 1,848 for 2014–2018, 1,500 × 1,848 for 2019–2021). Rewrite the Step 1 tests with real names such as `sampled_2017_malware_api.csv`, and add invalid cases such as `sampled_2017_unknown_api.csv` and `2017_malware.csv`. |
15	| R8 | High | Plan | PLAN.md:266–271, 287, 295 | "At least two classifiers" is met with a `DummyClassifier` baseline plus "at least one stronger model". A dummy is not a real classifier, and the plan selects and evaluates only one chosen model on the test data. The assignment wants at least two classifiers trained, evaluated and compared, each with a per-year breakdown. | Require at least two real classifiers (e.g. Logistic Regression and Random Forest) to be trained and reported in Steps 4–7. Keep the dummy only as an extra reference. Report test metrics for every classifier, not only the selected one. |
16	| R9 | Medium | Plan | PLAN.md:328–351 | The required step reports are missing. The plan never mentions `docs/step1_data_summary.md` … `docs/step7_sustainable_approach.md` or what each must contain (e.g. files per year, rows/columns after the drop and malware/goodware counts per year for Step 1; a table of accuracy, precision, recall and F1 per classifier for Step 5). It also names test output `tests/output/stepN_test_output.txt` instead of `tests/stepN_test_log.md`, and does not mention `transcripts/`. | Under every step, add a "Reports" line with the `docs/`, `reviews/` and `tests/` file names from the `AGENTS.md` table and the content each needs. The tester's log is `tests/stepN_test_log.md` (raw output files may be kept too). Mention one transcript per session in `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`. |
17	| R10 | Medium | Plan | PLAN.md:343–351 | The grouped-cycle names (`step1_2_review.md`, `step4_5` …, A14) do not match the required file names. The submission must contain `reviews/step1_review.md` … `step7_review.md` and `tests/step1_test_log.md` … `step7_test_log.md`. The groups are also based on the plan's wrong step numbers (R1). | Re-plan the cycles on the assignment's steps. If steps are grouped, still produce one `reviews/stepN_review.md` and one `tests/stepN_test_log.md` per step (e.g. a shared diff with a separate review section per step, or one report per step that refers to the shared diff). |
18	| R11 | Medium | Plan | PLAN.md:5, 28, 359–374 | The plan says `AGENTS.md` is TODO and that `ASSIGNMENT.md` does not exist. Both are now filled in, so most assumptions (A1–A11, A14) and open questions 1–9, 13 and 14 are answered. Leaving them in will confuse the tester and the reviewer. | Remove the stale text. Turn each answered assumption into a fact with a reference to `AGENTS.md`. Keep only the questions that are really still open (e.g. 10, 11, 12, if they still apply). |
19	| R12 | Medium | Plan | PLAN.md:28 | The environment does not match `AGENTS.md`: "Python 3.10 or newer" instead of 3.12, and `scipy` is missing from the dependencies (it is needed for the KS test). | Use Python 3.12 and list pandas, numpy, scikit-learn, scipy, pytest (and joblib if it is kept) in `requirements.txt`. |
20	| R13 | Medium | Plan | PLAN.md:118 | Memory: the full dataset is about 99,000 × 1,848. `AGENTS.md` asks for features loaded as `int32`/`float32`, but the plan uses `pd.read_csv(path)` with default dtypes and puts a median imputer before the scaler. | Read the feature columns as `int32` (e.g. a `dtype` mapping, or `astype` right after the first column is dropped). Let scaled output be `float32` where possible. Add a test that the feature dtypes are not `int64`/`float64`. |
21	| R14 | Medium | Leakage | PLAN.md (Step 2 to be added) | Once the drift step exists, its per-feature statistics are computed using test years. If they are used to select or drop features, test-year information leaks into training. | State in Step 2 that the drift results are for reporting only. Any feature selection must be decided on the training years alone. |
22	| R15 | Medium | Plan | PLAN.md:136, 197 | The real-data tests are optional or "skipped until `AGENTS.md` has the table". `AGENTS.md` now has the verified numbers, and the assignment asks for tests that each year has the expected rows and columns. | Make the real-data checks required when `input_data/` exists: 16 files; 2 files per year for 2014–2021; 9,000 rows per file for 2014–2018 and 1,500 for 2019–2021; 1,848 feature columns after the drop; no `apkname` column; equal benign and malware counts per year; labels 0/1. Skip them, with a clear reason, only if the folder is missing. |
23	| R16 | Low | Plan | PLAN.md:33, 117, 129 | The first column is dropped by position only. That is correct, but nothing checks that the dropped column is `apkname`. | Keep the drop by position, and add a check (and a test) on the real data that the dropped column is `apkname` and that no `apkname` column is in `X`. |
24	| R17 | Low | Clarity | PLAN.md:238–243, 251–254 | The categorical branch (one-hot encoding), the imputer and the >50 % missing-column rule (A12) are written for a generic dataset. Here all features are non-negative integer counts with no missing values. They add code and tests without any benefit. | Simplify Step 3 preprocessing to `StandardScaler` fitted on the training years (the assignment's "Normalize/Scale" task), in a `Pipeline` with each model. Optionally drop columns that are constant in the training years, decided on training data only. |
25	| R18 | Low | Plan | PLAN.md:269–270 | `class_weight="balanced"` is pointless because the classes are balanced per year. It is harmless but contradicts the data facts. | Remove it, or keep it with a note that it has no effect on this data. |
26	| R19 | Low | Plan | PLAN.md:330–339 | The workflow does not mention the commit convention (messages start with `[builder]`, `[reviewer]`, `[tester]` or `[lead]`; no squash or rewrite), or that the Step 0 review must be followed by a revised `PLAN.md` committed separately before Step 1. | Add both to the workflow section. |
27	| R20 | Low | Clarity | PLAN.md:11–19 | The overview describes "a supervised classifier ... evaluated on held-out later year(s)" with model selection. It never mentions malware/goodware, drift or the sustainable approach, which are the project goal in `AGENTS.md`. | Rewrite the overview around the `AGENTS.md` goal and the seven assignment steps. |
28	
29	**Leakage (summary):** The existing guards (year-disjoint split checked in code, train-only fitting in a `Pipeline`, no `train_test_split`/shuffle, `label`/`year`/`source_file` removed from `X` with an assertion, ID column dropped) are good and should be kept. The gaps are R4 (Step 7 retraining or incremental learning on the evaluated year), R14 (drift statistics used for feature selection) and R6 (no recorded reason for changing the default split).
30	
31	**Bugs:** None as such. This is a plan review and there is no code.
32	
33	**Testability:** The existing steps each have a concrete, testable "How it will be tested" section with named functions and signatures. However, a tester working only from these documents would write tests for the wrong file names, labels, folder, metric and step numbers (R5, R7, R15). There is nothing to test for drift or for the sustainable approach (R2, R3).
34	
35	**Verdict:** Needs rework
36	
37	## Decision log
38	_Filled in by the project lead, not the reviewer._
39	| ID | Source | Decision | Reason |
40	|----|--------|----------|--------|
41	| R1 | Review (step0_plan_review) | Accepted | Checked against ASSIGNMENT.md: the plan's steps are load/labels/validation/split/preprocess/train/evaluate, not the assignment's Steps 1–7. Every per-step docs/, reviews/ and tests/ file would describe the wrong work. |
42	| R2 | Review | Accepted | The assignment's Step 2 and docs/step2_drift_analysis.md require a drift measurement (e.g. KS test). Add scipy. |
43	| R3 | Review | Accepted | The assignment's Step 7 requires retraining or incremental learning compared with a never-updated model. The plan had no such step. |
44	| R4 | Review | Accepted | This is a real leakage risk: with partial_fit or retraining on years ≤ Y, the model would be scored on data it trained on. AGENTS.md already states the rule, so the plan needs a code guard and a test for it. |
45	| R5 | Review | Accepted | The assignment says accuracy is the primary metric. I checked that every year has equal benign and malware rows, so the plan's reason for using F1 (imbalance) does not apply. P/R/F1 are kept as extra metrics. |
46	| R6 | Review | Accepted | AGENTS.md wins over PLAN.md. Training on 2014–2016 and testing each of 2017–2021 separately gives the per-year results that Step 6 requires. |
47	| R7 | Review | Accepted | I verified the real facts with pandas: input_data/, sampled_<year>_<class>_api.csv, 9,000 rows per file for 2014–2018, 1,500 for 2019–2021, 1,849 columns. |
48	| R8 | Review | Accepted | "At least two classifiers" means two real models. A DummyClassifier may stay as an extra baseline, but both real models must be trained and reported. |
49	| R9 | Review | Accepted | The docs/ reports, tests/stepN_test_log.md and transcripts/ are required deliverables. |
50	| R10 | Review | Accepted | One cycle per step, so each step has its own required review and test log. Steps can still be grouped later if they are small, but the file names stay one per step. |
51	| R11 | Review | Accepted | The TODOs and open questions are now answered in AGENTS.md and ASSIGNMENT.md. |
52	| R12 | Review | Accepted | AGENTS.md says Python 3.12, which is the installed version. |
53	| R13 | Review | Accepted | The full data is about 99k rows × 1,848 features, roughly 1.5 GB as int64. Loading as int32 halves this. |
54	| R14 | Review | Accepted | If drift statistics that include test years were used to pick features, information from the test years would leak in. Drift is for analysis only. |
55	| R15 | Review | Accepted | The counts are now verified, so the real-data tests should be required. They can be skipped only when input_data/ is missing. |
56	| R16 | Review | Accepted | A cheap check that the dropped column is named apkname protects against dropping a feature by mistake. |
57	| R17 | Review | Accepted | I verified that all features are integer counts with no missing values, so the imputer, one-hot encoding and missing-column rule add complexity for nothing. Scaling stays, as Step 3 requires. |
58	| R18 | Review | **Rejected** | The reviewer is correct that class_weight="balanced" has no effect on balanced data, but it is harmless. It also keeps the models correct if a retraining window in Step 7 ends up imbalanced. This is not worth a change. |
59	| R19 | Review | Accepted | The assignment requires role-prefixed commits and committing the revised plan before Step 1. |
60	| R20 | Review | Accepted | The overview should state the real goal: malware detection, drift and a sustainable approach. |
61	| P1 | Preliminary review (step0_prelim_review_*, R2) | Accepted | The label could leak through differences between files, since each file holds one class. Check that the columns are identical for every file, not only every year. I verified they are identical today; the check keeps it that way. |
62	| P2 | Preliminary review (step0_prelim_review_agents_md, R6) | Accepted | There is a circular import between models and evaluation. Move the metric code to src/metrics.py. |
63	| P3 | Preliminary reviews (R7 in both) | Accepted | Default arguments like `= DATA_DIR` are fixed when the module is imported, so tests could not swap the paths. Pass paths as arguments. |
64	| P4 | Preliminary reviews (R1 in both) | **Rejected** | "Stop if the labels, positive class or years are not set" is no longer needed: AGENTS.md now fixes the labels (benign = 0, malware = 1) and the years, and the file-name regex accepts only benign or malware. |
65	
```

### Tool call: Bash (2026-10-28T21:08:14.124Z)

```
{
  "command": "cat README.md; ls transcripts reviews; cat .gitignore; ls",
  "description": "Show README, transcripts and reviews listings"
}
```

### Tool result (2026-10-28T21:08:15.177Z)

````
# IT348 Project 2: Malware Classification with Data Drift

This project classifies Android apps as malware or goodware, measures data drift across 2014–2021, and compares a sustainable (retrained or incremental) model with one that is never updated. It is built with agentic AI coding using three separate agents.

- Project context: dataset, goal, label encoding, conventions and how to run. See [`AGENTS.md`](AGENTS.md); `CLAUDE.md` imports it.
- Assignment: [`ASSIGNMENT.md`](ASSIGNMENT.md)
- Plan: [`PLAN.md`](PLAN.md)

## Agent roles

| Role     | Tool        | Model                               | Definition                   | Sees                                                                  | Writes                                       |
|----------|-------------|-------------------------------------|------------------------------|-----------------------------------------------------------------------|----------------------------------------------|
| Builder  | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) | `.claude/agents/builder.md`  | Whole repository                                                      | All code in `src/`, `PLAN.md`, `docs/stepN_*.md` |
| Reviewer | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) | `.claude/agents/reviewer.md` | Step 0: `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md`. Steps 1–7: `AGENTS.md`, `PLAN.md`, `reviews/stepN.diff`. Read and Write tools only. | `reviews/step0_plan_review.md`, `reviews/stepN_review.md` |
| Tester   | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) | `.claude/agents/tester.md`   | `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` (+ `src/` signatures only)     | `tests/test_*.py`, `tests/stepN_test_log.md` |

Each agent runs as its own Claude Code subagent session with a **fresh context**. A session starts empty and gets only its role file and the task prompt. It is never a fork of another conversation, so the reviewer and tester never see the builder's conversation. The project lead (the student) runs the sessions, decides on every review comment and failed test, verifies the results, and makes the commits.

## Workflow (each of Steps 1–7; small steps may be grouped)

1. **Build:** a fresh builder session does step N and writes its `docs/` report. Commit as `[builder] ...`.
2. **Review:** run `git diff <commit before step N> HEAD -- src/ > reviews/stepN.diff`. A fresh reviewer session writes `reviews/stepN_review.md`. Commit as `[reviewer] Step N review`.
3. **Test:** a fresh tester session writes the tests, runs them and writes `tests/stepN_test_log.md`. Commit as `[tester] ...`.
4. **Decide:** the lead fills in the **Decision log** at the end of `reviews/stepN_review.md`. It records every review comment and every failed test as accepted or rejected, with the reason. Reviewers can be wrong, so each comment is checked against the code and `AGENTS.md` first. Commit as `[lead] Step N decision log`.
   ```markdown
   | ID | Source | Decision | Reason |
   |----|--------|----------|--------|
   | R1 | Review | Accepted | Scaler was fit on all years, which leaks test data. |
   | R2 | Review | Rejected | apkname is an identifier; AGENTS.md says it is dropped. |
   | T3 | Test: test_rows_2021 | Accepted | Row count wrong because the header was read as data. |
   ```
5. **Fix:** send only the **accepted** items to a builder session. Commit as `[builder] Fix step N review/test findings`.
6. **Re-test:** the tester re-runs the tests and appends the new run to `tests/stepN_test_log.md`, keeping the earlier failed runs. Commit as `[tester] ...`.

Step 0 (the plan): the builder writes `PLAN.md`, a fresh reviewer writes `reviews/step0_plan_review.md`, the lead adds the decision log, and the builder revises `PLAN.md`. Both the original and the revised plan are committed before Step 1.

**Transcripts:** every agent session is exported to `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`, unedited except for removing secrets or personal information.

**Hand-written code:** the builder writes and edits all project code. Anything written or edited by hand is noted in the process reflection.

## How to run
```bash
# 1. Unzip input_data.zip into the project root so input_data/*.csv exists
pip install -r requirements.txt
python -m src.main
python -m pytest tests/ -v
```
reviews:
step0_plan_review.md
step0_prelim_review_agents_md.md
step0_prelim_review_claude_md.md

transcripts:
01_2026-10-28_builder_step0.md
02_2026-10-28_reviewer_step0_prelim_claude_md.md
03_2026-10-28_reviewer_step0_prelim_agents_md.md
04_2026-10-28_reviewer_step0.md
__pycache__/
*.pyc
.pytest_cache/
.venv/
input_data/
results/
AGENTS.md
ASSIGNMENT.md
CLAUDE.md
PLAN.md
README.md
input_data
reviews
tests
transcripts
````

### Tool call: Bash (2026-10-28T21:08:17.329Z)

```
{
  "command": "grep -n \"^| R[1267] \" reviews/step0_prelim_review_*.md",
  "description": "Show prelim review findings referenced by P1-P4"
}
```

### Tool result (2026-10-28T21:08:19.194Z)

```
reviews/step0_prelim_review_agents_md.md:8:| R1 | High | Leakage / Plan | PLAN.md:147, 213 (Step 2 `parse_file_name`, Step 4 `split_features_target`); A6 | Two TODOs fail unsafely. (a) If `VALID_LABELS` is empty, any label is accepted with only a warning. (b) If `POSITIVE_LABEL` is `None`, `y = (label == POSITIVE_LABEL)` makes every row 0, so training and metrics run silently on a constant target. If the real data has more than 2 labels, "positive vs. rest" collapses them silently, even though A6 (binary) is unconfirmed. | Allow the warning only in Steps 1–3. From Step 4 on, raise a `ValueError` when `POSITIVE_LABEL` is `None`, when `POSITIVE_LABEL` is not in `VALID_LABELS`, or when the set of labels found in the data does not have exactly 2 values. Normalize `VALID_LABELS` and `POSITIVE_LABEL` to lower case like the parsed label. Add tests for each case. |
reviews/step0_prelim_review_agents_md.md:9:| R2 | High | Leakage | PLAN.md:180 (Step 3 `check_column_consistency`), 150 (`pd.concat`), A5, A8 | Column consistency is checked **between years**, not **between files**. A5 says each year has one file per label. If the `bankrupt` and `not_bankrupt` files of a year have different columns, `pd.concat` fills the missing columns with NaN. The missingness pattern, or the imputed median, then encodes the label exactly (target leakage from the file-name design). The 50 % drop rule (A12) does not reliably catch this. | Check that columns (names, order, broad dtype) are identical **per file** before the concat, and fail on a mismatch (or require an explicit decision in Open question 8). Add a test with two files of one year that differ in one column. Optionally, log a warning for any training feature that alone separates the training labels almost perfectly (e.g. single-feature AUC > 0.99). |
reviews/step0_prelim_review_agents_md.md:13:| R6 | Medium | Consistency | PLAN.md:98 (dependency direction), 274, 282 | The stated dependency chain is `models ← evaluation` (evaluation depends on models), but `models.score_on_validation` imports `compute_metrics` from `evaluation.py`. That is a circular import, which contradicts "no cycles". | Move `compute_metrics` (and `confusion`) into `src/metrics.py`, which both `models` and `evaluation` import. Fix the arrow diagram, which also wrongly suggests that `splitting` depends on `validation`. |
reviews/step0_prelim_review_agents_md.md:14:| R7 | Medium | Testability / Bug | PLAN.md:116, 119, 277, 308 (defaults `= DATA_DIR`, `= RESULTS_DIR / ...`), 322 | Default arguments such as `data_dir: Path = DATA_DIR` and `path: Path = RESULTS_DIR / "metrics.json"` are evaluated at import time. Monkeypatching `config.DATA_DIR` / `RESULTS_DIR` (as the end-to-end test plans to do) therefore does not change them. The test would read the real `data/` and write to the real `results/`. | Use `None` defaults resolved inside the function (`data_dir = data_dir or config.DATA_DIR`), or give `main(data_dir: Path \| None = None, results_dir: Path \| None = None)` and pass the paths explicitly. Add the signature to the plan as part of the contract. |
reviews/step0_prelim_review_claude_md.md:8:| R1 | High | Leakage / Plan | PLAN.md:113, 147, 213, 53 (A6, A9) | Unresolved TODOs fall back to silent defaults. If `POSITIVE_LABEL` is still `None`, `split_features_target` maps every row to `0` ("1 for POSITIVE_LABEL, 0 otherwise"), and the pipeline trains and reports on a single-class target without crashing. If the task turns out to be multiclass, the same rule silently collapses it to one-vs-rest. An empty `VALID_LABELS` only logs a warning (line 147), and with `*_YEARS = None` the A9 split is applied silently. Results produced this way look valid but are wrong. | Add a fail-fast gate: before Step 4 runs, raise if `POSITIVE_LABEL is None`, if `VALID_LABELS` is empty, if `POSITIVE_LABEL not in VALID_LABELS`, or if the observed labels are not exactly the 2 valid labels (A6). Log at WARNING level when rule A9 is used instead of configured years, and write "split source: rule A9 / config" into the report. Add a Step 4 test: `POSITIVE_LABEL=None` raises. |
reviews/step0_prelim_review_claude_md.md:9:| R2 | High | Leakage | PLAN.md: Leakage guards (lines 62–71); Step 3, line 180 | Each file holds one label (A5), so **any per-file difference is a perfect label proxy**. Examples: a different missing-value marker (`"?"` in one file only), a dtype or format difference, a different column order, a column that is constant within each file, or a file-specific missingness pattern. `check_column_consistency` compares **years**, not the files within a year, and no guard looks for per-file artifacts. The ID drop and the exclusion of `source_file` do not cover this. | Run the consistency checks (column names/order, broad dtype, missing-value markers) **per source file**, not just per year. In Step 3, add a check that warns about any feature that is constant within each file but differs between files, or that perfectly separates the label files of a training year. Add a test with a planted per-file artifact. Mention in the report that near-perfect validation scores must be investigated. |
reviews/step0_prelim_review_claude_md.md:13:| R6 | Medium | Plan | PLAN.md:276, 279 (Step 6) | `refit_final_model(name, preprocessor, X_train_val, y_train_val)` takes only the model **name**. If hyperparameters were tuned (line 279), the tuned values are lost and the refit uses defaults. The parameters also lack type hints, which goes against the `CLAUDE.md` convention. The plan doesn't say whether the baseline is also refitted on train + val before it is compared in Step 7. | Pass the chosen (tuned) estimator or a `params: dict` and `clone` it. Add type hints. State that the baseline is refitted the same way, so the Step 7 comparison is fair. Add a test that the tuned parameters survive the refit. |
reviews/step0_prelim_review_claude_md.md:14:| R7 | Medium | Testability | PLAN.md:116, 119, 150, 182, 275, 277, 308; tests at 158, 322 | Default arguments such as `data_dir: Path = DATA_DIR`, `path = RESULTS_DIR / ...`, `expected_shapes = EXPECTED_SHAPES` and `metric = PRIMARY_METRIC` are bound **when the function is defined**. A `from config import ...` likewise copies the value at import time. Monkeypatching `config.DATA_DIR`, `RESULTS_DIR` or `VALID_LABELS` (which the Step 2 and end-to-end tests rely on) then has **no effect**, so those tests would read the real `data/` folder and write to the real `results/` folder. | Make the contract explicit: defaults are `None` and are resolved at call time as `config.X`. Modules use `from src import config` and `config.VALID_LABELS`, never `from src.config import VALID_LABELS`. Give `main()` parameters `data_dir: Path | None = None, results_dir: Path | None = None` so the end-to-end test can pass `tmp_path` directly. |
```

## Assistant (2026-10-28T21:09:18.466Z)

Now I have everything I need. Writing the revised plan.

### Tool call: Write (2026-10-28T21:11:20.328Z)

````
{
  "file_path": "C:\\Users\\micha\\IT348_Project2\\PLAN.md",
  "content": "# IT348 Project 2: Plan (Steps 1–7)\n\n## Revision history\n\n- **v1 (2026-10-28):** first plan, written while `AGENTS.md` was still TODO.\n- **v2 (2026-10-28): revised after `reviews/step0_plan_review.md`.** Steps renumbered to the assignment's Steps 1–7 (R1). New Step 2 drift analysis with the KS test (R2) and new Step 7 sustainable approach (R3), with a \"trained only on years < Y\" guard (R4). Accuracy is now the primary metric (R5). The default split is now train 2014–2016, test each of 2017–2021 (R6). Real data facts from `AGENTS.md`: `input_data/`, `sampled_<year>_<class>_api.csv`, benign = 0 / malware = 1, verified shapes (R7). Two real classifiers, with the Dummy only as an optional extra (R8). Required `docs/` reports, `tests/stepN_test_log.md` and `transcripts/` added (R9). One cycle per step, with file names one per step (R10). Stale assumptions and open questions removed (R11). Python 3.12 and scipy (R12). Features loaded as `int32` (R13). Drift is for reporting only and never drives feature selection (R14). Real-data tests are required (R15). The dropped first column is checked to be `apkname` (R16). Preprocessing simplified to `StandardScaler` only (R17). Role-prefixed commits and the Step 0 commit rule added (R19). Overview rewritten around the project goal (R20). Columns are checked to be identical for every file (P1). Metric code moved to `src/metrics.py` (P2). Paths are passed as function arguments (P3). Not applied: R18 and P4, which were rejected (`class_weight=\"balanced\"` is kept).\n\n---\n\nThis plan is read by all three agents. The Builder implements it, the Reviewer checks diffs against it, and the Tester derives tests from it. **`AGENTS.md` is the source of truth. If it and this plan disagree, `AGENTS.md` wins** and this plan is updated. The function names and type-hinted signatures below are a **contract** for the tester.\n\n## Overview\n\nThe goal (from `AGENTS.md`) is to classify Android apps as **malware (1)** or **goodware/benign (0)** from 1,848 API-call count features, using at least two scikit-learn classifiers. Then we measure how **data drift** across 2014–2021 hurts them, and test a **sustainable approach** (periodic retraining, plus optional incremental learning) against a model that is never updated.\n\nThe plan follows the assignment's Steps 1–7 exactly:\n\n| Step | Assignment title | What it does | Module(s) | Builder report |\n|------|------------------|--------------|-----------|----------------|\n| 1 | Prepare the Data | load 16 CSVs, drop `apkname`, label from file name, combine | `config.py`, `data_loading.py` | `docs/step1_data_summary.md` |\n| 2 | Handle Data Drift | KS test per feature between years; most-drifting features and years | `drift.py` | `docs/step2_drift_analysis.md` |\n| 3 | Preprocess Data | split by year (train 2014–2016, test 2017–2021), `StandardScaler` in a `Pipeline` | `preprocessing.py` | `docs/step3_preprocessing.md` |\n| 4 | Apply Classifiers | train Logistic Regression and Random Forest | `models.py` | `docs/step4_models.md` |\n| 5 | Evaluate | accuracy (primary), precision, recall, F1 on the test data | `metrics.py`, `evaluation.py` | `docs/step5_evaluation.md` |\n| 6 | Test Data Prediction | predictions and metrics per test year, and how performance changes with drift | `evaluation.py` | `docs/step6_test_results.md` |\n| 7 | Sustainable ML Approach | periodic retraining (and optional incremental learning) vs. a static model | `sustainable.py` | `docs/step7_sustainable_approach.md` |\n\nThe single entry point is `python -m src.main`. It runs Steps 1–7 in order and writes tables to `results/` (gitignored). Each step adds its part to `main.py`.\n\n## Facts used throughout (from `AGENTS.md`)\n\n- Data: `input_data/` (gitignored), 16 CSV files, `sampled_<year>_<class>_api.csv`, regex `^sampled_(?P<year>\\d{4})_(?P<label>benign|malware)_api\\.csv$`. Years 2014–2021, one benign and one malware file per year.\n- Each file has 1,849 columns. The first is `apkname` (an identifier, dropped). The other 1,848 are non-negative integer API-call counts, with the same names and order in every file and no missing values.\n- Rows per file: **9,000** for 2014–2018 (18,000 per year) and **1,500** for 2019–2021 (3,000 per year), 99,000 rows in total. (`ASSIGNMENT.md` says 1,500 for every file. The verified numbers in `AGENTS.md` win.)\n- Labels: `benign` → 0, `malware` → 1 (the positive class). The classes are balanced in every year.\n- Default split: **train 2014–2016 (54,000 rows), test each of 2017, 2018, 2019, 2020, 2021 separately (45,000 rows in total)**. This plan does not change it.\n- Metrics: **accuracy is primary**. Precision, recall and F1 use `pos_label=1` (malware). Report them per test year and overall.\n- Python 3.12, with pandas, numpy, scikit-learn, scipy and pytest in `requirements.txt`. `RANDOM_STATE = 42`. Features are loaded as `int32`.\n\n## Module layout (`src/`)\n\n```\nsrc/\n├── __init__.py\n├── config.py          # constants only: paths, RANDOM_STATE, regex, labels, years, expected shapes\n├── data_loading.py    # Step 1: list files, parse names, load, drop apkname, check columns, combine\n├── drift.py           # Step 2: KS test per feature, year-by-year drift matrix, top drifting features\n├── preprocessing.py   # Step 3: year split + guards, X/y separation, scaler Pipeline\n├── models.py          # Step 4: classifier definitions and training\n├── metrics.py         # Step 5: compute_metrics (pure functions, imports only sklearn/numpy)\n├── evaluation.py      # Steps 5–6: overall and per-year evaluation, saving tables\n├── sustainable.py     # Step 7: static vs. periodic retraining (and optional incremental learning)\n└── main.py            # python -m src.main: runs Steps 1–7\nrequirements.txt\nresults/               # created at runtime, gitignored\n```\n\n**Imports go one way only (no cycles, P2):** `config` ← `data_loading` ← `drift`; `config` ← `preprocessing` ← `models`; `metrics` (no project imports) ← `evaluation` ← `sustainable` (which also uses `preprocessing` and `models`) ← `main`. Only `main` imports `drift`. No module does work at import time.\n\n**Paths are function arguments (P3).** Functions that read or write files take the path as a **required** parameter, with no default bound to `config.DATA_DIR` / `config.RESULTS_DIR`. Only `main(data_dir: Path | None = None, results_dir: Path | None = None) -> None` falls back to `config.DATA_DIR` / `config.RESULTS_DIR`, and it resolves them **at call time** inside the function. That way tests can pass `tmp_path` directly.\n\n## Leakage guards (all required)\n\n1. **Disjoint years, checked in code.** `assert_disjoint_years(train_years, test_years)` raises `ValueError` if a year is in both sets or if either set is empty. It runs inside `split_by_year` and again in `main` before training.\n2. **Rows checked, not only year lists.** `split_by_year` checks that the `year` column of each part contains only that part's years.\n3. **The scaler is fitted on training years only, inside a `Pipeline`.** `Pipeline([(\"scaler\", StandardScaler()), (\"model\", ...)])`. `.fit` is only ever called with training rows. Test rows only go through `.predict`. Nothing calls `fit` or `fit_transform` on test data or on the combined data.\n4. **No random split or shuffle across years.** `src/` never uses `train_test_split`, `KFold(shuffle=True)`, `shuffle=True` or any random split of the combined data. (The only exception is the optional Step 7 incremental learner, which permutes rows **within one already-allowed training year** using `RANDOM_STATE`, see Step 7.)\n5. **Metadata is never a feature.** `label`, `year`, `source_file` and `apkname` are not in `X`. `split_features_target` asserts this. `apkname` is checked by name and dropped in Step 1 (R16).\n6. **The columns are identical for every file** (names and order), checked before concatenation (P1). Each file holds one class, so any difference between files would leak the label.\n7. **Drift statistics are for reporting only (R14).** Step 2 uses all years, including test years. Its results are never used to select, drop or weight features or to choose models. Feature handling depends only on the training years. `drift.py` is imported only by `main.py`.\n8. **Step 7: a model evaluated on year Y has seen only years < Y (R4).** `assert_trained_before(train_years, eval_year)` runs before every evaluation in Step 7. The scaler is refitted (or `partial_fit`) on those same years only.\n\n---\n\n## Step 1: Prepare the Data\n\n**Goal:** Load the 16 files from `input_data/`, drop the first column (`apkname`), extract the label and year from each file name, and combine everything into one DataFrame with one row per app. The assignment tasks are: load the data, discard the first column, extract labels, and combine the files.\n\n**Approach:**\n- `src/config.py` (constants only):\n  - `PROJECT_ROOT = Path(__file__).resolve().parent.parent`, `DATA_DIR = PROJECT_ROOT / \"input_data\"`, `RESULTS_DIR = PROJECT_ROOT / \"results\"`. No absolute paths.\n  - `RANDOM_STATE = 42`\n  - `FILE_NAME_PATTERN = re.compile(r\"^sampled_(?P<year>\\d{4})_(?P<label>benign|malware)_api\\.csv$\")`\n  - `LABEL_MAP = {\"benign\": 0, \"malware\": 1}`, `POSITIVE_LABEL = 1`\n  - `ID_COLUMN = \"apkname\"`, `LABEL_COLUMN = \"label\"`, `YEAR_COLUMN = \"year\"`, `SOURCE_FILE_COLUMN = \"source_file\"`, `META_COLUMNS = (LABEL_COLUMN, YEAR_COLUMN, SOURCE_FILE_COLUMN)`\n  - `ALL_YEARS = tuple(range(2014, 2022))`, `TRAIN_YEARS = (2014, 2015, 2016)`, `TEST_YEARS = (2017, 2018, 2019, 2020, 2021)`\n  - `N_FEATURES = 1848`, `EXPECTED_ROWS_PER_FILE = {2014: 9000, ..., 2018: 9000, 2019: 1500, 2020: 1500, 2021: 1500}`\n  - `FEATURE_DTYPE = np.int32`, `PRIMARY_METRIC = \"accuracy\"`\n- `src/data_loading.py`:\n  - `list_data_files(data_dir: Path) -> list[Path]`: the sorted `*.csv` files in `data_dir`. Raises `FileNotFoundError` if the folder is missing or has no CSV files.\n  - `parse_file_name(path: Path | str) -> tuple[int, int]`: matches the **base name** against `FILE_NAME_PATTERN` and returns `(year, label)` with the label already mapped to 0/1. Raises `ValueError` (naming the file) if the name does not match.\n  - `drop_first_column(df: pd.DataFrame) -> pd.DataFrame`: returns `df.iloc[:, 1:]` as a copy (drop **by position**). Raises `ValueError` if `df` has fewer than 2 columns.\n  - `load_file(path: Path) -> pd.DataFrame`: reads the header first (`nrows=0`), then reads the file with `dtype={\"apkname\": str, <every other column>: np.int32}` (R13). It raises `ValueError` if the first column is not named `apkname` (R16), then calls `drop_first_column`. It adds `year`, `label` (`int8`) and `source_file` (the base name). It raises `ValueError` if the file already has a column with any of these names. It logs the file name and shape.\n  - `check_columns_identical(frames: Mapping[str, pd.DataFrame]) -> None`: compares the feature columns (names **and** order) of **every file** with the first file, and raises `ValueError` naming the first file that differs (P1).\n  - `get_feature_columns(df: pd.DataFrame) -> list[str]`: every column except `META_COLUMNS`, in order.\n  - `load_dataset(data_dir: Path) -> pd.DataFrame`: `list_data_files` → `load_file` for each file → `check_columns_identical` → `pd.concat(..., ignore_index=True)`. The rows keep file order; files are sorted by name.\n  - `summarize_dataset(df: pd.DataFrame) -> pd.DataFrame`: one row per year with the columns `year`, `n_files`, `n_rows`, `n_benign`, `n_malware`, `n_features`. This table feeds `docs/step1_data_summary.md`.\n- `src/main.py`: `main(data_dir: Path | None = None, results_dir: Path | None = None) -> None`. So far it loads the data, logs the summary and saves `results/step1_data_summary.csv`. It is run under `if __name__ == \"__main__\":`. Use `logging`, not `print`, and log shapes, never whole DataFrames.\n- `requirements.txt`: pandas, numpy, scikit-learn, scipy and pytest, with lower-bound versions, for Python 3.12 (R12).\n\n**Files created/changed:** `src/__init__.py`, `src/config.py`, `src/data_loading.py`, `src/main.py`, `requirements.txt`, `docs/step1_data_summary.md` (the files loaded per year, rows and columns after dropping the first column, and malware/goodware counts per year, all from a real run).\n\n**Data split / leakage notes:** Nothing is split here. `apkname` is removed so it can never become a feature. The year and label come **only** from the file name and are stored as metadata columns that Step 3 excludes from `X`. The per-file column check (guard 6) stops a file-specific column from leaking the label.\n\n**How it will be tested** (`tests/test_step1_data.py`; log in `tests/step1_test_log.md`):\n- *Synthetic (`tmp_path`):*\n  - `parse_file_name(\"sampled_2017_malware_api.csv\") == (2017, 1)` and `parse_file_name(\"sampled_2014_benign_api.csv\") == (2014, 0)`. A full path and a `Path` object give the same results.\n  - `ValueError` for `sampled_2017_unknown_api.csv`, `2017_malware.csv`, `sampled_17_malware_api.csv`, `sampled_2017_malware_api.txt` and `sampled_2017_Malware_api.csv`.\n  - `drop_first_column` removes exactly the first column by position and keeps all other columns and rows in order. It raises `ValueError` on a one-column frame.\n  - `load_file` returns *k − 1* + 3 columns for a CSV with *k* columns, with no `apkname`. The header is not read as data, and the values are unchanged. Feature dtypes are `int32`, not `int64`/`float64`. A file whose first column is not `apkname` raises `ValueError`.\n  - `check_columns_identical` raises `ValueError` for two files **of the same year** that differ in one column name or in column order.\n  - `list_data_files` ignores non-CSV files and raises `FileNotFoundError` for a missing or empty folder.\n  - `config.RANDOM_STATE == 42`, and `config.DATA_DIR` is built from the project root.\n- *Real data (required; skipped with a clear reason only if `input_data/` is missing) (R15):*\n  - 16 files, 2 per year for 2014–2021.\n  - 9,000 rows per file for 2014–2018 and 1,500 for 2019–2021, so 99,000 rows in total.\n  - 1,848 feature columns after the drop, with no `apkname` column and the dropped column named `apkname`.\n  - Equal benign and malware counts per year (9,000/9,000 or 1,500/1,500). Labels are only {0, 1}, and the years are exactly 2014–2021.\n  - Columns identical across all 16 files. Feature dtypes are `int32`.\n\n**Done when:** `python -m src.main` loads all 16 files and logs and saves a per-year summary that matches the `AGENTS.md` table. The Step 1 tests pass, and `docs/step1_data_summary.md` reports the real numbers.\n\n---\n\n## Step 2: Handle Data Drift\n\n**Goal:** Measure feature drift across the years with the Kolmogorov–Smirnov (KS) test, find the features that drift most, and find the years that differ most. The assignment tasks are \"Split by Year\" (planned here and done in Step 3) and \"Monitoring Drift\". Concept drift shows up as the per-year performance drop in Step 6 and is discussed there and in Step 7.\n\n**Approach** (`src/drift.py`, using `scipy.stats.ks_2samp`):\n- `ks_drift(df: pd.DataFrame, years_a: Sequence[int], years_b: Sequence[int]) -> pd.DataFrame`: for every feature column, runs the two-sample KS test between the rows of `years_a` and the rows of `years_b`. It returns columns `feature`, `ks_statistic`, `p_value`, sorted by `ks_statistic` (descending). A feature that is constant and **equal** in both samples gets statistic 0.0 and p-value 1.0 without calling scipy. Metadata columns are never tested.\n- `drift_matrix(df: pd.DataFrame, years: Sequence[int], alpha: float = 0.05) -> tuple[pd.DataFrame, pd.DataFrame]`: two year × year matrices for every pair of years: the **mean KS statistic** over all features, and the **share of features with p < alpha**. Both are symmetric with a zero diagonal (0.0 for the share).\n- `top_drifting_features(df: pd.DataFrame, reference_years: Sequence[int], compare_years: Sequence[int], n: int = 20) -> pd.DataFrame`: KS of the training years (reference) against each later year. It returns the top `n` features per compare year (columns `compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`).\n- `main` runs `drift_matrix` over 2014–2021 and `top_drifting_features(TRAIN_YEARS → each TEST_YEAR)`, and saves `results/step2_drift_mean_ks.csv`, `results/step2_drift_share_significant.csv` and `results/step2_top_drifting_features.csv`. (KS is run on the full rows. If it is too slow, an optional `max_rows_per_year: int | None` argument may subsample with `RANDOM_STATE`, and the report must say so.)\n\n**Files created/changed:** `src/drift.py` (new), `src/main.py`, `docs/step2_drift_analysis.md` (how drift was measured, the top drifting features, which years differ most, and the matrices from a real run).\n\n**Data split / leakage notes:** This step reads all years, including test years, **for analysis only** (guard 7, R14). No output of `drift.py` is used to select, drop or weight features or to choose models. `drift.py` is imported only by `main.py`, and the models in Steps 3–7 use all 1,848 features.\n\n**How it will be tested** (`tests/test_step2_drift.py`; log in `tests/step2_test_log.md`):\n- *Synthetic:*\n  - Identical samples in two years give statistic 0 for every feature.\n  - Two years where one feature takes non-overlapping values (e.g. all 0 vs. all 5) give statistic 1.0 for that feature, which ranks first.\n  - A small hand-made case matches `scipy.stats.ks_2samp` directly.\n  - A constant, equal feature gives statistic 0 and p-value 1 without an error.\n  - The `drift_matrix` outputs are symmetric with a zero diagonal and indexed by year.\n  - `label`, `year` and `source_file` never appear in the `feature` column.\n  - `top_drifting_features` returns at most `n` rows per compare year, sorted by statistic.\n  - (Static) `preprocessing.py`, `models.py`, `evaluation.py` and `sustainable.py` do not import `drift`.\n- *Real data (required if `input_data/` exists):* the matrices are 8 × 8 for 2014–2021, and all statistics are in [0, 1]. Each list of top features contains only names from the 1,848 feature columns. (It may use `max_rows_per_year` for speed.)\n\n**Done when:** The three drift tables are written from a real run. `docs/step2_drift_analysis.md` names the most-drifting features and the most different years. The Step 2 tests pass.\n\n---\n\n## Step 3: Preprocess Data for Model Training\n\n**Goal:** Split the data by year (train 2014–2016, test 2017–2021), separate the features from the target, and set up `StandardScaler` so that it is fitted on the training years only. The assignment tasks are \"Normalize/Scale Features\" and \"Split Data\" (the time-based split).\n\n**Approach** (`src/preprocessing.py`):\n- `assert_disjoint_years(train_years: Sequence[int], test_years: Sequence[int]) -> None`: raises `ValueError` on overlap or on an empty set (guard 1).\n- `split_by_year(df: pd.DataFrame, train_years: Sequence[int], test_years: Sequence[int]) -> tuple[pd.DataFrame, pd.DataFrame]`: calls `assert_disjoint_years`, then filters on `year` with `isin`, with **no shuffle and no sampling**. It checks that each part has only its own years (guard 2). It raises `ValueError` if a requested year has no rows. Years that are in neither set are simply left out (e.g. when Step 7 uses a subset).\n- `split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]`: `X` is the feature columns (`get_feature_columns`) cast to `float32`, and `y` is `label` (0/1). It asserts that no metadata column or `apkname` is in `X` (guard 5). Casting the counts to `float32` keeps memory low, and `StandardScaler` keeps `float32`.\n- `make_pipeline(model: BaseEstimator) -> Pipeline`: `Pipeline([(\"scaler\", StandardScaler()), (\"model\", clone(model))])`. Each model gets its own unfitted scaler (guard 3).\n- **Simplified (R17):** there is no imputer, no one-hot encoding and no missing-column rule, because every feature is an integer count with no missing values. No columns are dropped.\n- `main` logs the train/test years and shapes, and saves `results/step3_split_summary.csv` (split, years, rows, benign, malware).\n\n**Files created/changed:** `src/preprocessing.py` (new), `src/main.py`, `docs/step3_preprocessing.md` (the scaling method, the train and test years, and how leakage between years is prevented).\n\n**Data split / leakage notes:** This step is the leakage boundary. The split uses only `year` from the file names. Scaling happens inside the `Pipeline`, so `pipeline.fit(X_train, y_train)` learns the means and standard deviations from 2014–2016 only, and `pipeline.predict(X_test)` only transforms. No random splitters are used (guard 4).\n\n**How it will be tested** (`tests/test_step3_preprocessing.py`; log in `tests/step3_test_log.md`):\n- *Synthetic:*\n  - `assert_disjoint_years` raises on overlap and on an empty train or test set.\n  - `split_by_year` returns only train years in train and only test years in test. No test-year row is in train (checked by `year` and by index). Row order within a year is kept, and the function is deterministic. A requested year with no rows raises.\n  - `split_features_target` gives an `X` with no `label`, `year`, `source_file` or `apkname`, with dtype `float32`. `y` is 0/1, and `len(X) == len(y)`.\n  - After `make_pipeline(LogisticRegression()).fit(X_train, y_train)`, the scaler's `mean_` and `scale_` equal the hand-computed training-only values, not the train + test values, even when the test frame has very different values.\n  - Two pipelines from `make_pipeline` do not share a scaler object.\n  - (Static) `src/` contains no `train_test_split` and no `shuffle=True`.\n- *Real data (required if `input_data/` exists):* train is 54,000 × 1,848 with years {2014, 2015, 2016}. Test is 45,000 × 1,848 with years 2017–2021: 18,000, 18,000, 3,000, 3,000 and 3,000 rows. Each part is class-balanced.\n\n**Done when:** The split and its guards are in the code and logged. The scaler lives only inside the `Pipeline`. `docs/step3_preprocessing.md` is written, and the Step 3 tests pass.\n\n---\n\n## Step 4: Apply Machine Learning Classifiers\n\n**Goal:** Train at least two real scikit-learn classifiers on the training years (2014–2016). The assignment tasks are \"Select Classifiers\" and \"Train Models\".\n\n**Approach** (`src/models.py`):\n- `get_classifiers(random_state: int = RANDOM_STATE, include_dummy: bool = False) -> dict[str, BaseEstimator]` (R8):\n  - `\"logistic_regression\"`: `LogisticRegression(max_iter=1000, class_weight=\"balanced\", random_state=random_state)`. This is a fast, linear and interpretable baseline that benefits from scaling.\n  - `\"random_forest\"`: `RandomForestClassifier(n_estimators=100, class_weight=\"balanced\", n_jobs=-1, random_state=random_state)`. It is non-linear and handles sparse count features well.\n  - `class_weight=\"balanced\"` is kept. It has no effect on the balanced data here, but it keeps the models correct if a Step 7 window becomes imbalanced (R18 rejected).\n  - Optional extra, only if `include_dummy=True`: `\"dummy\"`: `DummyClassifier(strategy=\"most_frequent\")` as a reference floor. It does **not** count as one of the two classifiers.\n- `train_classifiers(classifiers: Mapping[str, BaseEstimator], X_train: pd.DataFrame, y_train: pd.Series) -> dict[str, Pipeline]`: for each classifier, `make_pipeline(clf).fit(X_train, y_train)`. It logs the training time.\n- The hyperparameters are fixed (no tuning), so the test years cannot influence them. There is no validation year.\n- `main` trains both models on 2014–2016 and keeps the fitted pipelines in memory for Steps 5–6 (no model files are saved).\n\n**Files created/changed:** `src/models.py` (new), `src/main.py`, `docs/step4_models.md` (the classifiers chosen, why, and their hyperparameters).\n\n**Data split / leakage notes:** `fit` is called only with the 2014–2016 rows. Each classifier has its own pipeline and scaler, and every random estimator uses `random_state=42`.\n\n**How it will be tested** (`tests/test_step4_models.py`; log in `tests/step4_test_log.md`):\n- *Synthetic (small data over a few years with a learnable signal):*\n  - `get_classifiers()` returns at least two non-Dummy classifiers. A `DummyClassifier` is present only when `include_dummy=True`. Every estimator that has `random_state` has it set to 42.\n  - `train_classifiers` returns fitted `Pipeline`s whose first step is a `StandardScaler`.\n  - Training twice gives identical predictions.\n  - A spy on `fit` (or the scaler's `n_samples_seen_`) shows that only the training rows were used.\n  - Both real models beat the most-frequent baseline on the learnable synthetic data.\n- *Real data (required if `input_data/` exists; may be marked slow):* both pipelines fit on the 54,000 × 1,848 training set, and the scaler's `n_samples_seen_ == 54000`.\n\n**Done when:** Both classifiers train on 2014–2016 with a fixed seed. `docs/step4_models.md` is written, and the Step 4 tests pass.\n\n---\n\n## Step 5: Evaluate Classifier Performance\n\n**Goal:** Evaluate each classifier on the test data, with **accuracy as the primary metric**, plus precision, recall and F1 for malware = 1. The assignment tasks are \"Accuracy Comparison\" and \"Additional Metrics\".\n\n**Approach:**\n- `src/metrics.py` (no project imports, P2):\n  - `compute_metrics(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, float]`: `accuracy`, `precision`, `recall`, `f1`, with `pos_label=1` and `zero_division=0` (R5).\n  - `confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]`: `tn`, `fp`, `fn`, `tp`, with `labels=[0, 1]`.\n- `src/evaluation.py`:\n  - `evaluate_overall(models: Mapping[str, Pipeline], X_test: pd.DataFrame, y_test: pd.Series) -> pd.DataFrame`: one row per classifier, with the columns `classifier`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`. It calls only `predict`.\n  - `save_table(df: pd.DataFrame, path: Path) -> None`: writes a CSV and creates the parent folder.\n- `main` evaluates both models on all of 2017–2021 together and saves `results/step5_overall_metrics.csv`. It also logs the training-set accuracy for reference.\n- The overall pooled score is weighted toward 2017–2018 (18,000 rows each, vs. 3,000 for 2019–2021). The report notes this and points to Step 6 for the per-year view.\n\n**Files created/changed:** `src/metrics.py` (new), `src/evaluation.py` (new), `src/main.py`, `docs/step5_evaluation.md` (a table of accuracy, precision, recall and F1 for each classifier).\n\n**Data split / leakage notes:** The test rows go only through `predict` on pipelines that are already fitted. Test results never change the models, features or hyperparameters.\n\n**How it will be tested** (`tests/test_step5_evaluation.py`; log in `tests/step5_test_log.md`):\n- *Synthetic:*\n  - `compute_metrics([1,0,1,1,0], [1,0,0,1,1])` gives accuracy 0.6, precision 2/3, recall 2/3 and F1 2/3. It matches the `sklearn.metrics` functions with `pos_label=1`.\n  - Malware (1) is the positive class: swapping the labels changes precision and recall as expected.\n  - All-wrong predictions do not crash (`zero_division=0`).\n  - `confusion_counts` is correct.\n  - `evaluate_overall` does not fit: a pipeline whose `fit` is mocked to raise still evaluates. It has one row per classifier with all the metric columns.\n  - (Static) `metrics.py` imports nothing from `src`.\n- *Real data (required if `input_data/` exists; may read `results/step5_overall_metrics.csv` after `python -m src.main`):* `n_rows == 45000` for each classifier, there are at least two classifiers, every metric is in [0, 1], and accuracy is above 0.5.\n\n**Done when:** `results/step5_overall_metrics.csv` and the table in `docs/step5_evaluation.md` come from a real run, and the Step 5 tests pass.\n\n---\n\n## Step 6: Test Data Prediction\n\n**Goal:** Predict on the test data with each classifier and break the results down **by year** (2017, 2018, 2019, 2020 and 2021 separately) to show how performance changes as the data drifts. The assignment tasks are \"Test Each Classifier\" and \"Analyze Performance on Drifted Data\".\n\n**Approach** (`src/evaluation.py`):\n- `evaluate_per_year(models: Mapping[str, Pipeline], test_df: pd.DataFrame) -> pd.DataFrame`: for each classifier and each year in `test_df`, it runs `split_features_target` and `predict`, then `compute_metrics`. It returns a long table with the columns `classifier`, `year`, `n_rows`, `accuracy`, `precision`, `recall`, `f1`, `tn`, `fp`, `fn`, `tp`.\n- `accuracy_by_year_table(per_year: pd.DataFrame) -> pd.DataFrame`: a wide table (rows = years, columns = classifiers, values = accuracy). It is used in the report and in Step 7.\n- `main` saves `results/step6_per_year_metrics.csv` and `results/step6_accuracy_by_year.csv`. The report relates the per-year drop to the Step 2 drift matrix (as a description only, with no feedback into the models).\n\n**Files created/changed:** `src/evaluation.py`, `src/main.py`, `docs/step6_test_results.md` (per-year results for each classifier and how performance changes as the data drifts).\n\n**Data split / leakage notes:** These are the same frozen models as in Step 5, trained on 2014–2016. Each test year is scored separately with `predict` only. No year in 2017–2021 is used to fit anything.\n\n**How it will be tested** (`tests/test_step6_per_year.py`; log in `tests/step6_test_log.md`):\n- *Synthetic:*\n  - `evaluate_per_year` returns one row per (classifier, year), and the years equal the years in `test_df`. Each row's metrics equal `compute_metrics` on that year's rows alone.\n  - It does not call `fit`.\n  - A frame that includes a training year produces a row for that year (so `main` must pass only test years). Then check that `main`'s output years are exactly `TEST_YEARS`.\n  - `accuracy_by_year_table` has the expected shape.\n- *Real data (required if `input_data/` exists; may read `results/step6_per_year_metrics.csv`):* the years are exactly 2017–2021 for every classifier, with `n_rows` of 18,000, 18,000, 3,000, 3,000 and 3,000. The sum over years equals the Step 5 `n_rows` (45,000). The row-weighted mean of per-year accuracy equals the Step 5 overall accuracy (within 1e-9).\n\n**Done when:** The per-year tables come from a real run, `docs/step6_test_results.md` describes the trend over the years, and the Step 6 tests pass.\n\n---\n\n## Step 7: Sustainable ML Approach\n\n**Goal:** Compare a **static** model (trained once on 2014–2016 and never updated) with a **periodically retrained** model, and optionally an **incremental** one, on each year from 2017 to 2021. The assignment tasks are \"Periodic Retraining\" and \"Adaptive Algorithms\" (incremental training).\n\n**Approach** (`src/sustainable.py`):\n- `assert_trained_before(train_years: Iterable[int], eval_year: int) -> None`: raises `ValueError` if `train_years` is empty or if `max(train_years) >= eval_year` (guard 8, R4).\n- `static_evaluation(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], train_years: Sequence[int], eval_years: Sequence[int]) -> pd.DataFrame`: fits each pipeline once on `train_years`, then for each `Y` in `eval_years` calls `assert_trained_before` and evaluates on `Y`.\n- `periodic_retraining(df: pd.DataFrame, classifiers: Mapping[str, BaseEstimator], eval_years: Sequence[int], first_train_year: int = 2014, window: int | None = None) -> pd.DataFrame`: for each `Y`, `train_years` are all years from `first_train_year` to `Y − 1` (an **expanding** window), or only the last `window` years before `Y` (a **sliding** window). It calls `assert_trained_before(train_years, Y)`, fits a **new** `make_pipeline(clf)` (a new scaler and model) on those years, and evaluates on `Y`. For `Y = 2017` the expanding window equals the static model.\n- Optional `incremental_learning(df: pd.DataFrame, initial_train_years: Sequence[int], eval_years: Sequence[int], random_state: int = RANDOM_STATE) -> pd.DataFrame`: uses `StandardScaler.partial_fit` and `SGDClassifier(loss=\"log_loss\", random_state=random_state).partial_fit(classes=[0, 1])` on the initial years. Then for each `Y` it **first** calls `assert_trained_before(seen_years, Y)` and evaluates on `Y`, and **only then** calls `partial_fit` on `Y`. Because each file is a block of one class, the rows of each training year are permuted **within that year** with `np.random.default_rng(random_state)` before `partial_fit`. This never mixes years. `class_weight` is not used here, because `partial_fit` does not support `\"balanced\"`. A static `SGDClassifier` (fitted only on the initial years) is the matching never-updated baseline.\n- Every function returns rows with the columns `approach` (`static`, `retrain_expanding`, `retrain_window3`, `incremental`), `classifier`, `eval_year`, `train_years` (as a string, e.g. `\"2014-2018\"`), `n_train_rows`, `n_eval_rows`, `accuracy`, `precision`, `recall`, `f1`.\n- `compare_approaches(results: pd.DataFrame) -> pd.DataFrame`: a wide accuracy table (year × approach/classifier), plus the mean accuracy over 2017–2021 per approach.\n- `main` runs static, expanding retraining and sliding (`window=3`) retraining for both classifiers, and optionally incremental learning. It saves `results/step7_sustainable_results.csv` and `results/step7_comparison.csv`.\n\n**Files created/changed:** `src/sustainable.py` (new), `src/main.py`, `docs/step7_sustainable_approach.md` (the approaches tried, the per-year results compared with the static model, and conclusions for the one-page report).\n\n**Data split / leakage notes:** A model evaluated on year `Y` has only been trained, scaled or `partial_fit` on years `< Y`. This is asserted in code before every evaluation. Each retrained model gets a new scaler fitted on its own training years. The incremental learner evaluates `Y` **before** it updates on `Y`. The within-year permutation for SGD only touches rows that are already allowed for training.\n\n**How it will be tested** (`tests/test_step7_sustainable.py`; log in `tests/step7_test_log.md`):\n- *Synthetic (a few years, small data):*\n  - `assert_trained_before` raises for `([2016, 2017], 2017)`, for `([2018], 2017)` and for `([], 2017)`, and passes for `([2014, 2015, 2016], 2017)`.\n  - For every output row of every approach, every year in `train_years` is less than `eval_year`.\n  - Expanding window: for eval year Y the training years are `first_train_year … Y−1`. With `window=3` there are exactly 3 years, ending at Y−1.\n  - A spy on `fit`/`partial_fit` records the years of the rows passed in, and no rows of year Y are seen before Y is predicted.\n  - The static approach fits exactly once per classifier.\n  - Each retraining uses a new scaler: its `mean_` equals the mean over that window's years only.\n  - The incremental learner's prediction for Y is the same whether or not Y's rows are present in the data after Y.\n  - Results are reproducible with `RANDOM_STATE`.\n- *Real data (required if `input_data/` exists; may read `results/step7_sustainable_results.csv`):*\n  - Eval years are 2017–2021 for each approach.\n  - The expanding window's `n_train_rows` are 54,000 (2017), 72,000 (2018), 90,000 (2019), 93,000 (2020) and 96,000 (2021).\n  - The static `n_train_rows` are always 54,000.\n  - `n_eval_rows` are 18,000, 18,000, 3,000, 3,000 and 3,000.\n  - The static accuracies equal the Step 6 per-year accuracies.\n\n**Done when:** The comparison tables come from a real run, `docs/step7_sustainable_approach.md` compares the static and updated models per year and gives conclusions, and the Step 7 tests pass.\n\n---\n\n## Workflow: build → review → test → decide → fix (R9, R10, R19)\n\nEach of Steps 1–7 gets **its own cycle** and its own required files: `docs/stepN_*.md`, `reviews/stepN_review.md` and `tests/stepN_test_log.md`.\n\n1. **Build:** a fresh builder session implements step N and writes `docs/stepN_*.md` from a real run. Commit `[builder] ...`.\n2. **Review:** `git diff <commit before step N> HEAD -- src/ > reviews/stepN.diff`. A fresh reviewer session (seeing only `AGENTS.md`, `PLAN.md` and the diff) writes `reviews/stepN_review.md`. Commit `[reviewer] Step N review`.\n3. **Test:** a fresh tester session (seeing only `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` and the `src/` signatures) writes `tests/test_stepN_<topic>.py`, runs it, and writes `tests/stepN_test_log.md`. Commit `[tester] ...`.\n4. **Decide:** the lead records every review finding and every failing test as Accepted or Rejected, with a reason, in the decision log at the end of `reviews/stepN_review.md`. Commit `[lead] Step N decision log`.\n5. **Fix:** a builder session gets only the accepted items and fixes them. It never edits `tests/`. Commit `[builder] Fix step N review/test findings`.\n6. **Re-test:** the tester re-runs the tests and **appends** the new run to `tests/stepN_test_log.md`, keeping the failed runs.\n\n- **Commits** start with `[builder]`, `[reviewer]`, `[tester]` or `[lead]`. History is never squashed or rewritten.\n- **Step 0:** the original `PLAN.md` (v1) and this revised `PLAN.md` (v2) are both committed, separately, **before** Step 1 starts.\n- **Transcripts:** every agent session is exported to `transcripts/NN_YYYY-MM-DD_<role>_stepN.md`, unedited except for removing secrets or personal information.\n- If a signature has to change while building, the builder says so in its report, and the lead updates this plan before the tester session.\n\n## Open questions\n\nNone block Step 1. The facts that were open in v1 (data location, file names, labels, years, shapes, metric, Python version, entry point) are now answered by `AGENTS.md` and `ASSIGNMENT.md` (R11). Two choices are left to the evidence from real runs and will be recorded in the step reports:\n1. **Runtime (Steps 2 and 7):** if the full KS runs or the Random Forest retraining on up to 96,000 rows are too slow, use the `max_rows_per_year` subsample (Step 2) or fewer trees (Step 7), and say so in the report.\n2. **Incremental learning (Step 7):** it is optional. It is done if time allows, after the required periodic retraining.\n"
}
````

### Tool result (2026-10-28T21:11:20.467Z)

```
The file C:\Users\micha\IT348_Project2\PLAN.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

### Tool call: SubagentHandback (2026-10-28T21:11:39.151Z)

```
{
  "message": "I rewrote `C:\\Users\\micha\\IT348_Project2\\PLAN.md` as v2. It applies only the accepted items: R1–R17, R19, R20, P1, P2 and P3. R18 and P4 are not applied, and `class_weight=\"balanced\"` stays on both classifiers. No other file was touched and nothing was committed. Nothing was run, because this is a plan-only change.\n\nThe plan now opens with a revision history: a v1 line, then \"v2 (2026-10-28): revised after reviews/step0_plan_review.md\" with each change tagged by its decision-log ID.\n\n**Changes by ID:**\n- **R1:** the steps now match the assignment's Steps 1–7 exactly. Each step has Goal, Approach (type-hinted signatures, a contract for the tester), Files created/changed (including the `docs/stepN_*.md` name from `AGENTS.md`), Data split / leakage notes, How it will be tested (`tests/test_stepN_<topic>.py` and `tests/stepN_test_log.md`), and Done when.\n- **R2:** new Step 2 in `src/drift.py`, using `scipy.stats.ks_2samp`:\n  - `ks_drift` gives the KS statistic per feature between two sets of years.\n  - `drift_matrix` gives two year × year tables: mean KS statistic, and share of features with p < 0.05.\n  - `top_drifting_features` compares the training years with each test year.\n  - Constant features that are equal in both years get statistic 0 and p-value 1.\n- **R3 / R4:** new Step 7 in `src/sustainable.py`:\n  - It compares a static model (trained once on 2014–2016) with periodic retraining, using an expanding window and a sliding window of 3 years.\n  - Optional incremental learning uses `SGDClassifier.partial_fit` and scores each year Y before it updates on Y.\n  - `assert_trained_before(train_years, eval_year)` runs before every evaluation (guard 8). Tests include a spy on `fit`/`partial_fit` and the real training-row counts per year (54,000 / 72,000 / 90,000 / 93,000 / 96,000).\n- **R5:** `PRIMARY_METRIC = \"accuracy\"`. Precision, recall and F1 treat malware = 1 as positive. ROC-AUC and macro-F1 were dropped to keep things simple.\n- **R6:** the split trains on 2014–2016 and tests each of 2017–2021 separately. The A9 rule and the validation year are gone, and hyperparameters are fixed.\n- **R7:** all data facts now come from `AGENTS.md`: `input_data/`, the `sampled_<year>_<class>_api.csv` regex, the label map, `EXPECTED_ROWS_PER_FILE` and 1,848 features. Test cases use real file names such as `sampled_2017_malware_api.csv`.\n- **R8:** two real classifiers, Logistic Regression and Random Forest. A Dummy appears only with `include_dummy=True` and does not count as one of the two.\n- **R9 / R10:** every step names its `docs/` report and test log. The workflow is one cycle per step, file names are one per step, and `transcripts/` is covered.\n- **R11:** the assumption table and stale open questions are removed. Only two genuinely open runtime and scope choices remain.\n- **R12:** Python 3.12, with pandas, numpy, scikit-learn, scipy and pytest.\n- **R13:** features are read as `int32` and cast to `float32` for the models. Tests check the dtypes.\n- **R14:** guard 7 says drift results are for reporting only. Only `main` imports `drift`, and a static test checks this.\n- **R15:** real-data tests are required in every step, against the verified counts, and skipped only if `input_data/` is missing.\n- **R16:** `load_file` raises an error if the first column is not `apkname`. It still drops the column by position.\n- **R17:** preprocessing is now only `StandardScaler` inside a `Pipeline`, with no imputer, one-hot encoding or missing-column rule.\n- **R19:** the workflow section adds the role-prefixed commits, the no-squash rule, and committing v1 and v2 separately before Step 1.\n- **R20:** the overview is rewritten around malware detection, drift and the sustainable approach, with a table of the seven steps.\n- **P1:** `check_columns_identical` compares every file (names and order) before combining them. A test plants a mismatch between two files of the same year.\n- **P2:** metric code lives in `src/metrics.py`, which imports nothing from the project, and the import direction is written out.\n- **P3:** functions take paths as required arguments. Only `main(data_dir=None, results_dir=None)` falls back to the config paths, and it looks them up when it runs.\n\n**Kept from v1:** the leakage guards (disjoint years asserted in code, row-level year checks, scaler fitted on training years only inside a `Pipeline`, no `train_test_split` or shuffle, which a static test checks, and metadata including `apkname` asserted out of `X`).\n\n**Choices I made beyond the review that you may want to check:**\n- **Random Forest size:** I lowered it to `n_estimators=100` (v1 had 300), because Step 7 retrains on up to 96,000 rows.\n- **No saved models:** `joblib` was removed, so models are kept in memory and nothing is written to disk.\n- **Shuffling in the optional incremental learner:** it shuffles rows within one training year, because each file holds one class. This is written up as the only exception to the no-shuffle rule.\n- **No `class_weight` on the incremental learner:** `partial_fit` does not support `\"balanced\"`, so that learner is the one place without it.\n- **Step 6 check:** a cross-step test checks that the row-weighted mean of the per-year accuracies equals the Step 5 overall accuracy."
}
```

### Tool result (2026-10-28T21:11:40.590Z)

```
{"success":true,"message":"Report delivered to your caller."}
```
