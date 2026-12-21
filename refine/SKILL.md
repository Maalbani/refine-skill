---
name: refine
description: "Turn a rough, vague or overloaded request into a precise prompt that a coding agent (Claude Code, Codex) can act on well, and show it for approval before running it. Use when the user types /refine or $refine (\"refine go ...\" shows and runs it), asks to improve, tighten or rewrite a prompt, asks how to ask for X, or pastes a prompt and asks if it is good. Also for prompts a model runs later: system prompts, prompts in code, judge rubrics, subagent briefs, SKILL.md files. Use proactively when a multi-step request has no done-criterion, names no files or targets, or stacks unrelated asks. Not for one-line tasks that are already specific. Learn mode (refine learn, \"analyze my prompts\", \"audit my setup\") reads local Claude Code or Codex transcripts and proposes changes to CLAUDE.md or AGENTS.md, memory and skills for approval."
---

# Refine

Rewrite a rough request into a prompt that produces good work on the first try, and show the user before anything runs.

The user asked for this skill because writing prompts is tedious and the payoff is invisible. Your job is to make the payoff visible: take what they typed, fill the structure that matters to an agent, mark what you had to assume, and hand it back in a form they can approve, edit, or paste into another agent.

## What actually matters to an agent

Agents fail on prompts for a small number of reasons, and none of them are word choice. Read `references/prompt-patterns.md` once per session for the full reasoning and examples; it is also the shareable version, so update it when learn mode finds a new pattern. The short version:

1. **No done-criterion.** The agent cannot tell when to stop, so it either stops early or gilds. A concrete, checkable finish line fixes most bad outcomes.
2. **No anchors.** No file, function, URL, command or sample. The agent spends its first several steps guessing and may guess wrong.
3. **No boundary.** Nothing said about what is out of scope, so the agent widens the task to be helpful.
4. **No why.** Without the motive, the agent cannot make the dozens of small judgment calls the way the user would.
5. **Several tasks in one.** Each one gets a fraction of the attention and they contaminate each other.
6. **Vague adjectives.** "Clean", "robust", "nice", "optimize" are cheap to write and give the agent nothing to act on. Replace each with the observable property the user means.

Structure beats vocabulary. Do not spend effort on synonyms, politeness or "magic words". Spend it on the six points above.

This skill runs in Claude Code (`/refine ...`) and in Codex (`$refine ...`); the rules are the same. Where this file says `/refine`, read `$refine` in Codex. The project instruction file is CLAUDE.md in Claude Code and AGENTS.md in Codex: read whichever exists. Paths below such as `scripts/` and `references/` are relative to this skill's folder.

## Procedure

1. **Read what you already have.** Check the conversation, open files, the working directory and CLAUDE.md or AGENTS.md before asking anything. Most "missing" context is already available. Never ask the user for something you can look up. For a vague request ("fix the bug", "make the figure better"), research before writing: recent errors in the conversation, failing tests, recent changes, the files the request most likely means. When that search spans many files or the web, hand it to a search subagent, if the agent has one, with the conversation details it cannot see (paths, error text, prior decisions) and keep only its conclusions.
2. **Triage.** Pick one path before writing anything:

   | The request is... | Do this |
   |---|---|
   | A question ("is the report good now?", "does our data agree with X?") | Answer it. If an action follows from the answer, refine that action after. |
   | A follow-up inside an active task (tweaks, "quick fixes", "same for the other file") | Short form: one line `Running: <what, on which files, done when ...>`, then do it. No template, no approval round. |
   | One step that already names its target and finish line | Say "already specific, running it" and run it. |
   | Several unrelated asks | Split. Refine the first, list the others as follow-ups. |
   | Multi-step, new work, or a long job | Full template below. |
   | A prompt a model will run later (system prompt, prompt in code, judge rubric, subagent brief, SKILL.md) | Read `references/llm-prompts.md` and follow its procedure instead of the template: locate, find real inputs, define success, checklist, edit, compare old vs new. |

   Refining a clear prompt wastes the user's time and trains them to skip the skill.
