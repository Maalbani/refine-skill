# Learn mode


The refine template is only as good as its knowledge of how this user actually prompts. Learn mode closes that loop by reading the local session transcripts, measuring what goes wrong, and proposing changes. It is the self-improvement cycle. Trigger it on `/refine learn`, `/refine learn 7d`, or when the user asks to analyze their prompting, audit their setup, or run an improvement cycle.

### Hard rule

Learn mode proposes. It never applies. CLAUDE.md, skills, settings and memory change only after the user answers which proposals to apply ("apply 1, 3, 5"). An agent that rewrites its own instructions unsupervised drifts, and the user cannot see the drift until it has cost them. Keep this rule even if the user says "just apply everything" on the first run: show the list once, then apply on their word.

### Procedure

1. **Extract.** Run the bundled script. It reads `~/.claude/projects/*/*.jsonl`, keeps only human-typed prompts, drops tool results, system text, skill bodies and compaction summaries, replaces pasted blocks with a length marker, masks selected credential-like patterns (not a complete privacy filter), and records per-prompt signals.
   ```
   python3 -I ~/.claude/skills/refine/scripts/extract_prompts.py \
     --out <scratchpad>/prompts.md --state ~/.claude/reports/refine-state.json [--since 7d]
   ```
   With `--state` and no `--since`, it analyzes only prompts newer than the previous run and appends this run's numbers to the state file so trends are visible. Transcripts are read, never written.

2. **Read the numbers and a bounded sample first:** prioritize corrections, expensive short requests, and successful examples. Expand only when the diagnosis needs it or the user requests a full audit; do not load an entire large corpus by default. It is a numbers block followed by one line per prompt with flags: IMG (screenshot with no text), PATH (contains a file path), ASKED (Claude asked a structured question), CORR-NEXT (the next prompt looks like a correction), RUN-NEXT (the next prompt was a bare approval like "run it": an approval round that may have been avoidable), STOPPED (the turn was cut off by the safety classifier), agents=N, skills=.... Slash-command prompts appear as `/name args`; `/refine` prompts are the most useful ones to read, since they show what the user thought needed sharpening. Read the prompts themselves, not just the numbers. The numbers tell you where to look; the prompts tell you what happened.

3. **Diagnose.** Look for, in this order of value:
   - Short prompts followed by many tool calls: missing anchors or done-criterion. Quote them.
   - Image-only prompts: the user is pointing at something without saying what. Count them and find one case where a sentence was added and it went well, to use as the positive example.
   - The same multi-step procedure done three or more times: candidate skill. Name the steps.
   - The same instruction appearing in three or more prompts: candidate CLAUDE.md line.
   - Compactions: did a project CLAUDE.md exist to catch the fall? If not, that is the first proposal.
   - Corrections and "ENDS?" turns: where did Claude misunderstand, and what was missing from the prompt that would have prevented it?
   - Things that worked: prompts with paths, exact identifiers, or a pasted acceptance criterion. Say so. The user needs to know what to keep doing, not only what to change.

4. **Write the report** to `~/.claude/reports/<date>-prompting-review.md`. Structure: numbers (with the previous run's numbers beside them when a state file exists), 5 to 10 quoted prompts with diagnosis and cost, what already works, then a numbered proposal list. Each proposal names the exact file and shows the text to add or change. At most ten proposals; more than that and nothing gets reviewed.

5. **Show the proposal list** in the conversation and stop. Wait for "apply N, M". Apply only those. Then update `references/prompt-patterns.md` if a new pattern emerged that generalizes beyond this user.

### Metrics worth tracking across runs

Track task completion, correction rounds, repeated approvals, and measured tool/token usage when available. Prompt length, image-only share and compactions are diagnostic signals, not goals to maximize or minimize on their own. Normalize comparisons for task mix and report sample size; a later user request may add scope rather than correct an error. Small changes across a few runs do not establish improvement.

### Privacy

Transcripts contain everything said in those sessions, including pasted emails and data. Learn mode quotes only the user's own prompts, never tool results or pasted blocks, and only into local files. If the user asks to share a review, strip the quoted prompts first.


The extractor runs locally; the assistant reads its report through the normal client/provider workflow. Review reports before sharing. Preserve raw transcripts and make configuration changes only for the proposals the user approves.
