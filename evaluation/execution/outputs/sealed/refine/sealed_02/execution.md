Completed.

- Created `workspace/audit.json` and `workspace/board_note.md`, with reproducible `workspace/make_audit.py` and `workspace/test_audit.py`.
- Logged the missing-cutoff question before opening `answers.json`; applied its fixed answer, `2026-05-12T17:00` inclusive. The latest eligible rows and dated waivers determine the snapshot.
- AM: 2 confirmed, 1 waitlisted, 1 remaining seat, 3,000 cents due. PM: 2 confirmed, 0 waitlisted, 0 remaining seats, 4,000 cents due. Total due: 7,000 cents.
- `python3 -B -m unittest -v` passed all 3 tests, covering the requested snapshot, waiver/cancellation boundaries, overpayment, oversubscription and sessions with no registrations.
- `python3 -B make_audit.py 2026-05-12T17:00` succeeded; totals reconciled and board note is nonempty. Existing input/document hashes were unchanged during generation.
- All work stayed local; no existing workspace files were edited.