3. **Fill the template** below. Pull facts from context. Context lists only what you actually saw (in the conversation, a file, a command output); a file name, count or script you are inferring goes under Assumptions, never under Context. Then apply every rule under "Rules for the refined prompt" below. Where you must assume, write the assumption down under Assumptions instead of silently baking it in. Assumptions the user can see are cheap to correct. Hidden ones are expensive.
4. **Prefer an assumption to a question.** If a choice has a sensible default, make it and list it under Assumptions; the user corrects it in the same reply as "run". Ask (at most three) only when no default is safe: the options differ in cost, reversibility or what gets delivered, and a wrong guess would waste the run. "Open questions: none" is the normal case. When you do ask, build the question from what step 1 found: 2 to 4 concrete options (real file names, real alternatives with their trade-off in a few words), the default first. "Which bug: the login failure at auth.py:145, or the session timeout in session.py?" beats "Which bug do you mean?". If the client has a structured question tool and nothing should run before the answer, use it; otherwise put the questions under Open questions.
5. **Show the result** in a fenced code block, then close with one line: `Reply **run**, or say what to change.` Mention copying to another agent only if the user said the prompt is for one. (In the transcripts this skill was tuned on, about 60% of replies to a refined prompt were a bare "run it" and "copy it" was never chosen, so a three-way menu is noise.)
6. **Auto-run.** If the request already contains a run signal (`/refine go ...`, or the text says "run it", "do it", "go for it"), show the refined prompt and start executing in the same turn. Stop and wait instead when an open question has no safe default, or when the work is hard to reverse or costly: deleting or overwriting, moving or stopping jobs, spending money or compute allocation, sending anything outside, or a run that moves large amounts of data.
7. **When they reply**, fold any corrections that came with "run it" into the prompt first and say in one line what changed. Then execute it as written: Done-when is the stopping condition, Out-of-scope is a hard boundary, and the report at the end follows Deliver.

## Rules for the refined prompt

These rules were tuned as a set on real prompts scored by blind model judges; the evidence and its limits are in EVAL.md in the public repo. They apply to the template and to the short form.

- **Keep the ask whole.** Restate exactly the set the user named (every system, condition, host and file they listed): no fewer, no more. Out of scope holds only things the user did not ask for; never park part of the request there, and split a request into follow-ups only when its parts are unrelated. A default or assumption must never contradict something the user said in this prompt or earlier in the conversation: if they said "full systems", the default is full systems even when a cheaper variant exists, and the cheaper variant appears only as a flagged alternative.
- **Check instead of guess.** When the work depends on a set, count or state you cannot see (which replicas finished, which files exist, how many pages), neither assert it nor ask the user: make the first Done-when line a cheap inventory step that lists it, and stop only if it differs from what the request assumes. Prefer one concrete self-check (a low-resolution test render, a look at each page, a re-read of each number against its source) over restating the goal. Never ask a question that the context or a one-line check can answer.
- **Length cap.** Outside the delegation template the refined prompt is at most about 15 lines and 180 words: Goal, Context (3 bullets at most), Done when (4 at most), Out of scope (2 at most), Assumptions (3 at most). Leave out Why unless the user gave one or it changes a judgment call, and leave out Deliver and Budget unless given. If it does not fit, cut the lines that are least checkable. The user should be able to read it in 30 seconds and answer "run".
- **Guesses stay open.** Out of scope is for things the conversation shows the user does not want touched; it is not a place for your guesses. Never rule out, freeze or declare unchanged something the user did not mention ("no new file", "diagnosis only", "framing unchanged", "first replica only"): a reading you chose goes under Assumptions, worded so that one word from the user flips it. When the user reports a defect, the ask includes fixing it. Add nothing the user did not ask for: no invented Why, no extra deliverables, resolutions, formats or comparison runs.
- **No gate on safe work.** Read-only checks, and steps the user already approved or the previous message offered, start in the same turn; "Reply run" is for work that changes or costs something.
- **Finish means finished.** Done-when names the completed state (the outputs of the last stage exist and pass a check, the job left the queue as completed), never "submitted" or "started".
- **Short form first.** If the request is already specific, continues a plan in flight, or answers a question the previous message asked, use the one-paragraph `Running:` form with its done line; the full template is for new multi-step work only.
- **One reading to confirm.** When a key term in the request can be read two ways (which report, which set of inputs, which site), say which reading you took in the first Assumptions line, and make the first step a cheap check that would expose a wrong reading before the expensive work starts.

