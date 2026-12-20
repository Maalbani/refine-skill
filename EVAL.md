# Evaluation (2026-12-20)

A small, blind, honest test. Not a benchmark.

## Setup

- **Prompts:** 14 real rough prompts from one user's Claude Code history (computational structural biology: MD jobs, analyses, reports, figures/movies, literature checks, pipelines). Picked because each was followed by a long tool chain or by a correction. The prompts themselves are private and not included.
- **Ground truth:** what the user typed next (often a correction such as "no, first merge all the sections, then start the analyses").
- **Candidates per prompt:** the raw prompt unchanged; `refine` v1; `refine` v2 (this repo); [severity1/claude-code-prompt-improver](https://github.com/severity1/claude-code-prompt-improver). Each skill was applied by a separate agent that saw only the conversation context and the skill text, not the ground truth, and could not search the filesystem (this handicaps the research-first steps of v2 and severity1).
- **Judge:** a separate agent, blind to which method produced which candidate (labels shuffled per case), scoring 0-2 on five criteria. Nine independent judges, each with its own shuffle.

## Results (9 independent blind judges, mean ± SD across judges)

Each judge scored the same 56 candidates (14 prompts × 4 methods) under its own random shuffle.

| Method | Catches the user's real correction | Checkable finish line | Grounded | Scope fidelity | Cost to user | Total /10 | Wins (of 126) |
|---|---|---|---|---|---|---|---|
| Raw prompt | 0.87 ± 0.27 | 0.02 | 2.00 | 2.00 | 1.98 | 6.87 ± 0.25 | 0 |
| refine v1 | 1.37 ± 0.07 | 1.98 | 1.71 | 1.84 | 1.57 | 8.47 ± 0.32 | 49 |
| **refine v2 (this repo)** | 1.37 ± 0.07 | 1.99 | 1.75 | 1.82 | 1.67 | **8.59 ± 0.41** | **67** |
| severity1 prompt-improver | 1.44 ± 0.13 | 1.78 | 1.94 | 1.29 | 0.11 | 6.56 ± 0.38 | 10 |

Paired comparisons (difference in total; per-prompt sign test on the judge-averaged score):

| Comparison | Mean difference | Judges agreeing | Prompts better / worse | p |
|---|---|---|---|---|
| refine v2 vs raw prompt | +1.71 | 9 / 9 | 13 / 1 | 0.002 |
| refine v1 vs raw prompt | +1.60 | 9 / 9 | 13 / 1 | 0.002 |
| refine v2 vs severity1 | +2.02 | 9 / 9 | 13 / 1 | 0.002 |
| refine v2 vs refine v1 | +0.12 | 7 / 9 | 7 / 3 | 0.34 |

## What this does and does not show

- **Refining beats the raw prompt**, every judge, 13 of 14 prompts: about +1.7 points out of 10, mostly from a checkable finish line and from catching the correction the user would otherwise have made next (1.37 vs 0.87).
- **A light template beats a heavy question round.** The research-then-ask-3-4-questions approach was the best grounded and caught corrections about as often, but asked several questions before anything ran and widened scope; it scored slightly below the raw prompt.
- **v2 vs v1 is not established.** v2 scored a little higher with 7 of 9 judges and on 7 of 14 prompts (worse on 3), but p = 0.34. v2 is published because it is at least as good and adds a mode for prompts that a model runs later (system prompts, prompts in code, skills), which this test did not cover.
- **One judge is not enough.** A single judge's total for the same outputs varied by about ±0.3-0.4, larger than the v1/v2 gap. Comparisons of prompt variants should average several judges.
- **Limits:** one user, 14 prompts, model judges, refined prompts not executed. In this run each method was applied to all 14 prompts by one agent, and some candidates carried details from one prompt's context into another, which judges penalized as invented facts; this affects both refine versions similarly. Treat the numbers as directional. `/refine learn` exists so each user can rerun this kind of check on their own history.

## Changes made because of this evaluation

Round 1 showed v2 asking an open question in 12 of 14 cases (v1: 5), which cost it on effort. v2 now prefers a visible assumption over a question and asks only when a wrong guess would waste the run (round 2: no question in 9 of 14). Both versions sometimes stated inferred file names or counts as facts; v2 now requires inferred details to go under Assumptions.
