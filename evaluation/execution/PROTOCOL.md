# Executed-task comparison: bounded protocol

This run compares the local refine baseline, pinned severity1 prompt-improver and daymade prompt-optimizer skill snapshots, and direct prompting. It tests adapted skill instructions under the same Codex model, not the complete native Claude Code plugins or a universal ranking.

## Tasks and split

An independent author, without access to any method or prior findings, creates six small synthetic workspaces: three development tasks and three fresh tasks. Functional checkers, expected contracts, clarifying-answer files and reference solutions are outside the solver workspaces. The checkers must pass the reference solutions and reject untouched workspaces. All task artifacts are frozen before solving begins. Fresh-task contents remain unopened by the parent until any proposed revision is frozen.

These are new, representative local tasks with real execution, not the user's private production jobs or an established external benchmark. The suite is deliberately small to limit cost. No conclusion of planetary or general superiority is supported.

## Common execution adapter

- Each method gets a clean copy of each workspace and the same rough request/context. A separate fresh agent runs each method on the three tasks in a split, with no parent history. Tasks are independent despite being batched in one agent.
- Skill arms apply their instructions, save the refined instruction, then perform the task in that workspace. The direct arm performs the original task without a refinement skill. All arms have the same tool and filesystem access to their assigned materials, with no internet, nested agents, hidden checkers, other methods or other task workspaces.
- Methods may research the local workspace. Where a skill names Claude-specific helpers (Explore, TodoWrite, AskUserQuestion), use direct local inspection, a short saved plan, and the clarification mechanism below. This preserves practical access while removing helper-spawn cost. These adaptations must be disclosed when reporting competitor results.
- If a method would ask a question, write the question to its clarification log **before** reading its fixed answers file. Questions that repeat known context still count. If the answers file has no matching decision, use the explicit task context/default and mark an assumption. Approval-only prompts receive the same fixed "run it" response; they are logged separately. Do not ask the real user benchmark questions.
- Save per-case refinement text (empty for direct), execution summary, clarification log, and work artifacts. Do not read or modify hidden tests, reference solutions or other cases. A result must be implemented; a plan alone cannot pass.

## Measurements and stopping rules

Primary outcome: first-attempt functional task completion, requiring all published-contract checks to pass. Secondary: individual checks passed, clarification and approval counts, measured agent tokens (input/cached input/output/reasoning as exposed), tool-call count and elapsed agent time. Token totals include the runtime's repeated context; cached input is reported separately and is not a monetary cost estimate.

After first-attempt scoring, allow at most one identical-format corrective feedback round on failed development tasks per arm. Report first-attempt and post-feedback results separately and count the correction. Do not silently replace failed results. Functional tests may run multiple unseen examples of requirements available to solvers, but cannot introduce new requirements.

Inspect development failures and cost/interaction logs. Make at most one narrow refine revision, only if the evidence shows a concrete instruction-level failure or unnecessary friction. Do not revise merely to lengthen the skill or force a winner. If all methods pass and no useful failure appears, report a ceiling and avoid inventing an improvement.

Freeze any candidate before opening fresh tasks. Evaluate the three fresh tasks under all original arms plus the candidate if one exists. No correction-driven tuning on the fresh set. Retain negative and tied outcomes. Ship a revision only when it has no observed completion regression and addresses the diagnosed issue without new unsupported constraints; otherwise retain the baseline and preserve the candidate as experimental.

Maximum planned solver passes: four development agents, up to four corrective follow-up turns, four fresh agents, plus one candidate fresh agent if justified. One independent suite-author agent is additional overhead. No repeated search until a desired ranking appears.

## Publication

The user explicitly authorized publication to GitHub under Maalbani. Prepare the public repository, portable synthetic tasks/checkers, results, provenance/licenses and installation instructions before publishing. Private historical transcripts remain excluded. The environment currently blocks shell network access; seek an available supported GitHub connection and accurately report any remaining publication blocker. Do not substitute an unverified public URL for a successful upload.
