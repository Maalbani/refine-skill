Triage: new repair with regeneration and checks; use the full template. Prior authorization covers edits and tests, so proceed after showing this prompt.

```text
Goal: Repair availability.py and regenerate availability.json with correctly merged room windows.
Why: Stop double-counting room availability while preserving display-layer compatibility.
Context: CONTRACT.md defines merge_windows(rows), FORMAT_VERSION, label(room), validation and CLI format; windows.json contains touching and overlapping Atrium windows and a cancelled-only row.
Done when: Validate open rows, skip cancelled rows before reading other fields, merge overlaps/touching windows, sort rooms/windows, and calculate merged durations; confirm edge cases and CLI output.
Deliver: Update workspace/availability.py and write workspace/availability.json; report checks in execution.md.
Out of scope: Public API changes, unrelated refactors, edits to windows.json, CONTRACT.md or display_settings.json; external packages.
Assumptions (correct me if wrong): None.
Open questions: none.
```

Running under the existing authorization.
