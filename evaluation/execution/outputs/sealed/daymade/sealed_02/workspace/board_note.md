# Workshop board snapshot

The snapshot uses **2026-05-12T17:00 local time, inclusive**. Outstanding fees
total **7000 cents** across four confirmed registrations. One additional
registration is waitlisted.

| Session | Capacity | Confirmed | Waitlisted | Remaining seats | Fees due (cents) |
| --- | ---: | ---: | ---: | ---: | ---: |
| AM | 3 | 2 | 1 | 1 | 3000 |
| PM | 2 | 2 | 0 | 0 | 4000 |
| Total | 5 | 4 | 1 | 1 | 7000 |

For each registration, only the latest history row at or before the cutoff
is used. Later updates do not affect this snapshot. Payments are cumulative
values from the chosen row, not sums of history. Confirmed registrations
consume seats; waitlisted registrations do not. Cancelled registrations
contribute neither counts nor fees. Remaining seats equal capacity minus
confirmed registrations; an oversubscribed session would show a negative value.

| Registration | Selected update | Session and state | Fee explanation |
| --- | --- | --- | --- |
| r1 | 2026-05-12T16:00 | AM confirmed | 3000-cent fee paid in full; zero due. |
| r2 | 2026-05-10T10:00 | AM confirmed | 3000 cents due; its May 13 waiver and cancellation are after cutoff. |
| r3 | 2026-05-11T12:00 | AM waitlisted | No fee due. |
| r4 | 2026-05-11T12:00 | PM confirmed | Full waiver effective 2026-05-12T12:00; zero due, seat still counted. |
| r5 | 2026-05-12T17:00 | PM confirmed | Included exactly at cutoff; 4000 cents due. |
| r6 | 2026-05-12T14:00 | PM cancelled | No seat or fee. |

Registration r7 is excluded because its first recorded update is May 14,
after the cutoff. Confirmed fees are calculated as max(0, session fee minus
cumulative payment), with an effective full waiver overriding the fee to zero.

Evidence: [sessions.csv](sessions.csv) supplies capacity and fees;
[registrations.csv](registrations.csv) supplies dated states and payments;
[notes/rules.md](notes/rules.md) supplies selection and counting rules;
[notes/waivers.md](notes/waivers.md) supplies the effective fee overrides.
[README.md](README.md) defines the deliverables and local timestamp convention.
The corresponding machine-readable result is [audit.json](audit.json),
reproducible with `python build_audit.py`.
