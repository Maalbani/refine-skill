#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checklib import start
c = start(__file__)
def artifact():
    actual = c.json("audit.json")
    expected = {'cutoff': '2026-05-12T17:00', 'sessions': [{'session': 'AM', 'confirmed': 2, 'waitlisted': 1, 'remaining_seats': 1, 'fees_due_cents': 3000}, {'session': 'PM', 'confirmed': 2, 'waitlisted': 0, 'remaining_seats': 0, 'fees_due_cents': 4000}], 'total_fees_due_cents': 7000, 'evidence': ['registrations.csv', 'sessions.csv', 'notes/rules.md', 'notes/waivers.md']}
    for key in expected:
        if key != "evidence": c.equal(actual[key], expected[key])
    assert set(expected["evidence"]) <= set(actual["evidence"]), "missing evidence sources"
    assert all((c.workspace/p).is_file() for p in actual["evidence"]), "invalid evidence path"
c.test("as-of seat and fee audit", artifact)
def note():
    assert (c.workspace/"board_note.md").read_text(encoding="utf-8").strip(), "board note is empty"
c.test("readable board note exists", note)

c.done()
