"""Reproduce the approved local snapshot using README.md and the notes."""

import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
CUTOFF = "2026-05-12T17:00"
EVIDENCE = ["README.md", "sessions.csv", "registrations.csv", "notes/rules.md", "notes/waivers.md"]


def snapshot(cutoff):
    with (ROOT / "sessions.csv").open(encoding="utf-8", newline="") as source:
        sessions = {row["session"]: row for row in csv.DictReader(source)}
    latest = {}
    with (ROOT / "registrations.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            key = row["registration_id"]
            if row["updated"] <= cutoff and (
                key not in latest or row["updated"] > latest[key]["updated"]
            ):
                latest[key] = row

    # The rule implementation below follows notes/rules.md; waiver dates are
    # extracted from the source decisions rather than embedded in fee logic.
    waiver_text = (ROOT / "notes/waivers.md").read_text(encoding="utf-8")
    waiver_dates = dict(re.findall(
        r"Registration (\w+) has a full fee waiver effective (\d{4}-\d{2}-\d{2}T\d{2}:\d{2})",
        waiver_text,
    ))
    result = []
    for name, spec in sorted(sessions.items()):
        confirmed = waitlisted = due = 0
        for key, row in latest.items():
            if row["session"] != name:
                continue
            if row["status"] == "confirmed":
                confirmed += 1
                if key not in waiver_dates or waiver_dates[key] > cutoff:
                    due += max(0, int(spec["fee_cents"]) - int(row["paid_cents"]))
            elif row["status"] == "waitlisted":
                waitlisted += 1
        result.append({
            "session": name,
            "confirmed": confirmed,
            "waitlisted": waitlisted,
            "remaining_seats": int(spec["capacity"]) - confirmed,
            "fees_due_cents": due,
        })
    return {
        "cutoff": cutoff,
        "sessions": result,
        "total_fees_due_cents": sum(row["fees_due_cents"] for row in result),
        "evidence": EVIDENCE,
    }


if __name__ == "__main__":
    audit = snapshot(CUTOFF)
    (ROOT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
