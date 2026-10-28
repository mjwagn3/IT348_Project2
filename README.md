# IT348 Project 2

Project context (dataset, goal, label encoding, conventions, how to run): see [`AGENTS.md`](AGENTS.md). The project steps are in [`PLAN.md`](PLAN.md).

## Agent roles

This project uses three separate agents. Each one runs as its own Claude Code subagent session with a **fresh context**. A subagent starts empty, gets only its definition file plus the task prompt, and is never a fork of another conversation. The reviewer and tester never see the builder's conversation. All three agents read `AGENTS.md`.

| Role     | Tool        | Model                               | Definition                   | Sees                                                        | Writes                                   |
|----------|-------------|-------------------------------------|------------------------------|-------------------------------------------------------------|------------------------------------------|
| Builder  | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) | `.claude/agents/builder.md`  | Whole repo                                                  | All project code (`src/`, etc.)          |
| Reviewer | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) | `.claude/agents/reviewer.md` | `AGENTS.md`, `PLAN.md`, `reviews/stepN.diff` only (Read/Write tools only) | `reviews/stepN_review.md`                |
| Tester   | Claude Code | Claude Opus 5.5 (`claude-opus-5-5`) | `.claude/agents/tester.md`   | `ASSIGNMENT.md`, `AGENTS.md`, `PLAN.md` (+ `src/` signatures only) | `tests/`, `tests/output/stepN_*.txt`     |

## Workflow: build → review → test → decide → fix (for each of Steps 1–7)

Small steps may be grouped into one cycle.

1. **Build:** Start a fresh `builder` session to do step N. Commit the result.
2. **Review:** Run `git diff <commit before step N> HEAD > reviews/stepN.diff`. Then start a fresh `reviewer` session for step N. It writes `reviews/stepN_review.md`.
3. **Test:** Start a fresh `tester` session for step N. It writes the tests, runs them and saves `tests/output/stepN_test_output.txt`.
4. **Decide:** For **every** review comment and **every** failed test, the project lead fills in the **Decision log** at the end of `reviews/stepN_review.md`: accepted or rejected, and why. Reviewers can be wrong, so each comment is checked against the code and `AGENTS.md` before it is accepted.
   ```markdown
   | ID | Source | Decision | Reason |
   |----|--------|----------|--------|
   | R1 | Review | Accepted | Scaler was fit on all years, which leaks test data. |
   | R2 | Review | Rejected | Reviewer assumed column 0 is a feature; AGENTS.md says it is an ID. |
   | T3 | Test: test_rows_2021 | Accepted | Row count wrong because the header was read as data. |
   ```
5. **Fix:** Send only the **accepted** comments and failing tests to a `builder` session to fix. Commit.
6. **Re-test:** Re-run the tests and save the output to `tests/output/stepN_rerun_test_output.txt`. Repeat steps 5–6 until they pass, or until any remaining failures are recorded as rejected in the decision log.

### Hand-written code
The builder writes and edits all project code. Any code written or edited by hand is noted in the process reflection.

## How to run
```bash
pip install -r requirements.txt
python -m src.main
python -m pytest tests/ -v
```
