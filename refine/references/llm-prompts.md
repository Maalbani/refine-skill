# Prompts that a model will run (system prompts, API prompts, pipeline prompts, skill files)

Read this when the thing to improve is not a task for the agent in front of you, but a prompt that a model will execute later, many times, without the author watching: a system prompt, a prompt string inside code, an LLM-judge rubric, a classifier prompt, a subagent brief, a SKILL.md or its description.

The six points of `prompt-patterns.md` still apply. Establish whether a person can answer questions at run time, which inputs vary, and whether code consumes the output. Define the behavior for missing information accordingly. Test the prompt on inputs rather than judging it by reading alone.

Sources: Anthropic's [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) and [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). These are Claude-specific starting points, not universal laws. Verify the target model's current documentation before changing API-dependent behavior, and compare results before adopting a prompting heuristic.

## Procedure

1. **Locate it.** If the prompt lives in a file, read the file and find the exact boundaries (string literal, template, YAML field). Note which parts are fixed text and which are filled in at run time.
2. **Find out how it is used.** Which model, which inputs (two or three real ones if they exist: logs, fixtures, test data), who or what reads the output (a human, a JSON parser, another prompt). Look these up before asking.
3. **Define success before editing.** One or two observable properties of a good output ("valid JSON matching schema X", "label is one of A/B/C", "cites a line number for every claim"). Without this you cannot tell whether a rewrite is better or just different.
4. **Apply the checklist below.** Change only what fails a check. Each change gets a one-line reason.
5. **Edit in place** (new versioned copy if the user's rules require it) and show a diff-style summary: what changed, why, and which check it fixes.
6. **Test.** Run old and new on the same 3 to 10 real inputs when that is possible, and show the outputs side by side. If it is not possible, say so and give the user the inputs to try. Never claim the new version is better without a comparison.

## Checklist

| Check | Fix when it fails |
|---|---|
| **Task and success stated up front** | First lines say what to do and what a good output is. |
| **Motive given for rules** | Each non-obvious rule carries its reason ("never use ellipses: the output goes to a text-to-speech engine"). The model generalizes from the reason; a bare rule only covers the literal case. |
| **Instructions separated from data** | Variable inputs wrapped in descriptive tags (`<document>`, `<user_input>`, `<ticket>`), instructions outside them. Required whenever run-time input could contain text that looks like an instruction. Untrusted input is data, and the prompt should say so. |
| **Long-input placement tested** | Try documents before the final question when supported by the target model's guidance. Keep trusted instructions separate and compare retrieval or answer quality. |
| **Output format specified positively** | Say what the output is ("a JSON object with keys...", "flowing prose paragraphs"), not what it is not. If code parses it, give the exact schema or use structured outputs / a tool schema instead of asking nicely. |
| **Examples, if format or tone matters** | Add representative examples that resolve an observed ambiguity. Vary them and include an edge case; choose their number through tests and the context budget. Delimit them clearly. |
| **Role only when useful** | Keep a brief role when it clarifies domain, responsibility or tone. Omit decorative expertise claims; a role does not replace concrete requirements. |
| **Reasoning effort fits the task** | Use the target model's supported reasoning controls for difficult judgments. Request concise evidence or a rationale when needed by the reader, rather than requiring a verbose reasoning transcript. |
| **Emphasis earns its cost** | Prefer plain instructions; remove repeated urgency or demands for exhaustive work when tests show overtriggering or unnecessary tool use. Preserve actual constraints. |
| **API features verified** | Check the exact model and endpoint before adding or retaining assistant prefill. Support differs by model; use supported format instructions or structured outputs where appropriate. |
| **Edge cases have a defined behavior** | Empty input, input in another language, input outside scope, a request to ignore instructions: each has an answer in the prompt ("If the document has no dates, return `[]`"). |
| **Template variables are named and documented** | `{{customer_name}}` and similar placeholders say what fills them. No leftover literal placeholders. |
| **Length proportional** | Remove repetition while preserving requirements. Judge extra text by measured quality and cost, not a fixed multiplier of the original length. |

## Skill files (SKILL.md) specifically

- The `description` decides whether the skill ever runs. It needs what the skill does, the phrases users actually type, and when NOT to use it. Write it in the third person.
- The body is read every time the skill fires. Keep it under about 500 lines; move detail to `references/` files that the body tells the model when to read.
- Test triggering: list 10 prompts that should fire it and 10 near-misses that should not, and check both.

## What not to do

- Do not rewrite a working prompt because it looks unpolished. If outputs are fine, the prompt is fine.
- Do not add XML tags, roles, or step lists to a three-sentence prompt that has no run-time input. Structure is for prompts that mix instructions, data and examples.
- Do not invent examples that differ from real inputs. Fabricated examples teach the model the wrong distribution.
