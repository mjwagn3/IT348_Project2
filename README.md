# IT348 Project 2: Malware Classification Under Data Drift

This project classifies Android apps as malware or goodware from 1,848 API-call counts, measures data drift across 2014–2021 with the Kolmogorov–Smirnov test, and compares a never-updated model with sustainable alternatives. A Random Forest trained on 2014–2016 drops from 0.958 accuracy (2017) to about 0.57 (2019–2021). Retraining it every year on a sliding 3-year window brings 2020–2021 back to about 0.93–0.94 (mean 0.871 vs. 0.723 for the static model). It was built with agentic AI coding using separate builder, reviewer and tester agents.

- Project context: [`AGENTS.md`](AGENTS.md) (dataset, goal, label encoding, conventions); `CLAUDE.md` imports it.
- Assignment: [`ASSIGNMENT.md`](ASSIGNMENT.md) · Plan: [`PLAN.md`](PLAN.md) · Harness: [`HARNESS.md`](HARNESS.md)
- One-page report: [`REPORT.md`](REPORT.md) · Process reflection: [`REFLECTION.md`](REFLECTION.md)

## Agents used

| Role | Tool | Model |
| --- | --- | --- |
| Builder | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) |
| Reviewer | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) |
| Tester | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) |

**How the agents were run.** Every builder, reviewer and tester session is its own Claude Code subagent with a **fresh, empty context**, launched by my lead Claude Code session. A subagent never inherits another conversation, so the reviewer and tester never saw the builder's conversation.
- **Steps 0–2** used the role files in `.claude/agents/`.
- **Steps 3–7** used the course harness. `python harness.py session <role> <step>` wrote each role prompt, the reviewer's diff (`.harness/diffs/`) and the transcript name, and the prompt was given to the subagent word for word, plus short student notes.
- **Transcripts:** each transcript was exported from the subagent's log to Markdown and saved with `python harness.py save --file`. Raw `.jsonl` logs are not committed, because subagents share the lead session's id.
- **Lead session:** my own lead sessions are exported in [`lead_session/`](lead_session/) as a complete record of how I directed the agents. They contain every prompt, my decisions and the verification runs. They are kept out of `transcripts/` so that no role transcript contains another role's prompt.

## Workflow

Each of Steps 1–7 had at least one full cycle: build → review → test → decide → fix → re-test.
- **Decision logs:** I decided on every review comment and failed test (Accepted/Rejected with a reason and the fix commit) in the decision log at the end of `reviews/stepN_review.md` and in the "Failures and decisions" table of `tests/stepN_test_log.md`.
- **Plan:** Step 0 has the original plan (`0358b4c`), its review (`fa1a958`) and the revised plan (`497db0f`).

**History notes** (git history is never rewritten):
- **Commit tags:** the harness arrived after Step 2. Commits before `harness-start` (`1f2dec5`) use `[lead]`, which means the same as the harness tag `[student]`; later commits use `[student]`.
- **What the checker sees:** the checker only looks at commits after `harness-start`. So it cannot see that the plan was written, reviewed and revised before the first code commit (`998e69b`), although the history shows it.
- **Transcript renames:** nine early transcripts were renamed to the `NN_YYYY-MM-DD_role_stepN.md` pattern (`896a2c6`). Their old suffixes (`_prelim_*`, `_revise`, `_fix`, `_rerun`) marked preliminary reviews, fix sessions and re-runs.
- **Reformatted reviews and logs:** the Step 0–2 reviews and test logs were reformatted to the harness template with the wording unchanged (`105a960`).
- **Large commits:** a few commits are over 400 lines because a whole test file or the Step 7 module was written in one session task.

## How to run

1. Install packages: `pip install -r requirements.txt` (Python 3.12).
2. Put the dataset files in `input_data/` (unzip `input_data.zip` in the project root; the 16 CSVs are not committed).
3. Run the whole project: `python -m src.main`. This runs Steps 1–7 in about 6 minutes and writes every table and figure to `results/`. Use `python -m src.main --skip-drift` to skip the ~2-minute Step 2 drift analysis.
4. Run all tests: `python harness.py test all` (or `python -m pytest tests/ -q`). Logged per-step runs: `python harness.py test N`.

## Results

All tables and figures are committed in `results/`; each step's report is in `docs/`.

| Step | Report | Key outputs |
| --- | --- | --- |
| 2 Drift | [`docs/step2_drift_analysis.md`](docs/step2_drift_analysis.md) | `step2_drift_mean_ks.png`, `step2_top_drifting_features.csv` |
| 5 Overall evaluation | [`docs/step5_evaluation.md`](docs/step5_evaluation.md) | `step5_overall_metrics.csv` |
| 6 Per-year results | [`docs/step6_test_results.md`](docs/step6_test_results.md) | `step6_per_year_metrics.csv`, `step6_accuracy_by_year.png` |
| 7 Sustainable approach | [`docs/step7_sustainable_approach.md`](docs/step7_sustainable_approach.md) | `step7_comparison.csv`, `step7_accuracy_by_year.png` |

Pooled 2017–2021 test set (45,000 apps, malware = positive class):

| Classifier | Accuracy | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| Logistic Regression | 0.8366 | 0.8138 | 0.8728 | 0.8423 |
| Random Forest | 0.8746 | 0.8372 | 0.9300 | 0.8812 |

Accuracy per test year, static (trained on 2014–2016) vs. retrained yearly on a 3-year window:

| Year | Static LR | Static RF | 3-year window LR | 3-year window RF |
| --- | --- | --- | --- | --- |
| 2017 | 0.901 | 0.958 | 0.901 | 0.958 |
| 2018 | 0.919 | 0.943 | 0.956 | 0.962 |
| 2019 | 0.556 | 0.583 | 0.571 | 0.564 |
| 2020 | 0.534 | 0.562 | 0.905 | 0.942 |
| 2021 | 0.537 | 0.570 | 0.917 | 0.931 |

The static models collapse in 2019, when they label over 90% of apps as malware. Yearly retraining recovers 2020–2021, but no approach can fix the first year after the shift. See [`REPORT.md`](REPORT.md) for the recommendation.

## Hand-written code

None in `src/` or `tests/`: the builder agent wrote all project code and the tester agent wrote all tests. The scripts in `verification/` are independent checks written in my lead Claude Code session, not project code. See `REFLECTION.md`, question 6.
