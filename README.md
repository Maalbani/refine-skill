# refine

Turn a rough request into a grounded instruction with clear scope and a checkable finish line. Continue clear, already-approved work without another approval round.

## Use it

```text
/refine make this report clearer        # Claude Code
$refine make this report clearer        # Codex
/refine go fix the CSV export
/refine learn
```

- **Refine:** inspect relevant context, make assumptions visible, ask only material questions, and show the task before an unapproved action.
- **Go:** show the useful refinement and carry out work already authorized by the user.
- **Learn:** review local Claude Code or Codex prompting history and propose changes for approval.
- **Specialized modes:** long jobs and model-facing prompts have separate guidance.

## What's in v4

v4 adds eight rules for the refined prompt, including: keep the whole request, check instead of guessing, stay within about 15 lines, start safe work without asking, and use a one-paragraph form for tasks that are already specific. It keeps v3's fixes to the transcript extractor, with five offline tests.

v3 is a leaner alternative (833 words against about 3,700). It is kept in `evaluation/execution/methods/refine_v3/`.

## Evidence

Blind model judges scored refined versions of real prompts out of 10. On 17 prompts from conversations not used for tuning:

| Method | Score |
|---|---:|
| v2 | 9.40 |
| **v4** | 9.32 |
| severity1 prompt-improver | 8.54 |
| dex prompt-improver | 8.22 |
| daymade prompt-optimizer | 8.06 |
| Raw prompt | 7.78 |

So refining helped, and v4 beat these three public skills, but **it has not been shown to beat our own earlier versions**. This is one user's work, scored by models, with nothing executed. See [EVAL.md](EVAL.md) for the full results, a mistake in our test split, and a separate executed-task test of v3 in which every method passed.

## Install

The same folder works in Claude Code and Codex. Learn mode needs Python 3. Download and unpack the repository, then run from its root. Back up an existing installation before updating.

```bash
# Claude Code
mkdir -p ~/.claude/skills && cp -R ./refine ~/.claude/skills/
# Codex
mkdir -p ~/.codex/skills && cp -R ./refine ~/.codex/skills/
```

Start a new session. In Claude Code, check for `refine` in `/skills` and type `/refine ...`. In Codex, type `$refine ...`. Copy the whole folder so references, scripts and `agents/openai.yaml` are available. See the [Claude Code skill documentation](https://code.claude.com/docs/en/skills).

Learn mode reads Claude Code transcripts by default and Codex rollouts with `--source codex` (or both with `--source all`); the skill picks the agent it is running in. The optional reminder hook is Claude Code only and is not enabled by copying the folder.

**Codex check (2026-12-21):** five real requests were run in Codex CLI 0.179 with a read-only sandbox, against the earlier Codex-specific version of refine, plus one learn-mode run. Both versions loaded natively and grounded their prompts in the real files. This version asked no questions where the older one asked two, answered the read-only part of a request directly, and ended with a single "run" choice. Learn mode read the Codex history and proposed changes without applying them. This was a smoke test of five requests, not a scored comparison.

## Check the package

```bash
python3 -B -m unittest discover -s tests -v
python3 -B evaluation/execution/replay.py
```

The second command rechecks archived solver artifacts; it does not call a model or rerun the prompting experiment.

## Privacy

The extractor reads local transcripts and writes a local report. Filtering and credential masking are heuristic, not a complete privacy filter. The assistant reads that report using the normal client/provider workflow. Review reports before sharing. Learn mode applies only the instruction/configuration changes the user approves.

## Credits and license

Created by Marco Albani. [MIT license](LICENSE).

Research-before-asking and grounded questions were inspired by [severity1/claude-code-prompt-improver](https://github.com/severity1/claude-code-prompt-improver). The model-facing reference draws on [Anthropic's prompting guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices). Evaluation snapshots of third-party skills retain their upstream licenses.
