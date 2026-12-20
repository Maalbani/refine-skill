# refine: a Claude Code skill that turns rough requests into prompts an agent can finish

Most bad agent runs are not caused by word choice. They come from six missing things: a **finish line**, **anchors** (files, commands, samples), a **boundary**, the **why**, **one task at a time**, and **observable** words instead of "clean", "robust", "better". `refine` fills those in from context, shows you what it assumed, and runs on your "run".

## What it does

| You type | refine does |
|---|---|
| `/refine make the login page better` | Looks at the code and conversation first, then returns an 8–12 line prompt (Goal, Why, Context, Done when, Out of scope, Assumptions) with at most three questions, each with a default |
| `/refine go <rough request>` | Same, then runs it in the same turn (stops first if something is irreversible or costly) |
| A request that is already specific | Says "already specific" and runs it. No ceremony |
| Three unrelated asks in one message | Splits them and refines the first |
| A long or remote job | Delegation template with stages, per-stage checks, retry limits and notification, so the agent reports completion without being nudged |
| "improve this system prompt" / a prompt string in code / a SKILL.md | Model-facing mode: finds real inputs, defines success, applies a checklist based on Anthropic's prompting guide, then compares old and new on the same inputs |
| `/refine learn` | Reads your local Claude Code transcripts, measures how you prompt (short prompts followed by long tool chains, corrections, approval rounds), writes a report and **proposes** changes to CLAUDE.md, memory and skills. It never applies them without your "apply 1, 3" |

## Does it help?

Blind test on 14 real prompts, scored by 9 independent model judges: refined prompts scored 8.6/10 against 6.9 for the raw prompt (all 9 judges, 13 of 14 prompts), mainly by adding a checkable finish line and catching the correction the user would otherwise have made next. A heavier "research, then ask 3-4 questions" approach scored 6.6. Method, limits and the v1/v2 comparison in [EVAL.md](EVAL.md).

## Install

```bash
git clone <this repo> /tmp/refine-skill
cp -r /tmp/refine-skill/refine ~/.claude/skills/refine
```

Restart Claude Code; `/refine` is available.

Optional: a once-per-session reminder to run `/refine learn` after 30 prompts. Add to `~/.claude/settings.json`:

```json
"hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "~/.claude/skills/refine/scripts/learn_reminder.sh" } ] } ] }
```

## Files

- `refine/SKILL.md`: the skill
- `refine/references/prompt-patterns.md`: the reasoning and before/after pairs; readable on its own
- `refine/references/llm-prompts.md`: checklist for prompts a model runs later (system prompts, pipelines, skills)
- `refine/scripts/extract_prompts.py`: transcript extractor for learn mode (read-only, redacts pasted blocks and credential-like strings)
- `refine/scripts/learn_reminder.sh`: optional Stop hook

## Privacy

Learn mode reads your transcripts locally and writes its report locally. It quotes only your own typed prompts. Strip quotes before sharing a report.

## Credits

The research-before-asking step and grounded multiple-choice questions were inspired by [severity1/claude-code-prompt-improver](https://github.com/severity1/claude-code-prompt-improver) (MIT). The model-facing checklist follows Anthropic's [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices).

## License

MIT
