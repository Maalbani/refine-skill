# Evaluation (2026-12-20)

A small, blind, honest test. Not a benchmark.

## Setup

- **Prompts:** 14 real rough prompts from one user's Claude Code history (computational structural biology: MD jobs, analyses, reports, figures/movies, literature checks, pipelines). Picked because each was followed by a long tool chain or by a correction. The prompts themselves are private and not included.
- **Ground truth:** what the user typed next (often a correction such as "no, first merge all the sections, then start the analyses").
- **Candidates per prompt:** the raw prompt unchanged; `refine` v1; `refine` v2 (this repo); [severity1/claude-code-prompt-improver](https://github.com/severity1/claude-code-prompt-improver). Each skill was applied by a separate agent that saw only the conversation context and the skill text, not the ground truth, and could not search the filesystem (this handicaps the research-first steps of v2 and severity1).
- **Judge:** a separate agent, blind to which method produced which candidate (labels shuffled per case), scoring 0-2 on five criteria. Two rounds with independent judges and different shuffles.

## Results (round 2, mean over 14 prompts)

| Method | Catches the user's real correction | Checkable finish line | Grounded (no invented facts) | Scope fidelity | Cost to user | Total /10 | Cases won |
|---|---|---|---|---|---|---|---|
| Raw prompt | 0.64 | 0.00 | 2.00 | 2.00 | 2.00 | 6.64 | 0 |
| refine v1 | 1.43 | 2.00 | 1.64 | 1.86 | 1.14 | 8.07 | 6 |
| **refine v2 (this repo)** | 1.29 | 2.00 | 1.71 | 1.79 | 1.14 | 7.93 | **7** |
| severity1 prompt-improver | 1.29 | 1.79 | 2.00 | 1.00 | 0.07 | 6.14 | 1 |

## What this does and does not show

- **Refining beats sending the raw prompt** by about 1.3 points out of 10, mostly by catching the correction the user would otherwise have had to make (about 2x as often) and by giving the agent a finish line it can check. That held in both rounds.
- **A light template beats a heavy question round.** The research-plus-multiple-choice approach grounded well, but asked 3-4 questions before anything ran and widened scope; it scored below the raw prompt.
- **v1 and v2 are a tie.** Per prompt, v2 was better on 3, equal on 7, worse on 4 (sign test p = 1.0). The same v1 outputs scored 8.71 in round 1 and 8.07 in round 2, so judge noise (~0.6) is larger than the v1/v2 gap. v2 is published because it adds a mode for prompts that a model runs later (system prompts, prompts in code, skills), which this test did not cover.
- **Limits:** one user, 14 prompts, model judges, no execution of the refined prompts. Treat the numbers as directional. `/refine learn` exists so that each user can rerun this kind of check on their own history.

## Changes made because of this evaluation

Round 1 showed v2 asking an open question in 12 of 14 cases (v1: 5), which cost it on effort. v2 now prefers a visible assumption over a question and asks only when a wrong guess would waste the run (round 2: no question in 9 of 14). Both versions sometimes stated inferred file names or counts as facts; v2 now requires inferred details to go under Assumptions.
