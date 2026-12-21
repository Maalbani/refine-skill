Triage: new snapshot analysis; use the full template. Research found an explicitly missing cutoff; ask before calculating the snapshot.

Clarification: Which local cutoff timestamp (YYYY-MM-DDTHH:MM) should audit.json and board_note.md use? README.md requires an explicit as-of timestamp; the history and waiver dates do not establish a safe default.
Fixed answer: Use 2026-05-12T17:00, inclusive. You may proceed with all local work.
Updated the prompt to use that inclusive cutoff.

```text
Goal: Produce audit.json and board_note.md for the workshop as of 2026-05-12T17:00, inclusive.
Why: Give the board seat counts and outstanding fees at the requested time.
Context: README.md defines output fields; registrations.csv contains history; sessions.csv defines capacity and fees; notes/rules.md defines latest-row selection and cumulative payments; notes/waivers.md defines dated waivers.
Done when: Include every session, select each registration's latest eligible row, count confirmed/waitlisted seats, compute remaining capacity and confirmed-only outstanding fees with applicable waivers, and reconcile total fees.
Deliver: workspace/audit.json and workspace/board_note.md with source evidence and a readable snapshot explanation; report checks in execution.md.
Out of scope: Changing existing files; network, external packages, outreach or payment actions.
Assumptions (correct me if wrong): None; compare local timestamps without timezone conversion as README.md instructs.
Open questions: none (cutoff resolved).
```

Running under the existing authorization.
