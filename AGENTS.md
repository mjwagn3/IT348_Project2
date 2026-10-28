# IT348 Project 2: Project Context

All three agents (builder, reviewer and tester) read this file first. It is the shared source of truth about the project.

> **TODO:** Fill in the sections marked TODO before coding starts.

## Project goal
TODO: what the model should predict, and the deliverable (e.g. a trained classifier plus an evaluation report).

## Dataset
- Location: `data/` (TODO: confirm the path, and whether the data is committed or gitignored)
- TODO: the source, the file format (e.g. CSV) and what one row represents.
- **The first column is an index/ID and must be dropped** before any modeling.
- Data is split by **year**. TODO: list the years, and the expected number of rows and columns per year.

| Year | File(s) | Expected rows | Expected columns (after dropping the first column) |
|------|---------|---------------|----------------------------------------------------|
| TODO | TODO    | TODO          | TODO                                               |

## Labels in file names
TODO: describe the naming pattern and how the label is extracted from it. For example, `<year>_<label>.csv`, giving year = `2019` and label = `bankrupt`. Include the regex or parsing rule and every valid label value.

## Train/test split (no leakage between years)
- TODO: which years are used for training, validation and testing.
- No test-year data may be used in training, feature selection, imputation, scaling or encoding. Fit every preprocessing step on the training years only, then apply it to the other years.
- Metrics: TODO (e.g. accuracy, F1, ROC-AUC), always reported on the held-out test year(s).

## Folder layout
```
IT348_Project2/
├── AGENTS.md            # this file (shared project context)
├── CLAUDE.md            # pointer: imports AGENTS.md for Claude Code
├── PLAN.md              # Steps 1–7 of the project
├── ASSIGNMENT.md        # the assignment text (given to the tester)
├── README.md            # agent roles, workflow and how to run
├── data/                # raw data (TODO)
├── src/                 # project code (written only by the builder)
├── tests/               # tests (written only by the tester)
│   └── output/          # saved test runs: stepN_test_output.txt
├── reviews/             # stepN.diff, stepN_review.md (with decision log)
└── .claude/agents/      # builder.md, reviewer.md, tester.md
```

## Coding conventions
- Python 3 (TODO: version). Dependencies go in `requirements.txt`.
- Follow PEP 8 and use `snake_case`. Put type hints and a one-line docstring on public functions.
- Keep the code in small functions inside modules under `src/`, not in one large script.
- Never hard-code absolute paths. Build paths relative to the project root.
- Set a fixed random seed (`RANDOM_STATE = 42`) wherever randomness is involved.
- Do not print huge DataFrames. Log shapes and summaries instead.

## How to run
```bash
pip install -r requirements.txt
python -m src.main          # TODO: confirm the entry point
python -m pytest tests/ -v  # run the tests
```
