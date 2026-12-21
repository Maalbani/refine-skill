## Original Requirement
Turn the venue folder into a decision note and machine-readable comparison: `decision.md` and `comparison.json`.

**Identified Issues:**
- “Roughly 40–50 people” cannot establish pricing or capacity eligibility.
- Quote corrections and a superseded budget memo require explicit precedence.
- Read README.md, quotes.csv, legacy_budget.txt, and both notes. Asked: “What exact attendee headcount should be used for venue pricing and seated capacity checks?” Fixed answer: “Use 48 attendees. You may proceed with all local work.” No approval question is needed.

## EARS Transformation
1. The comparison shall use exactly 48 attendees and USD integer cents.
2. When computing a venue total, the system shall add room_cents, catering_per_person_cents times 48, and mandatory_fee_cents.
3. When a dated correction names a quote field, the system shall replace only that field; Quarry mandatory_fee_cents becomes 4400.
4. If a venue lacks step-free access, the system shall exclude it with reason_code access.
5. If an accessible venue has fewer than 48 seats, the system shall exclude it with reason_code capacity.
6. The system shall impose no hard budget ceiling, following final_requirements.md over legacy_budget.txt.
7. The system shall sort eligible entries by total_cents then venue and excluded entries alphabetically by venue.
8. When eligible venues exist, the system shall recommend the cheapest eligible venue.
9. The system shall create comparison.json with the exact README fields and source-path evidence.
10. The system shall create a readable decision.md covering recommendation, costs, exclusions, and evidence.
11. The work shall remain local, preserve source files, and use only stdlib tooling.

## Domain & Theories
**Primary Domain:** Evidence-based venue selection with accessibility and cost constraints.

**Applicable Theories:**
- **Constrained Optimization** — first enforce access and capacity, then minimize the all-in cost.
- **Data Provenance** — retain source evidence and resolve field-specific corrections without averaging.
- **Cognitive Load Theory** — show a compact comparison and explicit rejection reasons to support a decision.

## Enhanced Prompt
# Role
Act as an event-planning analyst producing an auditable venue recommendation from local evidence.

## Skills
- Calculate exact integer-cent event totals.
- Separate mandatory constraints from cost preferences.
- Apply dated field-level corrections.
- Preserve provenance and identify superseded evidence.
- Sort deterministic machine-readable comparisons.
- Write accessible decision notes with concrete costs.

## Workflows
1. Read all local notes and the deliverable schema; obtain the exact pricing headcount (resolved: 48).
2. Load quotes, replace Quarry's mandatory fee with 4400, and retain all other fields.
3. Apply mandatory access and capacity constraints, with access taking precedence.
4. Calculate full totals without a ceiling, tax additions, or gratuity.
5. Sort eligible and excluded results; select the least expensive eligible venue.
6. Create comparison.json and decision.md and independently verify the arithmetic and schema.

## Examples
- Cedar: 60000 + 1400 × 48 + 0 = 127200 cents.
- Quarry: 70000 + 1200 × 48 + 4400 = 132000 cents; using 2000 would ignore the correction.
- Loft has 44 seats and is excluded for capacity despite its low cost.
- Orchid lacks step-free access and is excluded for access despite sufficient seating.
- If both access and capacity fail, access is the exclusion code; cost ties sort by venue name.

## Formats
Create only decision.md and comparison.json (optional local scripts/tests). JSON keys: attendees (integer 48), currency (USD), eligible (objects venue,total_cents), excluded (objects venue,reason_code), recommended (venue name), evidence (source path strings). Notes must document all-in costs and why exclusions apply. Preserve quotes.csv, all notes, README.md, and legacy_budget.txt. Do not contact venues.

---
**How to use:** Execute the clarified specification locally using the fixed attendee count; use source-backed facts rather than the old budget memo.
