# Agent trial analysis

Run each task with an LLM/coding agent several times (5-10 trials per task is a sensible minimum), save each submission, grade it with the task's `grade.py`, and record one row per trial in `trials.csv` (copy `trials_template.csv`). Then:

```bash
python analysis/summarize.py analysis/trials.csv
```

Record **honest** results only. If a task is solved every time, harden it and document the change in a `CHANGELOG` section below; this is the difficulty-calibration loop. Keep 2-3 annotated trajectory excerpts (what the agent did, where it went wrong, which grader check caught it) in `analysis/trajectories/`.

## Calibration log
- **Task 01, after trials 1-2:** grader tolerance on the quality constraint was loosened from 1e-4 to 1e-3 because a correct answer rounded to two decimals in pressure (2.12 MPa) was being rejected (x_exit = 0.9747). Task 03's NO-limit tolerance was loosened from 0.2 % to 1 % for the same reason. The constraint-ignoring `bad_*` submissions are still rejected.
- **Grader fix:** the CLI crashed on numpy booleans (`grade()` itself was fine); fixed and a CLI test added.
- **Task 02 v1 -> v2 (difficulty calibration):** v1 was solved correctly in the one trial run. v2 adds stream allocation, integer hairpin count with U-bend losses, a wall-viscosity correction with iterated wall temperatures, and a minimum-cost objective. All models remain fully prescribed and the optimum is unique (validated). v2 has **not** been run against any model yet; whether it is actually harder is untested. Trial results labelled `task_02_v1` apply to v1 only.
- **Task 02 v2 -> v3:** the author reported a failed ChatGPT run on v2, but the answer was not shared, so it is not recorded in `trials.csv`. v3 adds parallel banks (flow split, header cost), a third outer pipe, a stricter annulus ΔP limit, a lower velocity limit and an explicit Re ≥ 3000 validity rule (added after validation showed that 12 of 72 candidates fell outside the correlations' range). All models remain prescribed and the optimum is unique (validated). v3 has **not** been run against any model.
- **Status:** Task 01: 2 trials (both FAIL). Task 02 v1: 1 trial (PASS); v2 (unrecorded reported FAIL) and v3: no graded trials. Task 03: 2 trials (both FAIL, NO limit violated).
