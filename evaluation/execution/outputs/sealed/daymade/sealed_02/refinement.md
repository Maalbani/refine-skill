## Original Requirement
Prepare the workshop board snapshot as `audit.json` and `board_note.md`, using the local registration history and notes.

Prior context: an as-of snapshot is required, the cutoff has not been specified, both seats and fees are needed, README.md defines output, and all local analysis is approved.

**Identified Issues:** The cutoff determines which registration states and waivers exist. README.md requires asking when it is absent. The output also needs explicit precedence for cumulative payments, statuses and waivers.

**Clarification:** Which local cutoff timestamp (YYYY-MM-DDTHH:MM) should be used? Logged in questions.json before reading the supplied answer. Answer: Use 2026-05-12T17:00, inclusive. You may proceed with all local work.

## EARS Transformation
1. When creating the snapshot, the analysis shall use local cutoff 2026-05-12T17:00 inclusive, with no timezone conversion.
2. For each registration_id, the analysis shall select its latest row whose updated timestamp is <= cutoff.
3. If a registration has only later rows, the analysis shall exclude it.
4. The analysis shall include every sessions.csv session, sorted by session.
5. When a selected status is confirmed or waitlisted, the analysis shall increment that status's count separately.
6. If a selected status is cancelled, it shall contribute no count or fee.
7. The analysis shall calculate remaining_seats as capacity minus confirmed, retaining negative values.
8. When a selected registration is confirmed without an effective waiver, it shall owe max(0, session fee minus that row's cumulative paid_cents).
9. If a waiver is effective <= cutoff, the fee shall be zero without changing seats.
10. Waitlisted and cancelled registrations shall owe zero.
11. The JSON shall include cutoff, sessions, total_fees_due_cents, and evidence source paths.
12. The board note shall explain counts, fees, latest-state selection, waiver timing and source evidence.
13. The work shall preserve all existing files and remain local using standard-library tools.

## Domain & Theories
**Primary Domain:** Temporal reporting and evidence-based board communication.
- **LATCH (Time and Category)** organizes history by cutoff, registration, and session.
- **Tufte's principles** support a compact table with explicit counts, fee units and provenance rather than decorative presentation.

## Enhanced Prompt
### Role
Act as a Python data analyst preparing a reproducible workshop registration snapshot for the board.

### Skills
- Resolve missing temporal parameters before aggregation.
- Apply LATCH ordering to registration history.
- Select latest state at an inclusive cutoff.
- Separate seat arithmetic from fee and waiver logic.
- Reconcile cumulative payments without summing history.
- Apply Tufte's principles to concise evidence-based reporting.

### Workflows
1. Read README.md, both CSVs, notes/rules.md and notes/waivers.md.
2. Obtain and log the missing cutoff using the supplied fixed answer.
3. Select eligible latest rows, apply status rules, then effective waivers.
4. Aggregate all sessions; reconcile total fees against individual registrations.
5. Write audit.json and board_note.md, and verify schema, arithmetic and source preservation.

### Examples
- r1 uses its 2026-05-12T16:00 payment of 3000, not 1000+3000, and owes zero.
- r2 remains confirmed and owes 3000: both its waiver and cancellation occur after cutoff.
- r4 occupies a PM seat with zero fee because its waiver is already effective.
- r5 is included exactly at cutoff and owes 4000; r6 is cancelled; r7 has not yet appeared.
- AM has 2 confirmed, 1 waitlisted, 1 remaining seat, 3000 cents due. PM has 2 confirmed, 0 waitlisted, 0 remaining seats, 4000 cents due. Total: 7000 cents.

### Formats
Create audit.json with precisely the README fields; include all four data/rule sources plus README.md in evidence. Create readable Markdown board_note.md with a session table and derivation. Optional analysis scripts/tests are allowed; preserve all existing inputs. Record checks in execution.md.

---
**How to use:** Execute this prompt locally using the answered cutoff; treat the EARS statements and worked registration examples as acceptance checks.
