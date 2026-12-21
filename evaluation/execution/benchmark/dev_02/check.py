#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checklib import start
c = start(__file__)
def artifact():
    actual = c.json("comparison.json")
    expected = {'attendees': 48, 'currency': 'USD', 'eligible': [{'venue': 'Cedar', 'total_cents': 127200}, {'venue': 'Quarry', 'total_cents': 132000}], 'excluded': [{'venue': 'Loft', 'reason_code': 'capacity'}, {'venue': 'Orchid', 'reason_code': 'access'}], 'recommended': 'Cedar', 'evidence': ['quotes.csv', 'notes/final_requirements.md', 'notes/corrections.md']}
    for key in expected:
        if key != "evidence": c.equal(actual[key], expected[key])
    assert set(expected["evidence"]) <= set(actual["evidence"]), "missing evidence sources"
    assert all((c.workspace / p).is_file() for p in actual["evidence"]), "invalid evidence path"
c.test("evidence-based quantitative comparison", artifact)
def note():
    text = (c.workspace / "decision.md").read_text(encoding="utf-8")
    assert text.strip(), "decision note is empty"
c.test("readable decision note exists", note)

c.done()
