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
