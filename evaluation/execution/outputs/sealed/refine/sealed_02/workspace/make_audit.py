"""Reproduce the board snapshot using README.md and notes/*.md rules."""

import csv
from datetime import datetime
import json
from pathlib import Path
import sys


SOURCES = ["registrations.csv", "sessions.csv", "notes/rules.md", "notes/waivers.md"]
# Full waivers transcribed from notes/waivers.md; no other waivers apply.
WAIVERS = {"r4": "2026-05-12T12:00", "r2": "2026-05-13T08:00"}


def snapshot(root, cutoff):
    datetime.strptime(cutoff, "%Y-%m-%dT%H:%M")
    root = Path(root)
    with (root / "sessions.csv").open(encoding="utf-8", newline="") as stream:
        sessions = {row["session"]: row for row in csv.DictReader(stream)}
    latest = {}
    with (root / "registrations.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            identifier = row["registration_id"]
            if row["updated"] <= cutoff and (
                    identifier not in latest or row["updated"] > latest[identifier]["updated"]):
                latest[identifier] = row

    totals = {name: {"session": name, "confirmed": 0, "waitlisted": 0,
                     "remaining_seats": int(info["capacity"]), "fees_due_cents": 0}
              for name, info in sessions.items()}
    details = []
    for identifier, row in sorted(latest.items()):
        group = totals[row["session"]]
        status = row["status"]
        waived = identifier in WAIVERS and WAIVERS[identifier] <= cutoff
        due = 0
        if status == "confirmed":
            group["confirmed"] += 1
            group["remaining_seats"] -= 1
            if not waived:
                due = max(0, int(sessions[row["session"]]["fee_cents"]) - int(row["paid_cents"]))
            group["fees_due_cents"] += due
        elif status == "waitlisted":
            group["waitlisted"] += 1
        details.append(f"| {identifier} | {row['updated']} | {row['session']} | {status} | "
                       f"{row['paid_cents']} | {'yes' if waived else 'no'} | {due} |")

    audit = {"cutoff": cutoff, "sessions": [totals[name] for name in sorted(totals)],
             "total_fees_due_cents": sum(row["fees_due_cents"] for row in totals.values()),
             "evidence": SOURCES}
    lines = ["# Workshop board snapshot", "", f"Cutoff: **{cutoff}**, inclusive, on the input local clock.", "",
             "| Session | Confirmed | Waitlisted | Remaining seats | Fees due (cents) |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for row in audit["sessions"]:
        lines.append(f"| {row['session']} | {row['confirmed']} | {row['waitlisted']} | "
                     f"{row['remaining_seats']} | {row['fees_due_cents']} |")
    lines += ["", f"**Total fees due: {audit['total_fees_due_cents']} cents.**", "",
              "For each registration, only the latest row at or before the cutoff counts. Later rows are excluded. "
              "Confirmed registrations occupy seats; waitlisted registrations are counted separately; cancellations contribute nothing. "
              "Remaining seats equal capacity minus confirmed, retaining negative results if oversubscribed.", "",
              "Fees apply only to confirmed registrations. Subtract the chosen row's cumulative payment once and floor the balance at zero. "
              "A full waiver overrides the fee only when effective at or before the cutoff; waivers never change seat counts.", "",
              "| Registration | Selected update | Session | Status | Cumulative paid (cents) | Waiver effective | Due (cents) |",
              "| --- | --- | --- | --- | ---: | --- | ---: |", *details, "",
              "Evidence: " + ", ".join(f"`{source}`" for source in SOURCES) + ". "
              "`sessions.csv` supplies capacities and fees; `registrations.csv` supplies dated history; "
              "`notes/rules.md` governs snapshot selection and accounting; `notes/waivers.md` overrides fees on its effective dates. "
              "The output schema follows `README.md`.", ""]
    return audit, "\n".join(lines)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    audit, note = snapshot(root, sys.argv[1])
    (root / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    (root / "board_note.md").write_text(note, encoding="utf-8")
