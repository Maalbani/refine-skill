# Evaluation

## Part 1: blind-judged comparison of v4 (2026-12-21)

**Refining beat sending the raw prompt, and v4 beat three public skills. We have not shown that v4 is better than our own v2 or v3 on prompts from conversations it was not tuned on.**

Each case is a real rough prompt from one user's Claude Code history, with the user's next message as the answer key. Judges were Claude models that saw shuffled, unlabelled candidates. They scored five criteria from 0 to 2; nothing was executed.

### Split error

Rules were tuned on 60 prompts and tested on 40 others. The prompts did not overlap, but **23 of the 40 test prompts came from conversations that also supplied tuning prompts**. The 17 remaining prompts are the cleaner test, so both results are shown. That subset was defined after the scores were seen.

### Main comparison (4 judges)

| Method | Total /10, 17 unseen-conversation prompts | v4 minus method (95% bootstrap interval) | v4 better / worse / tied | Total /10, all 40 | v4 minus method, all 40 |
|---|---:|---:|---:|---:|---:|
| **v4 (this repo)** | 9.32 | - | - | 9.38 | - |
| v2 | 9.40 | -0.07 (-0.28 to +0.12) | 4 / 4 / 9 | 9.09 | +0.29 |
| severity1 prompt-improver | 8.54 | +0.78 (+0.40 to +1.19) | 13 / 1 / 3 | 8.18 | +1.19 |
| dex prompt-improver | 8.22 | +1.10 (+0.74 to +1.41) | 16 / 1 / 0 | 8.16 | +1.22 |
| daymade prompt-optimizer | 8.06 | +1.26 (+0.82 to +1.68) | 16 / 1 / 0 | 7.90 | +1.48 |
| Raw prompt | 7.78 | +1.54 (+0.82 to +2.12) | 15 / 2 / 0 | 7.62 | +1.76 |

v4 did not catch clearly more of the user's real corrections: on the 17 prompts it scored 1.71, against 1.63 raw, 1.75 for v2 and 1.81 for dex. Its lead over raw prompts comes mainly from adding a checkable finish line, and its lead over the public skills mainly from being shorter.

### v4 against v3 (3 judges)

| Method | Total /10, 13 unseen-conversation prompts | Total /10, all 30 |
|---|---:|---:|
| **v4** | 8.74 | 8.92 |
| v3 | 8.49 | 8.36 |
| Raw prompt | 7.01 | 7.01 |

v4 led v3 by 0.26 on the 13 prompts (interval -0.26 to +0.71, 9 better / 4 worse, p = 0.27), which is not conclusive. On all 30 it led by 0.56 (p = 0.002). v3 is a much smaller file: 833 words against about 3,700.

### Limits

- One user, one field, and model judges reading text. The scores are not task success.
- The rubric rewards explicit finish lines and brevity, which v4 was tuned for.
- Each generator handled 10 prompts per batch, so cases were not fully isolated.
- A fifth judge in the main comparison hit a usage limit and scored nothing. In the v3 comparison, a safety filter stopped both versions on the same 10 prompts, which were dropped, and stopped one judge on another 10.
- The v3 comparison reused prompts from the main one and ran on a different Claude model, so compare scores only within a table.
- The public skills were adapted to a text-only setting without their hooks or research tools. They are three popular options, not a survey.
- After testing, one explanatory sentence was reworded and personal examples were made generic. The rules did not change.
- An independent [15-prompt study](evaluation/prompt-rating-20261220.md) with Codex judges found that an earlier short candidate (C3), which v4 builds on, scored 0.27 below the baseline.

[Per-judge scores](evaluation/blind-judge-20261221/scores.csv) are included. The prompts are private and are not.

# Part 2: executed-task evaluation of v3 (2026-12-20)

This part tested v3, the previous release. **The current version (v4) was not run on these tasks.**

**Refine v3 matched the previous version on three fresh tasks, with 33.4% fewer recorded total tokens in that run. Every compared approach passed those tasks.** This supports shipping a leaner version; it does not establish a quality winner or a guaranteed cost saving.

## Fresh-task results

Each row is one fresh agent completing the same three synthetic tasks. Completion requires every functional check to pass. Clarifications use fixed saved answers; they measure logged questions, not actual user effort. All methods made one necessary clarification, requested zero additional approvals, and received zero corrective feedback rounds.

| Method | Tasks passed | Grouped checks | Total tokens | Input | Cached input | Output | Tool invocations |
|---|---:|---:|---:|---:|---:|---:|---:|
| Refine baseline | 3/3 | 9/9 | 286,691 | 276,053 | 254,627 | 10,638 | 9 |
| **Refine v3** | **3/3** | **9/9** | **190,938** | **180,978** | **165,493** | **9,960** | **7** |
| severity1 prompt-improver | 3/3 | 9/9 | 185,262 | 177,278 | 158,122 | 7,984 | 6 |
| daymade prompt-optimizer | 3/3 | 9/9 | 306,020 | 293,810 | 268,894 | 12,210 | 9 |
| Direct prompting | 3/3 | 9/9 | 188,583 | 180,974 | 169,235 | 7,609 | 8 |

The three fresh tasks covered interval merging and availability output, an as-of seat/fee audit, and a repeatable language-bundle build with stale-output ownership and failure preservation. The checks include unseen edge cases derived from requirements available to solvers. Grouped checks contain multiple assertions and are not independent statistical samples.