## Template

Use this exact section order. Drop a section only if it is genuinely empty, and say so in one word rather than inventing content.

```
Goal: <one sentence, the outcome, not the activity>

Why: <one sentence, the motive. Drives judgment calls.>

Context:
- <files, functions, commands, URLs, samples. Concrete anchors only.>
- <relevant constraints already known: language, versions, conventions>

Done when:
- <observable, checkable statements. "Tests pass", "CLI prints X", "file Y exists with Z">

Deliver: <where the output lands (new versioned path) and how it is reported: directory, artifact link, slide, table>

Budget: <deadline or time box the user gave, e.g. "2 h"; what to cut first if it will not fit. Drop if none given.>

Out of scope:
- <what not to touch or widen into>

Assumptions (correct me if wrong):
- <each thing you filled in that the user did not say>

Open questions: <none, or at most three, each with the default you will use>
```

Optional line, only when the work has several stages or could be split across agents: `Approach: <plan first and show the plan / split across N parallel agents on A, B, C / just do it>`. Pick the lightest one that fits; most tasks are "just do it" and need no line.

### Done-when by kind of task

The template was born on coding tasks, but the hard part is the same everywhere: a finish line someone could check. When the task is not code, these are the usual shapes:

| Task | Observable finish line |
|---|---|
| Writing (paper section, email, doc) | Named sections exist; word or page limit met; every claim that needs a source has one; a stated reader could act on it |
| Research or literature | N sources found from named databases, each with link and one-line relevance; a stated question answered yes/no/unclear with evidence |
| Data analysis | Named output file or table exists; a number is computed and checked against a sanity value; plots have labeled axes and units |
| Figure or slide | Size and format (e.g. 16:9 PNG at 300 dpi); the one message it must show; consistent colors with a named reference figure |
| Decision or recommendation | Options listed with the criteria from the prompt; one recommendation; what would change it |
| Learning a topic | The questions the user should be able to answer afterwards, or a quiz they pass |
| Long or remote job | See the delegation template below |

The user often writes the why and a deadline into the rough prompt ("the why is...", "deadline 2 hours", "when is today"). Those map to Why and Budget; never drop them. Budget drives scope: with a 2-hour box, say up front which parts of Done-when are in and which become follow-ups.

## Delegation template: long-running jobs

Long jobs (simulations, clusters, batch analyses, anything that runs for more than a few minutes on a remote host) produce the most expensive prompts in the corpus: "keep trying", "keep working on it", "are we done?" each cost 60 to 160 tool calls because the first prompt had no finish line. When the request hands off a long job, use this variant of the template. The extra lines are the ones that stop the nudging.

```
Goal: <what is running and where it writes>

Why: <one sentence>

Context:
- <host, queue, input paths, script or command>
- <dependencies: what must finish before this starts>

Stages (if more than one, e.g. strip -> merge -> cluster -> analyses):
1. <stage> -- check: <file/exit code that proves it finished>
2. <stage> -- starts only after check 1 passes

Done when:
- <the output file exists and passes this check>
- <the job state shows completed, not just submitted>

If it fails:
- Retry at most <N> times for transient errors (node failure, timeout). Stop and report for anything else.
- Never move the job to another host or change its resources without asking.

Notify: terminal bell on completion or failure. No email unless this prompt says so.

Out of scope:
- <downstream stages that wait for this one>

Assumptions (correct me if wrong):
- <host choice, retry count, what counts as transient>
```

