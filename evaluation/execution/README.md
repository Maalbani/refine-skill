# Executable comparison archive

Read [the evaluation report](../../EVAL.md) for conclusions and limitations.

- `benchmark/`: six synthetic briefs, source workspaces, clarification answers, contracts, checkers and reference solutions. `suite.json` uses paths relative to this directory's `benchmark/` folder.
- `methods/`: the frozen instructions applied during the experiment. Third-party snapshots include upstream licenses. `refine_v3` is the tested snapshot, not the final helper/reference maintenance release.
- `outputs/`: completed workspace and saved refinement, questions and execution summary for each method/task. Extra solver-written tests are retained.
- `results/`: first-attempt scores under the corrected v2 oracle. No solver feedback rounds were used.
- `summary.json`, `usage_final.json`: numerical outcomes and exposed agent usage. Full transcripts are private and excluded.
- `candidate_freeze.json`: candidate hashes before fresh tasks were opened. `POST_FREEZE_MAINTENANCE.md` distinguishes later helper/reference maintenance.
- `PROTOCOL.md`, `CANDIDATE_CHANGES.md`, `RELEASE_DECISION.md`: design and promotion rationale.

`python3 -B evaluation/execution/replay.py` from the repository root checks all 27 archived attempts without a model. Add `--reference` for the six reference solutions. These scripts use only the Python standard library. The checks are finite tests, not a proof that the solutions are correct on every input.

The corrected ordering oracle is described in `benchmark/CORRECTIONS.json`. Original invalid-oracle records and the complete authoring history remain in the private campaign archive; the public checkers implement the existing published task requirements.
