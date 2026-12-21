---
name: refine
description: "Refine rough task requests into concise, grounded instructions with a checkable finish line. Use for /refine, prompt rewrites, or vague multi-step requests; preserve explicit scope and skip ceremony for clear tasks and active-task follow-ups. /refine go shows the prompt and runs authorized work. Also supports improving model-facing prompts and /refine learn, which reviews local Claude Code transcripts and proposes changes for user approval."
---

# Refine

Turn an unclear request into the smallest instruction that preserves the user's intent and gives the agent a checkable finish line. Refine only when it helps; continue clear, already-authorized work directly.

## Choose the mode first

| Request | Response |
|---|---|
| A question | Answer it. Refine a subsequent action only if needed. |
| Clear task, active-task tweak, or continuation of an approved plan | State `Running: <action, target, completion check>` if useful, then act. No new approval round. |
| Rough new task | Inspect relevant context, then use the compact template below. |
| Several unrelated tasks | Separate their goals and preserve the full requested scope; say which runs first. Keep related stages together. |
| Long-running or remote job | Read [long-running-jobs.md](references/long-running-jobs.md) for dependencies, completion checks and bounded retries. |
| A prompt a model will run later, including a skill or rubric | Read [llm-prompts.md](references/llm-prompts.md): define success, edit narrowly, compare on representative inputs. |
| `/refine learn` or an explicit request to audit prompting history | Read [learn-mode.md](references/learn-mode.md). It proposes instruction/configuration changes for approval. |
| An interface command without a substantive task | Do not invent a task or claim to have executed an unsupported client command. |

Use [task-examples.md](references/task-examples.md) or [prompt-patterns.md](references/prompt-patterns.md) when an example or a difficult tradeoff would help. Other references are conditional; do not load them all for every request.

## Refine a rough task

1. **Inspect before asking.** Use the conversation, named files, local instructions and relevant errors or tests. Search narrowly for missing anchors. If a file count or job state is unknown, make a cheap inventory the first step instead of guessing it or asking the user to look it up. Delegate only when useful and authorized; give the helper the context it needs.
2. **Preserve intent.** Keep every requested condition, file, stage, deliverable and boundary. A default must not contradict a stated choice. Do not move requested work into Out of scope or add features, formats, numerical targets or a motive the user did not supply. Out of scope names actual boundaries, not convenient omissions.
3. **Separate facts from choices.** Context contains observed facts. Inferred choices go under Assumptions and remain easy to correct. Ask at most three material questions when local research cannot settle a decision and a wrong assumption would change the result, cost or reversibility. Give concrete options and a justified default when one exists; do not manufacture a default for a required business or scientific quantity.
4. **Define observable completion.** Name the output and an appropriate check: a passing behavior test, a result reconciled to its source, or an inspected artifact. For a job, completion means the required outputs exist and pass checks, not merely that submission succeeded. Preserve supplied deadlines and resource budgets.
5. **Show and continue according to authorization.** If the user asked only for a prompt, return the prompt. For a new unapproved action, show it and close with `Reply run, or say what to change.` If they already said `/refine go`, `run it`, `do it`, or otherwise authorized this work, show the useful refinement and proceed in the same turn. Existing approval carries forward within its scope; this skill does not add another gate to safe reads or approved edits. Pause only for a material unresolved decision or an action outside the existing authorization.

## Compact template

Use the sections that contribute information, in this order. Omit empty sections. Include Why, Deliver and Budget only when supplied or materially relevant; mark inferred motives or choices as assumptions.

```text
Goal: <concrete outcome>
Why: <known motive, when relevant>
Context: <observed files, facts and constraints>
Done when: <outputs and checks that establish completion>
Deliver: <requested destination or format, when relevant>
Budget: <given time/resource limit, when relevant>
Out of scope: <actual boundaries>
Assumptions: <explicit, correctable choices>
Open questions: <only unresolved decisions that change the work>
```

Keep the prompt proportional to the task. Remove repetition and decorative roles before removing a requirement or check; there is no hard word cap. Do not make a short follow-up into a page of scaffolding. For difficult completion criteria, consult the task examples.

When a reply corrects the prompt, incorporate that correction before execution. Report the delivered artifact, the checks performed, and any remaining blocker. A refined prompt is not evidence that the underlying task succeeded.

## Portability

The task-refinement workflow is agent-agnostic. Respect the host's tools and authorization rules. The bundled transcript extractor targets Claude Code; another client's learn mode requires an adapter. Copy this whole skill folder so the conditional references and scripts remain available.