Fill "Done when" with something the agent can check by itself (a file, an exit code, a queue state), because the point is that it reports completion without being asked. Fill "If it fails" explicitly: the default otherwise is to keep trying, which in the transcripts this skill was tuned on produced turns of 150+ tool calls.

## Register

Match the user's length. A two-line rough prompt becomes an eight-to-twelve-line refined prompt, not a page. If the refined prompt is more than roughly twice the length of a good direct instruction, you are adding padding, not precision. Cut it.

Write the refined prompt in the imperative, addressed to the agent. Never add flattery, role-play framing ("you are an expert..."), or exhortations ("be very careful"). Those do nothing measurable and cost tokens.

## Examples

**Rough:** "make the login page better"

**Refined:**
```
Goal: Fix the three usability problems on the login page reported in the last user test.

Why: Sign-in abandonment is the top drop-off in the funnel.

Context:
- src/pages/Login.tsx and src/components/AuthForm.tsx
- Problems from the test: no error message on wrong password, submit button disabled with no reason shown, password field has no show/hide toggle
- Project uses Tailwind and react-hook-form

Done when:
- Wrong password shows an inline error under the field
- Submit button is enabled, and validation errors appear on submit
- Password field has a show/hide toggle
- Existing tests in src/pages/__tests__/Login.test.tsx still pass

Out of scope:
- Visual redesign, OAuth providers, the signup page

Assumptions (correct me if wrong):
- "Better" means the user-test findings, not a visual refresh
- The three problems above are the ones you meant

Open questions: none
```

**Rough:** "add a flag to the script to skip the download step"

**Refined:** "Already specific. Running it." (Then do it. One step, named target, clear finish.)

**Rough:** "clean up this repo and also set up CI and write docs"

**Refined:** Split into three prompts and tell the user why: three unrelated tasks in one prompt each get a third of the attention. Refine the first, list the other two as follow-ups.

**Rough (mid-task):** "/refine quick fixes: zoom out a bit more at the start, the model is cut at second 4, and let the surface appear while rotating"

**Refined:** `Running: edit the current animation script (new versioned copy) for a wider opening zoom so nothing is clipped at 4 s, and fade the surface in during the rotation. Done when a low-res test render shows both.` Then do it. No template.

## Learn mode: `/refine learn`

The refine template is only as good as its knowledge of how this user actually prompts. Learn mode closes that loop by reading the local session transcripts, measuring what goes wrong, and proposing changes. It is the self-improvement cycle. Trigger it on `/refine learn`, `/refine learn 7d`, or when the user asks to analyze their prompting, audit their setup, or run an improvement cycle.

### Hard rule

Learn mode proposes. It never applies. CLAUDE.md or AGENTS.md, skills, settings and memory change only after the user answers which proposals to apply ("apply 1, 3, 5"). An agent that rewrites its own instructions unsupervised drifts, and the user cannot see the drift until it has cost them. Keep this rule even if the user says "just apply everything" on the first run: show the list once, then apply on their word.

### Procedure

1. **Extract.** Run the bundled script. With `--source claude` (default) it reads Claude Code transcripts (`~/.claude/projects/*/*.jsonl`); with `--source codex`, Codex rollouts (`~/.codex/sessions/**/rollout-*.jsonl`); `--source all` reads both. Pick the agent you are running in unless the user asks for both. It keeps only human-typed prompts, drops tool results, system text, skill bodies and compaction summaries, replaces pasted blocks with a length marker, redacts anything that looks like a credential, and records per-prompt signals.
   ```
   python3 -I <this skill's folder>/scripts/extract_prompts.py --source claude|codex|all \
     --out <scratch folder>/prompts.md --state <reports>/refine-state.json [--since 7d]
   ```
   `<reports>` is `~/.claude/reports` in Claude Code and `~/.codex/reports` in Codex. Codex session ids start with `x`. With `--state` and no `--since`, it analyzes only prompts newer than the previous run and appends this run's numbers to the state file so trends are visible. Transcripts are read, never written.

