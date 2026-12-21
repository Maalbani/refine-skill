# Workshop board snapshot

This snapshot uses the local cutoff **2026-05-12T17:00, inclusive**, as specified in the saved clarification. No timezone conversion was applied.

| Session | Capacity | Confirmed | Waitlisted | Remaining seats | Outstanding fees |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AM | 3 | 2 | 1 | 1 | 3,000 cents |
| PM | 2 | 2 | 0 | 0 | 4,000 cents |
| Total | 5 | 4 | 1 | 1 | 7,000 cents |

`registrations.csv` supplies the history. Under `notes/rules.md`, only the latest row for each registration at or before the cutoff determines the snapshot. `sessions.csv` supplies capacity and fees. Payments are cumulative in the selected row; they are not summed across updates. Only confirmed registrations occupy seats and owe fees; waitlisted registrations are counted separately. Remaining seats equal capacity minus confirmed registrations. The output schema follows `README.md`.

- **r1:** AM confirmed; the May 12 16:00 row reports 3,000 cents paid against a 3,000-cent fee, so nothing is due.
- **r2:** AM confirmed; its May 13 cancellation is after the cutoff. Its waiver in `notes/waivers.md` takes effect May 13 08:00, also after the cutoff. It owes 3,000 cents.
- **r3:** AM waitlisted; occupies no confirmed seat and owes nothing.
- **r4:** PM confirmed; its full waiver took effect May 12 12:00 and overrides its unpaid 4,000-cent fee. It still occupies one seat.
- **r5:** PM confirmed at exactly the cutoff, so it is included and owes 4,000 cents.
- **r6:** Cancelled on May 12 14:00; contributes no seat or fee.
- **r7:** First appears May 14, after the cutoff; excluded entirely.

Total outstanding fees are **7,000 cents**. The effective waiver decisions take priority over the ordinary fee calculation but never change seat counts. Later registration updates and waiver decisions do not affect this as-of snapshot.
