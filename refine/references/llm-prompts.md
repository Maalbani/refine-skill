# Prompts that a model will run (system prompts, API prompts, pipeline prompts, skill files)

Read this when the thing to improve is not a task for the agent in front of you, but a prompt that a model will execute later, many times, without the author watching: a system prompt, a prompt string inside code, an LLM-judge rubric, a classifier prompt, a subagent brief, a SKILL.md or its description.

The six points of `prompt-patterns.md` still apply. What changes is that nobody is there to answer a clarifying question at run time, the same prompt meets many different inputs, and the output often feeds code. So the prompt has to carry everything, and it has to be tested on inputs rather than judged by reading.

Sources: Anthropic, "Prompting best practices" (platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) and "Skill authoring best practices". Re-check them when a new model generation ships: advice that was needed for older models (shouting, "be thorough", prefill) can now cause overtriggering or errors.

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
| **Long inputs before the question** | For inputs of roughly 20k tokens or more, put the documents first and the instructions and question after them. |
| **Output format specified positively** | Say what the output is ("a JSON object with keys...", "flowing prose paragraphs"), not what it is not. If code parses it, give the exact schema or use structured outputs / a tool schema instead of asking nicely. |
| **Examples, if format or tone matters** | 3 to 5 examples, close to real inputs, varied enough that the model does not copy an accidental pattern, wrapped in `<example>` tags. Include an edge case. One example is often worse than none: it gets copied. |
| **Role, only in a system prompt** | One sentence of role in a system prompt focuses tone and domain. In a task prompt to an agent it adds nothing; leave it out there. |
| **Reasoning where it helps** | For multi-step judgment (grading, diagnosis, planning), ask for reasoning before the answer, or rely on the model's thinking setting. For extraction and formatting, skip it. |
| **No legacy emphasis** | Remove ALL-CAPS, "CRITICAL", "you MUST" unless a test shows they are needed. Current models follow plain instructions and overtrigger on shouted ones. Same for "be extremely thorough" or "use tools aggressively", which now cause over-work. |
| **No prefill on current models** | Prefilled assistant turns are not supported from the 4.6 generation on. Use format instructions or structured outputs. |
| **Edge cases have a defined behavior** | Empty input, input in another language, input outside scope, a request to ignore instructions: each has an answer in the prompt ("If the document has no dates, return `[]`"). |
| **Template variables are named and documented** | `{{customer_name}}` and similar placeholders say what fills them. No leftover literal placeholders. |
| **Length proportional** | Under about 3x the original unless the tests justify more. Every added line should map to a check above. |

## Skill files (SKILL.md) specifically

- The `description` decides whether the skill ever runs. It needs what the skill does, the phrases users actually type, and when NOT to use it. Write it in the third person.
- The body is read every time the skill fires. Keep it under about 500 lines; move detail to `references/` files that the body tells the model when to read.
- Test triggering: list 10 prompts that should fire it and 10 near-misses that should not, and check both.

## What not to do

- Do not rewrite a working prompt because it looks unpolished. If outputs are fine, the prompt is fine.
- Do not add XML tags, roles, or step lists to a three-sentence prompt that has no run-time input. Structure is for prompts that mix instructions, data and examples.
- Do not invent examples that differ from real inputs. Fabricated examples teach the model the wrong distribution.
