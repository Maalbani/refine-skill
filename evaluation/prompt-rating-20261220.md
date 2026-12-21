# Historical prompt-rating study

This study compared the old baseline with the earlier C3 candidate. The current modular v3 is a separate revision, evaluated on executable tasks in the root EVAL.md.

# Evaluation — 2026-12-20

**The shorter candidate did not outperform the baseline in the final check. The established skill remains the default.** This is an exploratory study of model-rated instructions from one user's work, not a task-success benchmark.

## Final check

Fifteen recorded prompts from fifteen sessions, with no session overlap with the 60-case tuning set. Two separate Codex generator passes applied the baseline and frozen candidate; raw requests were extracted unchanged. Two fresh Codex judging passes scored independently shuffled candidates with method names withheld. Raw prompts can still be recognizable by their form.

Each criterion scores 0–2. Values below average cases and judges. Output lengths use whitespace-separated word counts.

| Method | Catch correction | Checkable finish | Grounded | Scope fidelity | User effort | Total /10 | Mean words |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw request | 1.90 | 1.23 | 2.00 | 2.00 | 2.00 | 9.13 | 22.3 |
| **Baseline — default** | 2.00 | 2.00 | 1.93 | 1.90 | 1.53 | **9.37** | 176.3 |
| Shorter candidate — experimental | 1.83 | 1.83 | 1.93 | 1.83 | 1.67 | 9.10 | 134.4 |

Higher user-effort scores mean less work for the user. These scores are judgments, not measured user time.

The candidate was **23.8% shorter**, but its mean score was **0.27 lower** than the baseline. It scored higher on 3 cases, lower on 2, and tied on 10 after averaging the judges. The two larger regressions outweighed the small gains. One judge preferred the baseline on average; the other tied them.

The exploratory 95% paired case-bootstrap interval for candidate minus baseline was **−1.00 to +0.33**. Against raw requests the difference was **−0.03**, with interval **−0.90 to +0.67**. These intervals are conditional on the fixed generated outputs and two judge passes; they do not establish equivalence, superiority, or broad generalization.

## How we got here

An earlier 14-prompt pilot suggested refinement helped under its rubric, but used model judges and batched cases. Those scores are historical and are not pooled with this final check.

A larger campaign then selected 100 prompts. Round 1 evaluated four variants on 60 tuning cases with three Claude judge panels:

| Tuning variant | Mean /10 |
|---|---:|
| Existing V2 | 8.40 |
| + preserve the whole ask | 8.38 |
| + check unknown state instead of guessing | 8.56 |
| + length target (C3) | 8.89 |

The three-rule C3 variant was selected on those tuning results. The final check compared that rule set, applied to the portable public skill, against the same public baseline. Both received the same YAML-description repair before freezing. No candidate changes were made in response to final scores. After seeing the final result, we retained the baseline as the conservative default and preserved C3 as experimental.

The planned second tuning round and three-competitor final comparison were stopped to reduce cost. The final check required four new agent passes. **The originally planned 100-prompt campaign was not completed.**

## Corrected split

The original 60/40 split shared 16 sessions across its two groups; 23 of the 40 purported holdout cases came from tuning sessions. A prior description claiming no overlap was wrong.

Before final generation, we excluded those 23 cases and kept the first case by original ID from each of the remaining sessions. This left 15 cases from 15 sessions. Selection used metadata, not generated outcomes. The earlier 14 tuning cases were already contained in the 60-case set. “Held out” here means session-disjoint from these tuning evaluations; it does not establish that the original skill author had never encountered those sessions elsewhere.

## Limits

- One user's computational-science workflow; fifteen cases and two same-model judge passes. One sampled turn is an interface command rather than a substantive work request; it was retained after evaluation rather than excluded based on its scores.
- Generated instructions were scored, not executed. We did not measure task completion, runtime, user effort, or total token cost. Shorter output is not evidence of cheaper runs.
- Each generator saw fifteen cases in one batch. Instructions discouraged cross-case leakage, but this was not fresh-context isolation per case.
- Subsequent conversation is incomplete evidence of intent. Judges were told not to penalize a candidate for failing to predict a genuinely new requirement.
- The rubric rewards explicit finish criteria and low interaction burden. It is one operational definition of prompt quality, not an objective universal ranking.
- Generators could not inspect the real filesystem or ask real users questions. Learn mode, automatic triggering, model-facing prompt optimization, and Claude Code runtime behavior were not tested by this comparison.
- The final run used Codex agents with inherited defaults; subsequent runtime-log inspection recovered gpt-rosalind-astra with high reasoning. Earlier tuning used Claude. Absolute scores across those runs are not directly comparable.

## Reproduce the arithmetic

```bash
python3 evaluation/summarize.py evaluation/heldout_scores.csv
```

This validates all 90 assessments and reproduces the means and paired intervals in `evaluation/heldout_summary.json`. `evaluation/protocol.json` records the design; `evaluation/methods/` preserves both tested skill texts. Their shared supporting references are in `refine/references/`.

The private prompts, generated outputs, and judge packets are not distributed. The published artifacts reproduce score aggregation, not the complete generation experiment. No claim of superiority over other public skills is made from this bounded final check.
