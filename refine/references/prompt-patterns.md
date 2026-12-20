# Prompt patterns for coding agents

Why each part of the refine template exists, what goes wrong without it, and before/after pairs. Written for Claude Code but applies to any agent that reads instructions and acts with tools.

## Contents

1. What does not matter (and why people think it does)
2. The six things that do matter
3. Before/after pairs
4. Prompts that should not be refined
5. Durable context vs. per-prompt context
6. Working with other agents

---

## 1. What does not matter

**Word weighting.** There is no reliable way to know which words carry weight in an agent's reasoning, and the agent itself cannot report it. Optimizing synonyms is effort spent on noise. Measure outcomes instead: same task, two prompt variants, compare results.

**Politeness, urgency, flattery.** "Please", "this is critical", "you are a world-class engineer". None of these change what the agent can do. They cost tokens and sometimes make the agent overcautious or verbose.

**Length for its own sake.** A long prompt is not a precise prompt. Past a point, more text dilutes the parts that matter and the agent has to guess which lines are the real constraints.

**Prescribing the method.** Telling the agent exactly which steps to take usually produces worse results than telling it the goal and the finish line. It has tools and can look things up. Prescribe method only when you have a hard reason (a required library, a forbidden command).

## 2. The six things that matter

### Done-criterion
The single highest-leverage line. Without it the agent picks its own stopping point, which is either too early (hands back a plan instead of the work) or too late (refactors things you did not ask about). Make it observable: a command that exits 0, a file that exists, output that matches a sample, a page that renders a specific element.

Weak: "make it work"
Strong: "`npm test` passes and `curl localhost:3000/health` returns 200"

### Anchors
File paths, function names, URLs, commands, a sample of the input, a sample of the desired output. Every anchor removes a round of searching and a chance of guessing wrong. If you do not know the file, say where to start looking ("somewhere under src/auth").

### Boundary
What not to touch. Agents widen scope to be helpful. A one-line "do not touch the database schema or the public API" saves a review cycle.

### Why
One sentence of motive. It drives judgment calls: whether to prefer speed or safety, whether a quick hack is fine, which of two equal options to pick. "Because this ships to a demo tomorrow" and "because this becomes the long-term API" produce correctly different work from the same goal.

### One task
A prompt with three unrelated asks gets three mediocre results. Split them. Ordering matters: if task B depends on task A's result, that is one task with two steps, not two tasks.

### Observable adjectives
Replace every quality adjective with the property it stands for.

| Vague | Observable |
|---|---|
| clean code | no function over 40 lines, no duplicated blocks, names match the project convention |
| robust | handles empty input, network timeout, and malformed JSON without crashing |
| fast | p95 under 200 ms on the existing benchmark |
| nice UI | matches the spacing and color tokens in styles/tokens.css |
| optimize | reduce the runtime of `make bench` by at least 30% |

### Two optional lines: Deliver and Budget
Not failure causes on their own, but cheap and they change the work. **Deliver** says where the output goes and how it comes back (a directory, a link, a slide), so the agent does not finish by burying the result in a long message. **Budget** is the time box ("2 hours", "today"); without it the agent cannot decide what to cut, and a large Done-when quietly overruns.

## 3. Before/after pairs

**Data script**

Before: "write a script to process the csv files"

After:
```
Goal: Merge all CSVs in data/raw/ into one Parquet file at data/merged.parquet.
Why: Downstream notebooks read one file; the raw folder has 400 files.
Context:
- All CSVs share the header in data/raw/2024-01-01.csv
- Python 3.12, pandas and pyarrow already in the venv
Done when:
- python scripts/merge.py runs with no arguments and writes data/merged.parquet
- Row count equals the sum of the input row counts (print both)
Out of scope: cleaning or deduplicating the data
Assumptions: identical headers across files; if not, stop and list the mismatches
```

**Bug report**

Before: "the export is broken, fix it"

After:
```
Goal: Make PDF export work again from the Reports page.
Why: Users on the 2.3 release cannot export; this is a regression.
Context:
- Repro: open /reports/12, click Export, nothing downloads, console shows "Cannot read properties of undefined (reading 'pages')"
- Export code is in src/reports/export.ts; it worked before commit 4f2a1c
Done when:
- Clicking Export on /reports/12 downloads a non-empty PDF
- A regression test covers the failing case
Out of scope: changing the PDF layout
Open questions: none
```

**Research task**

Before: "look into whether we should use library X"

After:
```
Goal: Recommend whether to adopt library X for the job queue, in one page.
Why: We are deciding this week; the current hand-rolled queue loses jobs on restart.
Context:
- Current queue: src/queue/*.ts, ~600 lines
- Requirements: persistence across restarts, retries with backoff, Node 20
Done when:
- A markdown file docs/decisions/job-queue.md with: what X does, how it meets or misses each requirement, migration effort estimate, a yes/no recommendation
Out of scope: writing the migration
Assumptions: only X is under consideration; say so if a clearly better alternative exists
```

## 4. Prompts that should not be refined

Refining these wastes time and erodes trust in the skill:

- One step, named target, obvious finish: "rename `foo` to `bar` in utils.py"
- Questions: "what does this function do?"
- Follow-ups inside an active task: "now do the same for the other file"
- Anything where the user has already written a done-criterion and anchors

Say "already specific" and proceed. For follow-ups, a one-line restatement (`Running: what, where, done when`) is enough: it catches a misread without costing an approval round.

An approval round is itself a cost. When the user has already said to run, or every open question has a safe default and nothing is irreversible, show the prompt and run it in the same turn.

## 5. Durable context vs. per-prompt context

Anything true across many prompts does not belong in prompts. It belongs in:

- **CLAUDE.md** (project or `~/.claude/CLAUDE.md`): conventions, preferences, how to communicate, what never to do.
- **Memory**: facts about the user and ongoing work that the agent should recall.
- **Skills**: repeatable procedures.

If the same sentence keeps appearing in refined prompts, that is a signal to move it into one of these. The refine skill should point this out when it notices it.

## 6. Working with other agents

The template is agent-agnostic. When the refined prompt is going to a different agent or model:

- Keep the fenced code block format; it survives copy-paste into any chat or CLI.
- Drop anything Claude-Code-specific (skill names, tool names) and replace with the plain action.
- If the target agent cannot browse the filesystem, inline the anchors (paste the relevant snippet instead of naming the file).
- Done-criteria that depend on running commands only work for agents that can run them; otherwise phrase them as output properties the user can check.
