# refine

Turn a rough request into a grounded instruction with clear scope and a checkable finish line. Continue clear, already-approved work without another approval round.

## Use it

```text
/refine make this report clearer
/refine go fix the CSV export
/refine learn
```

- **Refine:** inspect relevant context, make assumptions visible, ask only material questions, and show the task before an unapproved action.
- **Go:** show the useful refinement and carry out work already authorized by the user.
- **Learn:** review local Claude Code prompting history and propose changes for approval. Start with statistics and a bounded sample instead of loading the entire corpus by default.
- **Specialized modes:** long jobs and model-facing prompts have separate guidance, loaded when needed.

## What's improved in v3

The entry file is **833 words instead of 3,057**. Mode-specific detail moved to references; requirements and completion checks take priority over a rigid output-length cap. Existing approval carries forward within its scope.

Learn-mode fixes prevent injected agent reports and checkpoint summaries from being counted as human prompts, recognize more workspace paths, and distinguish bare approval from approval that adds requirements. The extractor creates missing report directories and preserves the source transcripts. Five offline regression tests cover these behaviors. The optional model-facing guide now treats prompting heuristics as choices to test and verifies API behavior against the target model.

## Evidence

On three fresh executable tasks, both v3 and the previous baseline passed every functional check. The v3 solver pass recorded **190,938 total tokens versus 286,691 for the baseline**, about **33% fewer**, with one necessary clarification each. Totals include cached input and are not a billing estimate.

This is a small, single-run result under one Codex model. It does not establish universal superiority or a guaranteed saving. The comparison includes two public alternatives and direct prompting. See [EVAL.md](EVAL.md) for all outcomes, costs, adaptations and limitations.

The repository includes synthetic task inputs, reference solutions, functional checkers, archived solver outputs and numerical usage records so the artifact checks can be replayed without a model. Historical private conversation prompts are excluded.

## Install

Requires Claude Code and Python 3 for learn mode. Download and unpack the repository, then run from its root. Back up an existing installation before updating.

```bash
mkdir -p ~/.claude/skills
cp -R ./refine ~/.claude/skills/
```

Check for `refine` in `/skills`, then try `/refine`. Copy the whole folder so references and scripts are available. See the [Claude Code skill documentation](https://code.claude.com/docs/en/skills).

The task-refinement workflow can be used by other agents, but the transcript extractor is specific to Claude Code. Native Claude Code runtime invocation was not part of the new execution comparison. The optional reminder hook is not enabled by copying the folder.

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
