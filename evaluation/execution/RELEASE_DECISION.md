# Release decision

Promote the frozen modular refine_v3 instruction body after it passed all three sealed tasks (nine grouped checks), matching the baseline's task completion and one necessary clarification. No solver corrective feedback or post-holdout instruction tuning was used. Exposed total-token counters were 190,938 for v3 and 286,691 for the baseline in this single batch. These are runtime token counts including cached input, not a billing estimate or a general guarantee. Competitor/control results must be reported alongside this comparison.

Ship separately regression-tested transcript-helper maintenance and reviewed optional model-facing reference corrections without altering the frozen method snapshot. The optional mode was not behaviorally evaluated. The old C3 length-cap candidate remains a historical negative/mixed result, not the current default. Current evidence cannot establish universal superiority.
