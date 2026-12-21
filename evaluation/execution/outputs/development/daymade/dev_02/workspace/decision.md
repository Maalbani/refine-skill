# Venue decision for 48 attendees

Recommend **Cedar at $1,272.00 (127200 cents)**. It seats 60, provides step-free access, and is the cheapest eligible venue. Quarry also qualifies but costs $48.00 more. The exact pricing headcount is 48, as clarified for this task.

| Venue | Seats | Step-free | Room (cents) | Catering for 48 (cents) | Mandatory fee (cents) | Total (cents) | Total (USD) | Decision |
|---|---:|---|---:|---:|---:|---:|---:|---|
| Cedar | 60 | Yes | 60000 | 67200 | 0 | 127200 | $1,272.00 | Recommended |
| Quarry | 50 | Yes | 70000 | 57600 | 4400 | 132000 | $1,320.00 | Eligible alternative |
| Loft | 44 | Yes | 30000 | 43200 | 0 | 73200 | $732.00 | Excluded: capacity |
| Orchid | 70 | No | 45000 | 48000 | 5000 | 98000 | $980.00 | Excluded: access |

Every total uses integer cents: room + per-person catering × 48 + mandatory fee. Taxes are included; there are no added fees or gratuity. Vegan menus are confirmed for every venue.

Loft is four seats short. Orchid lacks required step-free access. Access takes precedence if both access and capacity fail. A lower cost cannot override either requirement. There is no hard budget ceiling.

## Evidence and precedence

- [README.md](README.md): calculation formula, output schema, eligibility rules, and ordering.
- [quotes.csv](quotes.csv): seating, access, room charges, catering rates, and original fees.
- [notes/final_requirements.md](notes/final_requirements.md), dated 2026-04-09: all attendees must fit seated; step-free access is mandatory; vegan menus confirmed; no hard ceiling applies.
- [notes/corrections.md](notes/corrections.md), dated 2026-04-10: Quarry's mandatory fee is 4400 cents, replacing only its original 2000-cent fee. Cedar's zero fee is confirmed. All other quote fields remain unchanged.
- [legacy_budget.txt](legacy_budget.txt): superseded draft. Its 100000-cent ceiling and room-only ranking are not used.

This is a local decision note; no venues were contacted.
