# Maintenance after instruction freeze

While fresh task solvers were running, the public extractor also received two regression-tested fixes: isCompactSummary contributes to the compaction count, and an approval with additional constraints is not counted as a bare approval. The frozen method snapshots were not changed. These transcript helpers are not invoked by any executable benchmark task. The final release may therefore combine the tested frozen instruction body with separately unit-tested helper maintenance. Five extractor tests pass. This does not imply native learn-mode interpretation was behaviorally evaluated.

A final documentation review narrowed unsupported universal claims in `references/llm-prompts.md`: role usefulness, example count, input placement, API prefill support, reasoning verbosity, and a fixed length multiplier now depend on the target model and measured outcomes. The cited official Claude documentation was checked. The frozen benchmark snapshots remain unchanged; this optional model-facing mode was not behaviorally tested in the executed-task suite.

Compaction totals now respect `--since` and incremental audit windows, with a fifth regression test preventing historical checkpoints from inflating a new review.
