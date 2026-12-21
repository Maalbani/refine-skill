# Workshop board snapshot

Cutoff: **2026-05-12T17:00**, inclusive, using the input local clock.

| Session | Confirmed | Waitlisted | Remaining seats | Fees due (cents) |
| --- | ---: | ---: | ---: | ---: |
| AM | 2 | 1 | 1 | 3000 |
| PM | 2 | 0 | 0 | 4000 |

Total outstanding fees: **7000 cents**.

`registrations.csv` supplies the latest row for each registration at or before the cutoff; later rows are excluded. `sessions.csv` supplies every session, its capacity and its fee.

Following `notes/rules.md`, only confirmed registrations consume seats or owe fees; waitlisted registrations are counted separately and cancellations contribute nothing. Remaining seats are capacity minus confirmed, without clamping. Payment values in the selected rows are cumulative, so fees are max(0, session fee minus that payment), not a sum over history.

`notes/waivers.md` overrides fees to zero only for waivers effective by the cutoff; waivers never change seat counts.

At this cutoff r4's waiver applies and r2's does not. r1's latest cumulative payment covers its fee. AM owes 3000 cents for r2; PM owes 4000 cents for r5. r5's update exactly at the cutoff is included, r6 is already cancelled, and r7's later registration is excluded.
