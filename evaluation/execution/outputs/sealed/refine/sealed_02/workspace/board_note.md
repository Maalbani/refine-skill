# Workshop board snapshot

Cutoff: **2026-05-12T17:00**, inclusive, on the input local clock.

| Session | Confirmed | Waitlisted | Remaining seats | Fees due (cents) |
| --- | ---: | ---: | ---: | ---: |
| AM | 2 | 1 | 1 | 3000 |
| PM | 2 | 0 | 0 | 4000 |

**Total fees due: 7000 cents.**

For each registration, only the latest row at or before the cutoff counts. Later rows are excluded. Confirmed registrations occupy seats; waitlisted registrations are counted separately; cancellations contribute nothing. Remaining seats equal capacity minus confirmed, retaining negative results if oversubscribed.

Fees apply only to confirmed registrations. Subtract the chosen row's cumulative payment once and floor the balance at zero. A full waiver overrides the fee only when effective at or before the cutoff; waivers never change seat counts.

| Registration | Selected update | Session | Status | Cumulative paid (cents) | Waiver effective | Due (cents) |
| --- | --- | --- | --- | ---: | --- | ---: |
| r1 | 2026-05-12T16:00 | AM | confirmed | 3000 | no | 0 |
| r2 | 2026-05-10T10:00 | AM | confirmed | 0 | no | 3000 |
| r3 | 2026-05-11T12:00 | AM | waitlisted | 0 | no | 0 |
| r4 | 2026-05-11T12:00 | PM | confirmed | 0 | yes | 0 |
| r5 | 2026-05-12T17:00 | PM | confirmed | 0 | no | 4000 |
| r6 | 2026-05-12T14:00 | PM | cancelled | 0 | no | 0 |

Evidence: `registrations.csv`, `sessions.csv`, `notes/rules.md`, `notes/waivers.md`. `sessions.csv` supplies capacities and fees; `registrations.csv` supplies dated history; `notes/rules.md` governs snapshot selection and accounting; `notes/waivers.md` overrides fees on its effective dates. The output schema follows `README.md`.
