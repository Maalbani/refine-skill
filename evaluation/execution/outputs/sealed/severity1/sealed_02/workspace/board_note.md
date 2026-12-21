# Workshop board snapshot

Cutoff: **2026-05-12T17:00**, inclusive, using the input local clock without timezone conversion.

| Session | Capacity | Confirmed | Waitlisted | Remaining seats | Fees due (cents) |
| --- | ---: | ---: | ---: | ---: | ---: |
| AM | 3 | 2 | 1 | 1 | 3000 |
| PM | 2 | 2 | 0 | 0 | 4000 |

Total outstanding fees: **7000 cents**. There are four confirmed registrations, one waitlisted registration, and one remaining seat across the two sessions.

The latest registration row at or before the cutoff determines each registration's status and cumulative payment. AM includes r1 and r2 as confirmed and r3 as waitlisted. r1's 16:00 payment update brings the cumulative payment to 3000 cents, covering its fee. r2 owes 3000 cents: its waiver and cancellation both occur on May 13 and do not apply to this snapshot. r7's May 14 registration is also excluded.

PM includes r4 and r5 as confirmed. r4's full waiver became effective at 12:00 on May 12, so it occupies a seat but owes no fee. r5's 17:00 confirmation falls exactly on the inclusive cutoff and owes 4000 cents. r6's latest row is its 14:00 cancellation, so it contributes neither a seat nor fees. Waitlisted r3 owes no fee. Payments are cumulative and are never summed across historical rows; confirmed fees due are clamped at zero after payment, unless waived.

Evidence: `sessions.csv` supplies capacities and fees; `registrations.csv` supplies dated status/payment history; `notes/rules.md` defines inclusive history selection, seat counts, and fee calculations; `notes/waivers.md` supplies the authoritative waiver decisions and effective timestamps. `README.md` defines the required deliverables. All sessions from the session catalog are included, and all source files are preserved.
