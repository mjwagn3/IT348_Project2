# Process Reflection (1-2 pages)

Written by the student. Claude (my lead Claude Code session) drafted it from the git history, reviews and transcripts, and I reviewed and edited it. Every answer cites the transcript or commit it refers to.

## 1. What did the reviewer or tester catch that the builder missed? (at least two cases)

- **The plan had the wrong steps (Step 0 reviewer).** The first PLAN.md (`0358b4c`, transcript `01_2026-10-28_builder_step0.md`) followed a generic ML outline. It had no drift analysis, no sustainable approach and F1 as the main metric. The reviewer (`fa1a958`, transcript `04_2026-10-28_reviewer_step0.md`) flagged this in comments 1-3 and 5. I accepted them, and the builder rewrote the plan around the assignment's Steps 1-7 (`497db0f`, transcript `05_2026-10-28_builder_step0.md`).
- **Drift was compared on unequal sample sizes (Step 2 reviewer, comment 1).** The builder compared 18,000-row years with 3,000-row years, so the "share of significant features" mostly measured sample size, not drift (transcript `12_2026-10-28_reviewer_step2.md`). Fix `1f5e61a`: every year is subsampled to 3,000 rows, and the KS statistic became the main measure.
- **A missing input check (Step 2 tester).** After the fixes, the tester's re-run (`2accf94`, transcript `15_2026-10-28_tester_step2.md`) found that `ks_drift` still accepted duplicate years, although the accepted review comment 4 said all drift functions must reject them. I accepted the two failing tests, and the builder fixed it in `5f31af5` (transcript `16_2026-10-28_builder_step2.md`).
- **A leakage check that could never fail (Step 4 reviewer, comment 2).** `main` checked the train/test overlap by comparing two config constants instead of the actual data (transcript `24_2026-11-01_reviewer_step4.md`). Fix `62cf5c7` checks the `year` column of the real train and test frames. The Step 6 reviewer found the same pattern again (comment 1, fixed in `a89bd29`).

## 2. One review comment you rejected, and why

Step 0 comment 18 (`reviews/step0_plan_review.md`): the reviewer said `class_weight="balanced"` is pointless because every year has equal benign and malware counts. I rejected it because it is harmless on balanced data, and it keeps the models correct if a Step 7 retraining window ever becomes imbalanced. The Step 4 reviewer later confirmed this reasoning independently (transcript `24_2026-11-01_reviewer_step4.md`: "it will matter if a Step 7 training window is imbalanced"). I also rejected pure style comments (blank lines, line length) in Steps 3, 4, 5 and 7, and Step 7 comments 6-7 (efficiency changes that would couple the code), all with reasons in the decision logs (e.g. `c2c985b`).

## 3. A prompt that did not work, and how you rewrote it

My first builder prompt (transcript `01_2026-10-28_builder_step0.md`) gave the builder a generic step list: "Use this step breakdown unless CLAUDE.md says otherwise: 1. Project setup and data loading ... 5. Preprocessing (imputation, scaling, encoding) ... 7. Evaluation". It did not tell it to read ASSIGNMENT.md. The builder followed my list, so the plan missed the drift step, the sustainable step and the per-year analysis (review `fa1a958`). I rewrote the prompt (transcript `05_2026-10-28_builder_step0.md`): read ASSIGNMENT.md and AGENTS.md first, "use exactly the assignment's Steps 1-7", apply only the accepted review items, and state the split and the primary metric explicitly. For Steps 3-7, I used the harness's role prompts word for word (e.g. transcript `19_2026-11-01_builder_step3.md`), adding only short student notes.

## 4. One other decision where you overrode an agent, and why

In Step 7, comment 3 (transcript `36_2026-11-01_reviewer_step7.md`) said the incremental learner's scaler shifts every year, so old weights are applied to differently scaled inputs. Claude, my lead session, recommended only documenting this. I overrode it and asked for a code change (`c2c985b`): freeze the scaler after 2014-2016. I wanted to test whether this explained the unstable 2021 result (0.725). The fix (`6f7f802`, transcript `38_2026-11-01_builder_step7.md`) showed that it did not (2021: 0.729; mean 0.808 → 0.812). The drop comes from the update on the small 2020 year, which is now a finding in the report. I also overrode Claude on Step 6 comment 2 (`9c362e8`): I required that training years come *before* test years, not just that they don't overlap (fix `c9269b4`). Earlier, the Step 1 builder claimed Windows was blocking scipy. My lead session re-checked it, found scipy worked, and the drift step used it (`1c8063a`).

## 5. How you verified the agents' results (at least two results)

Most checks were run by my lead Claude session at my direction. They are all visible in `lead_session/`.
1. **Data facts:** before Step 1, the lead session loaded every CSV with pandas and found 9,000 rows per file for 2014-2018, not the 1,500 the assignment says (`lead_session/01_2026-10-28_lead_session.md`). The real counts went into AGENTS.md, and the tests use them.
2. **Re-ran the code and tests** after each step: for example, `python -m pytest tests/ -q` for Step 1 (recorded in `reviews/step1_review.md`), and the harness's logged re-runs for every step (`python harness.py test N`).
3. **Recomputed a KS statistic** for Step 2 with a standalone scipy script (`f5de69b`).
4. **Independent scripts with no project code** (`verification/`, `085f75f`):
   - 755 all-zero training features (Step 3).
   - Pooled Logistic Regression accuracy 0.8366 and F1 0.8423 (Step 5).
   - All five per-year LR accuracies (Step 6).
   - Expanding-window LR on 2020: 0.8967 with 93,000 training rows (Step 7).

   All four matched the builder exactly.
5. **My own re-run:** on 2026-11-01 I personally ran `python verification/check_step5_lr_accuracy.py` in my terminal. It retrains Logistic Regression on 2014-2016 without any project code and printed `accuracy=0.8366 f1=0.8423 n=45000`, exactly the builder's Step 5 result in `docs/step5_evaluation.md` (recorded at the end of `lead_session/02_2026-11-01_lead_session.md`).

## 6. Parts you wrote or edited by hand

No project code in `src/` or `tests/` was written or edited by hand. The builder wrote all code, and the tester wrote all tests. Outside the project code, my lead Claude session:
- wrote the verification scripts in `verification/`;
- wrote the decision logs from my decisions;
- reformatted the Step 0-2 reviews and test logs to the harness template (`105a960`, wording unchanged);
- renamed nine early transcripts (`896a2c6`);
- drafted REPORT.md, this reflection and README.md, which I reviewed.

The harness files (`harness/`, `hooks/`, `roles/`, `templates/`) were copied from the course harness unchanged (`1f2dec5`).