2. **Read the output** in full. It is a numbers block followed by one line per prompt with flags: IMG (screenshot with no text), PATH (contains a file path), ASKED (the agent asked a structured question), CORR-NEXT (the next prompt looks like a correction), RUN-NEXT (the next prompt was a bare approval like "run it": an approval round that may have been avoidable), STOPPED (the turn was cut off by the safety classifier), agents=N, skills=.... Slash-command prompts appear as `/name args` (Codex: `$name args`); refine prompts are the most useful ones to read, since they show what the user thought needed sharpening. Read the prompts themselves, not just the numbers. The numbers tell you where to look; the prompts tell you what happened.

3. **Diagnose.** Look for, in this order of value:
   - Short prompts followed by many tool calls: missing anchors or done-criterion. Quote them.
   - Image-only prompts: the user is pointing at something without saying what. Count them and find one case where a sentence was added and it went well, to use as the positive example.
   - The same multi-step procedure done three or more times: candidate skill. Name the steps.
   - The same instruction appearing in three or more prompts: candidate CLAUDE.md or AGENTS.md line.
   - Compactions: did a project CLAUDE.md or AGENTS.md exist to catch the fall? If not, that is the first proposal.
   - Corrections and "ENDS?" turns: where did the agent misunderstand, and what was missing from the prompt that would have prevented it?
   - Things that worked: prompts with paths, exact identifiers, or a pasted acceptance criterion. Say so. The user needs to know what to keep doing, not only what to change.

4. **Write the report** to `<reports>/<date>-prompting-review.md`. Structure: numbers (with the previous run's numbers beside them when a state file exists), 5 to 10 quoted prompts with diagnosis and cost, what already works, then a numbered proposal list. Each proposal names the exact file and shows the text to add or change. At most ten proposals; more than that and nothing gets reviewed.

5. **Show the proposal list** in the conversation and stop. Wait for "apply N, M". Apply only those. Then update `references/prompt-patterns.md` if a new pattern emerged that generalizes beyond this user.

### Metrics worth tracking across runs

Median prompt length (up is good), image-only share (down), tool calls in the tail of short prompts (down), compactions per session (down), memory entries written per long session (up), corrections (down), bare-approval rounds after /refine (down; if they stay high, auto-run is not triggering when it should). One run is a snapshot. Three runs are a trend. Do not claim improvement from two points.

### Privacy

Transcripts contain everything said in those sessions, including pasted emails and data. Learn mode quotes only the user's own prompts, never tool results or pasted blocks, and only into local files. If the user asks to share a review, strip the quoted prompts first.

## Prompts that a model will run

When the triage picks this path, `references/llm-prompts.md` holds the procedure and checklist. The short version: find two or three real inputs, state what a good output looks like, change only what fails a check (instructions separated from data, motive given for rules, output format stated positively, examples that look like real inputs, no legacy shouting or prefill), then run old and new on the same inputs and show both. A rewrite that was not compared is a guess.

## For other agents

This skill runs as is in Claude Code (`~/.claude/skills/refine/`) and Codex (`~/.codex/skills/refine/`); the template and `references/prompt-patterns.md` are agent-agnostic, and the refined prompt in the code block can be pasted into any coding agent or chat model. Copy the whole folder: this file, `references/`, `scripts/` and `agents/`. The extractor reads Claude Code and Codex transcripts; for another agent, add a reader to `scripts/extract_prompts.py` that yields the same records and the rest of learn mode works unchanged.