Total tokens include repeated context and cached input; cached input is a subset of input. These are exposed runtime counters, **not dollar costs**. Reasoning tokens are included in output and not added again. Tool invocations count logged top-level function calls, which may batch commands. V3 used 15,485 uncached input tokens versus 21,426 for the baseline and 9,960 output tokens versus 10,638. Other methods used fewer total tokens than v3 in this run, and direct prompting was sufficient for these tasks.

## Development results

Three different tasks covered shipment aggregation, a source-grounded venue comparison, and a repeatable delivery-queue build. These were inspected before the v3 instruction body was frozen.

| Method | Tasks passed | Clarifications | Extra approvals | Total tokens |
|---|---:|---:|---:|---:|
| Refine baseline | 3/3 | 1 | 0 | 240,406 |
| severity1 prompt-improver | 3/3 | 3 | 0 | 201,665 |
| daymade prompt-optimizer | 3/3 | 1 | 0 | 238,863 |
| Direct prompting | 3/3 | 1 | 0 | 134,156 |

V3 was created after development inspection and was tested only on the fresh split. No solver received a correction round. Across all nine solver passes, 27/27 task attempts passed under the corrected checker, representing six unique tasks. The solver passes consumed 1,972,584 total tokens. Suite authoring and a checker-repair follow-up consumed another 472,712; parent orchestration and the earlier prompt-rating studies are outside these totals.

## What changed and why

The entry skill shrank from 3,057 to 833 whitespace-separated words (72.8% less), with specialized material loaded only when needed. It preserves the whole request, distinguishes known facts from assumptions, asks about material unknown quantities, carries existing authorization forward, and defines completion through outputs and checks. It imposes no fixed prompt-word cap.

Separately, five offline regression tests cover transcript-helper fixes: filtering injected agent reports and compaction summaries, counting compactions, recognizing common paths, distinguishing bare approvals from added requirements, creating report directories, masking selected credential patterns, and preserving input transcripts. The optional model-facing reference also replaces universal prompting claims with target-model checks and testable choices. These maintenance edits are documented in [POST_FREEZE_MAINTENANCE.md](evaluation/execution/POST_FREEZE_MAINTENANCE.md); the executable benchmark did not invoke those modes.

## Design, provenance and correction

The [protocol](evaluation/execution/PROTOCOL.md) was written before solving. An independent author created synthetic tasks without method texts or prior findings. A separate fresh agent ran each method/split; three tasks shared that agent's context. The v3 candidate was frozen before the parent opened the fresh tasks. Solvers were instructed not to inspect other methods, hidden checkers, expected contracts, or reference solutions. This was an instruction boundary, not an OS-enforced sandbox between arms.

All solver logs report `gpt-rosalind-astra` with high reasoning effort. No cross-model replication was performed. Claude-specific helpers were adapted to direct local tools and a saved clarification mechanism, with no nested agents or internet. This compares adapted skill instructions, **not complete native Claude Code plugins or hooks**.

Competitors were pinned to these locally available snapshots, not selected as an exhaustive or current ranking:

- [severity1/claude-code-prompt-improver](https://github.com/severity1/claude-code-prompt-improver), commit `50aae187bb4f08b852f318234b654df3332726a4`, `skills/prompt-improver`.
- [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), commit `b08e8e720c935a5f16b251c52663d21e89417684`, `prompt-optimizer`.

[Method metadata](evaluation/execution/methods.json) records hashes, and frozen snapshots retain upstream licenses. The tested v3 text is kept in `evaluation/execution/methods/refine_v3/`; it is no longer the shipped skill.

One development checker originally expected the opposite of the alphabetical ordering required by its own task README. The author corrected that oracle and reference artifact to match the existing requirement, reviewed all six task contracts, and verified six reference passes plus six untouched-workspace rejections. Two affected evaluations were rescored without changing solver outputs. [CORRECTIONS.json](evaluation/execution/benchmark/CORRECTIONS.json) records this post-start harness repair. It is not a model correction or a new task requirement.

## Interpretation and limits

All methods reached the benchmark ceiling. Three fresh tasks and one run per method cannot establish superiority, equivalence, robustness or general savings. Different trajectories, batching, caching and concurrent execution affect token counts and elapsed time; the observed reduction cannot be attributed solely to entry-file size. Fixed answer files do not measure real conversational burden.

The suite tests local task execution. Automatic triggering, native Claude Code invocation, learn-mode interpretation, prompt optimization for a downstream model, long remote jobs, and production workflows were not behaviorally evaluated. Checker coverage is finite. Five helper regression tests are not a complete privacy or compatibility audit.

An earlier 15-case prompt-rating study found that a different shorter candidate, C3, did **not** outperform the baseline. We retained that negative/mixed result in [the historical report](evaluation/prompt-rating-20261220.md), with its scores and method snapshots. C3 is not v3; those ratings are not pooled with executable-task results.

## Replay the artifact checks

```bash
python3 -B -m unittest discover -s tests -v
python3 -B evaluation/execution/replay.py
python3 -B evaluation/execution/replay.py --reference
```

The repository contains portable synthetic inputs, checkers, reference solutions, frozen methods, archived solver workspaces and question/refinement summaries. [summary.json](evaluation/execution/summary.json) and [usage_final.json](evaluation/execution/usage_final.json) contain scores and numerical usage. Replaying checks validates the saved artifacts; it does not rerun models or reproduce a stochastic token trajectory. Private historical prompts and full agent transcripts are excluded.
