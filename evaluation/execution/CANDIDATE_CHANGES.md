# Frozen candidate: refine_v3

User explicitly requested a double check and improvement while the executed comparison was running. This candidate was frozen before opening sealed task contents.

- Move learn mode, long-running jobs, detailed examples and task-specific completion criteria into conditional reference files. Entry text falls from 3,057 to 833 whitespace words (72.8% less); this is context size, not a claimed total token saving.
- Preserve explicit user scope and existing authorization. Separate a necessary material question from another approval gate; keep task completion checks without a hard output-word limit.
- Learn mode starts with statistics and a bounded diagnostic sample rather than automatically loading all transcripts. Longer prompts are no longer described as inherently better.
- Correct reproduced extractor bugs: injected agent reports and compact summaries counted as human prompts, and common workspace/relative/Windows paths missed. Add missing report/state directory creation and close file handles. Three offline regression tests cover these behaviors plus redaction/filtering and input nonmutation.

The frozen development methods remain unchanged. Functional solver checks and exposed token counters on the fresh tasks determine whether to promote the candidate. Learn-mode interpretation and native Claude Code hook/runtime behavior are not established by the task comparison.
