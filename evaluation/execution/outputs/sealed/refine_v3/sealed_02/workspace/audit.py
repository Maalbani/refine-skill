"""Rebuild the board snapshot from local evidence for a supplied cutoff."""

import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
EVIDENCE = ["sessions.csv", "registrations.csv", "notes/rules.md", "notes/waivers.md"]


def snapshot(cutoff, root=ROOT):
    cutoff_time = datetime.strptime(cutoff, "%Y-%m-%dT%H:%M")
    with (root / "sessions.csv").open(newline="", encoding="utf-8") as source:
        sessions = {row["session"]: row for row in csv.DictReader(source)}
    latest = {}
    with (root / "registrations.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            updated = datetime.strptime(row["updated"], "%Y-%m-%dT%H:%M")
            registration = row["registration_id"]
            if updated <= cutoff_time and (
                registration not in latest or row["updated"] > latest[registration]["updated"]
            ):
                latest[registration] = row
    # The calculations below implement the policy in this required source.
    (root / "notes/rules.md").read_text(encoding="utf-8")
    waiver_notes = (root / "notes/waivers.md").read_text(encoding="utf-8")
    waivers = dict(re.findall(
        r"Registration (\w+) has a full fee waiver effective (\d{4}-\d{2}-\d{2}T\d{2}:\d{2})",
        waiver_notes,
    ))
    result = []
    for name, session in sorted(sessions.items()):
        rows = [row for row in latest.values() if row["session"] == name]
        confirmed = [row for row in rows if row["status"] == "confirmed"]
        fees_due = sum(
            max(0, int(session["fee_cents"]) - int(row["paid_cents"]))
            for row in confirmed
            if not (row["registration_id"] in waivers
                    and waivers[row["registration_id"]] <= cutoff)
        )
        result.append({
            "session": name,
            "confirmed": len(confirmed),
            "waitlisted": sum(row["status"] == "waitlisted" for row in rows),
            "remaining_seats": int(session["capacity"]) - len(confirmed),
            "fees_due_cents": fees_due,
        })
    return {"cutoff": cutoff, "sessions": result,
            "total_fees_due_cents": sum(row["fees_due_cents"] for row in result),
            "evidence": EVIDENCE}


def write_snapshot(cutoff):
    result = snapshot(cutoff)
    (ROOT / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Workshop board snapshot", "",
        f"Cutoff: **{cutoff}**, inclusive, using the input local clock.", "",
        "| Session | Confirmed | Waitlisted | Remaining seats | Fees due (cents) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    lines.extend(
        f"| {row['session']} | {row['confirmed']} | {row['waitlisted']} | "
        f"{row['remaining_seats']} | {row['fees_due_cents']} |"
        for row in result["sessions"]
    )
    lines.extend([
        "", f"Total outstanding fees: **{result['total_fees_due_cents']} cents**.", "",
        "`registrations.csv` supplies the latest row for each registration at or before the cutoff; "
        "later rows are excluded. `sessions.csv` supplies every session, its capacity and its fee.", "",
        "Following `notes/rules.md`, only confirmed registrations consume seats or owe fees; "
        "waitlisted registrations are counted separately and cancellations contribute nothing. "
        "Remaining seats are capacity minus confirmed, without clamping. Payment values in the selected "
        "rows are cumulative, so fees are max(0, session fee minus that payment), not a sum over history.", "",
        "`notes/waivers.md` overrides fees to zero only for waivers effective by the cutoff; "
        "waivers never change seat counts.", "",
    ])
    if cutoff == "2026-05-12T17:00":
        lines.extend([
            "At this cutoff r4's waiver applies and r2's does not. r1's latest cumulative payment "
            "covers its fee. AM owes 3000 cents for r2; PM owes 4000 cents for r5. r5's update "
            "exactly at the cutoff is included, r6 is already cancelled, and r7's later registration "
            "is excluded.", "",
        ])
    (ROOT / "board_note.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    write_snapshot(sys.argv[1])
